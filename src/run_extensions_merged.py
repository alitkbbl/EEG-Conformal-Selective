#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=====================================================================================
 run_extensions.py  -  extension experiments for the MI-EEG conformal-prediction paper
 ONE self-contained script (Colab).  Core functions are the project's established ones, used VERBATIM
 (preprocessing, CSP / EA / TS, subject-level cross-fitted LOSO, split CP, metrics, Holm,
 Wilcoxon, bootstrap).  Only the orchestration (per-item caching, new analyses) is new.

   !python run_extensions.py --quick                 # smoke test: first 4 subjects / dataset
   !python run_extensions.py --section 1             # sensitivity + statistical corrections
   !python run_extensions.py --section 2             # Beta / Beta-Binomial theory, n_min, EA few-shot
   !python run_extensions.py --section 3             # selective classification + CRC
   !python run_extensions.py --section 4             # density-ratio weighting, ESS, high-risk subjects
   !python run_extensions.py --section 5             # EEGNet / EA-EEGNet + temperature (GPU, run LAST; 5 seeds = 42..46)
   !python run_extensions.py --section 5 --eegnet-seeds 5   # same, seed count explicit
   !python run_extensions.py                         # = --section all  (5 runs last)
   !python run_extensions.py --report-only           # rebuild extension_results_report.md from cache

 Other flags:  --datasets BNCI2014_002,Cho2017   --force   --out DIR   --legacy-cache DIR   --no-drive   --allow-cpu
 Default output folder: <Drive>/claude_ext_results  (+ _quick / _smoke suffix for --quick / --synthetic)

 Cache : <OUT>/cache/<section>/<dataset>_<subject>_<tag>.pkl   (existing files are skipped -> automatic
         resume after a Colab disconnect).  Core LOSO scores live in cache/core/ and are shared.
 Section 5 cache: <OUT>/cache/sec5/<ds>_<subj>_<Model>_seed<sd>.pkl  (per-seed, per-subject; skipped if present).
 Output: <OUT>/extension_results_report.md   (the ONE file to send back)  +  <OUT>/figures/*.png|pdf
=====================================================================================
"""
import os, sys, time, json, math, pickle, hashlib, warnings, traceback, platform
import argparse, zipfile, shutil, subprocess, datetime, itertools, contextlib, re
from types import SimpleNamespace
from collections import namedtuple, OrderedDict
import numpy as np
import pandas as pd

# =====================================================================================
# CONFIG  (single source of truth; every hyper-parameter is fixed here BEFORE looking at test data)
# =====================================================================================
CONFIG = dict(
    MODE="full",                       # "full" (MOABB) | "smoke" (synthetic data, code test only)
    OUT_DIR=None,                      # None -> <Drive or cwd>/bci_ext_results
    USE_DRIVE=True,
    LEGACY_CACHE_DIR=None,             # optional: old  bci_cp_results/cache  (re-uses covariance npz + LOSO pkl)
    FORCE_RECOMPUTE=False,
    CACHE_VERSION="v1",                # keep "v1" to re-use the old covariance cache
    SEED=42,
    ALPHA=0.10,
    DATASETS=["BNCI2014_002", "BNCI2014_001", "Cho2017"],      # N = 14 + 9 + 49 = 72
    MAX_SUBJECTS={},                   # filled by --quick
    EXCLUDE_SUBJECTS={"Cho2017": "auto"},                      # MOABB attribute, else [32, 46, 49]
    QUICK_N_SUBJECTS=4,                # README says 2, but LOSO with 2 subjects has no training set -> 4
    # ---- preprocessing / pipelines
    FMIN=8.0, FMAX=30.0, RESAMPLE=128, TMIN=None, TMAX=None,
    COV_RIDGE=1e-3, N_CSP_PAIRS=3,
    LR_CS=[1e-3, 1e-2, 1e-1, 1.0, 10.0, 100.0], LR_CS_TS=[1e-4, 1e-3, 1e-2, 1e-1, 1.0],
    TS_ENABLED=True, TS_MAX_CHANNELS=24, TS_CAP_THRESHOLD_TRIALS=6000, TS_TRAIN_CAP_PER_SUBJ=60,
    PROTO_MAX_TRIALS=100,
    WS_REPEATS=3, SIZE_MATCH_DRAWS=100, GAMMA_MAIN=2.0,
    THR_BASELINE=0.90, UNDER_COV_MARGIN=0.05,
    N_BOOT=5000,
    PIPELINES=["CSP", "EA-CSP", "TS"],
    # ---- section 1
    ALPHAS=[0.05, 0.10, 0.20],
    UC_THRESHOLDS=[0.80, 0.85, 0.88],
    PREFIX_N=[10, 20, 40, 80],
    # ---- section 2
    THEORY_N=[10, 20, 40, 80, 120, 160], MIN_TEST=20, N_SEEDS=30,
    EA_FEWSHOT_N=[10, 20, 40],
    NMIN_DELTAS=[0.05, 0.10], NMIN_EPS=0.05, NMIN_MAX=3000, NMIN_FINITE_M=100,
    # ---- section 3
    CRC_R=[0.05, 0.10, 0.15], CRC_GRID=(0.5, 1.0, 501), SEL_PIPES=["CSP", "EA-CSP", "TS"], RC_GRID_PTS=96,
    # ---- section 4
    DR_FOLDS=5, DR_C_GRID=[1e-3, 1e-2, 1e-1, 1.0], DR_CLIP_PCT=99.0, TS_PCA_DIM=16, DR_PROB_EPS=1e-6,
    DR_SPACES=["csp_raw", "csp_ea", "ts_raw", "ts_ea"],
    DR_PIPE_SPACE={"CSP": "csp_raw", "EA-CSP": "csp_ea", "TS": "ts_raw"},
    # ---- section 5 (EEGNet-8,2; BNCI only; fixed training recipe, no early stopping, no label smoothing)
    EEG_DATASETS=["BNCI2014_002", "BNCI2014_001"],
    EEG_SEEDS=[42, 43, 44, 45, 46],        # 5 seeds (--eegnet-seeds N -> 42 .. 42+N-1)
    EEG_EPOCHS=80, EEG_LR=1e-3, EEG_WD=1e-2, EEG_BATCH=64, EEG_DROPOUT=0.5, EEG_K=4,
    EEG_F1=8, EEG_D=2, EEG_F2=16, EEG_KERN=64,
    # ---- sanity-test tolerances and reference values from the current manuscript
    REPRO_TOL=dict(acc_pp=1.0, cov_pp=1.0, ece=0.01, size=0.05, uc_subjects=1),
    REFERENCE={   # paper_numbers_clean.md  (percent / raw units)
        "BNCI2014_002": dict(ws_acc=77.7, loso_acc=64.0, loso_ece=0.152, ws_cov=90.9, matched_cov=91.1, full_cov=90.2, full_size=1.63, full_uc=4, ea_cov=89.2, ts_cov=90.3),
        "BNCI2014_001": dict(ws_acc=77.7, loso_acc=69.5, loso_ece=0.089, ws_cov=91.3, matched_cov=91.9, full_cov=90.1, full_size=1.49, full_uc=2, ea_cov=90.8, ts_cov=90.6),
        "Cho2017":      dict(ws_acc=63.5, loso_acc=60.5, loso_ece=0.109, ws_cov=90.3, matched_cov=90.2, full_cov=90.0, full_size=1.69, full_uc=10, ea_cov=90.1, ts_cov=89.8),
    },
    EXPECTED_N=72,
    DPI=300,
)
CFG = SimpleNamespace(**CONFIG)          # legacy functions read CFG.<NAME>
P_EPS = 1e-6
DISP = {"BNCI2014_002": "BNCI2014-002", "BNCI2014_001": "BNCI2014-001", "Cho2017": "Cho2017",
        "SYN_A": "Synthetic-A", "SYN_B": "Synthetic-B", "SYN_C": "Synthetic-C", "ALL": "ALL (pooled)"}


def set_cfg(**kw):
    for k, v in kw.items():
        CONFIG[k] = v; setattr(CFG, k, v)


# =====================================================================================
# LEGACY FUNCTIONS  (copied verbatim from bci_conformal_experiments.py)
# =====================================================================================
# ---- [legacy] environment / reporter / progress
def in_colab():
    import importlib.util
    try:
        return "google.colab" in sys.modules or importlib.util.find_spec("google.colab") is not None
    except Exception:
        return False


class Reporter:
    """Collects everything needed for FEEDBACK_send_me.md (log, stages, checks, errors)."""

    def __init__(self):
        self.t0 = time.time()
        self.lines, self.warnings, self.errors, self.checks, self.stages = [], [], [], [], []
        self.sections = OrderedDict()          # name -> text block (data summaries, key numbers)
        self.fh = None
        self.files = []

    def open(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.fh = open(path, "a", encoding="utf-8")

    def log(self, msg="", level="INFO"):
        el = time.time() - self.t0
        line = f"[{el:8.1f}s] {level:5s} {msg}"
        self.lines.append(line)
        print(line, flush=True)
        if self.fh:
            self.fh.write(line + "\n"); self.fh.flush()

    def warn(self, msg):
        self.warnings.append(msg); self.log(msg, "WARN")

    def error(self, stage, exc):
        tb = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))
        self.errors.append((stage, f"{type(exc).__name__}: {exc}", tb))
        self.log(f"ERROR in '{stage}': {type(exc).__name__}: {exc}", "ERROR")
        if self.fh:
            self.fh.write(tb + "\n"); self.fh.flush()

    def check(self, name, ok, detail=""):
        self.checks.append((name, bool(ok), str(detail)))
        self.log(f"CHECK {'PASS' if ok else 'FAIL'} - {name}  {detail}", "INFO" if ok else "WARN")

    def section(self, name, text):
        self.sections[name] = text

    @contextlib.contextmanager
    def stage(self, name):
        t = time.time(); st = dict(name=name, status="OK", secs=0.0)
        self.log(f">>> {name}")
        try:
            yield
        except Exception as e:                       # noqa  (KeyboardInterrupt is not swallowed)
            st["status"] = "FAILED"; self.error(name, e)
        finally:
            st["secs"] = time.time() - t; self.stages.append(st)
            self.log(f"<<< {name} [{st['status']}] {st['secs']:.1f}s")


REP = Reporter()


def ensure_packages(need_moabb):
    import importlib
    wanted = [("scipy", "scipy"), ("sklearn", "scikit-learn"), ("matplotlib", "matplotlib"), ("pandas", "pandas")]
    if need_moabb:
        wanted += [("mne", "mne"), ("moabb", "moabb")]
    missing = []
    for mod, pipname in wanted:
        try:
            importlib.import_module(mod)
        except Exception:
            missing.append(pipname)
    if missing:
        print(f"Installing missing packages: {missing}", flush=True)
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-q"] + missing)


class Progress:
    def __init__(self, total, label, every=0.1):
        self.total, self.label, self.t0, self.i = max(total, 1), label, time.time(), 0
        self.every = max(int(self.total * every), 1)

    def step(self, n=1):
        self.i += n
        if self.i % self.every == 0 or self.i == self.total:
            el = time.time() - self.t0
            eta = el / self.i * (self.total - self.i)
            REP.log(f"   {self.label}: {self.i}/{self.total}  elapsed {el:5.0f}s  eta {eta:5.0f}s")


# ---- [legacy] numerics, CP, calibration, metrics
# =====================================================================================
# 2. NUMERICS: SPD geometry, CSP, tangent space, EA
# =====================================================================================
def _sym(A):
    return 0.5 * (A + np.swapaxes(A, -1, -2))


def _eig_clip(w):
    w = np.asarray(w)
    floor = 1e-10 * np.max(w, axis=-1, keepdims=True)
    return np.maximum(w, np.maximum(floor, 1e-300))


def spd_fun(A, fun):
    """Matrix function of (a stack of) symmetric PD matrices through eigendecomposition."""
    w, V = np.linalg.eigh(_sym(A))
    w = _eig_clip(w)
    return (V * fun(w)[..., None, :]) @ np.swapaxes(V, -1, -2)


def logm_spd(A):  return spd_fun(A, np.log)
def expm_sym(A):
    w, V = np.linalg.eigh(_sym(A))
    return (V * np.exp(w)[..., None, :]) @ np.swapaxes(V, -1, -2)
def powm_spd(A, p):  return spd_fun(A, lambda w: w ** p)


def riemann_mean(covs, maxit=30, tol=1e-6):
    """Affine-invariant (Karcher/Frechet) mean of SPD matrices (n,C,C)."""
    covs = np.asarray(covs, dtype=np.float64)
    if covs.shape[0] == 1:
        return covs[0].copy()
    M = covs.mean(0)
    for _ in range(maxit):
        Mih, Mh = powm_spd(M, -0.5), powm_spd(M, 0.5)
        S = logm_spd(Mih @ covs @ Mih).mean(0)
        M = Mh @ expm_sym(S) @ Mh
        M = _sym(M)
        if np.linalg.norm(S) < tol:
            break
    return M


def riemann_dist(A, B):
    from scipy.linalg import eigh
    w = eigh(A, B, eigvals_only=True)
    w = np.maximum(w, 1e-12)
    return float(np.sqrt(np.sum(np.log(w) ** 2)))


def pairwise_riemann(protos):
    N = len(protos); D = np.zeros((N, N))
    for i in range(N):
        for j in range(i + 1, N):
            D[i, j] = D[j, i] = riemann_dist(protos[i], protos[j])
    return D


def trace_normalize(covs, ridge):
    covs = covs / np.trace(covs, axis1=-2, axis2=-1)[..., None, None]
    C = covs.shape[-1]
    return (1 - ridge) * covs + ridge * np.eye(C) / C


def csp_filters(C0, C1, n_pairs):
    from scipy.linalg import eigh
    C = C0.shape[0]; n_pairs = int(min(n_pairs, C // 2))
    evals, evecs = eigh(_sym(C0), _sym(C0 + C1))
    idx = np.r_[np.arange(n_pairs), np.arange(C - n_pairs, C)]
    return evecs[:, idx]


def csp_features(flat, W):
    """log of normalised variance of spatially filtered signals; flat = (n, C*C) covariances."""
    C = W.shape[0]
    WW = (W[:, None, :] * W[None, :, :]).reshape(C * C, -1)
    v = np.maximum(flat @ WW, 1e-12)
    v = v / v.sum(1, keepdims=True)
    return np.log(v)


def tangent_features(covs, ref_isqrt):
    T = ref_isqrt @ covs @ ref_isqrt
    S = logm_spd(T)
    C = S.shape[-1]; iu = np.triu_indices(C)
    coef = np.where(iu[0] == iu[1], 1.0, np.sqrt(2.0))
    return S[:, iu[0], iu[1]] * coef


# =====================================================================================
# 3. CONFORMAL PREDICTION, CALIBRATION AND METRICS
# =====================================================================================
def conformal_q(scores, alpha):
    """Finite-sample split-conformal threshold: k = ceil((n+1)(1-alpha))-th smallest score, +inf if k>n."""
    scores = np.asarray(scores, dtype=float); n = len(scores)
    if n == 0:
        return np.inf
    k = int(np.ceil((n + 1) * (1 - alpha) - 1e-9))
    if k > n:
        return np.inf
    k = max(k, 1)
    return float(np.partition(scores, k - 1)[k - 1])


def weighted_conformal_q(scores, u, u_test, alpha):
    """(1-alpha)-quantile of  sum_i p_i delta_{s_i} + p_test delta_{+inf},  p_i = u_i / (sum u + u_test)."""
    scores = np.asarray(scores, float); u = np.asarray(u, float)
    if len(scores) == 0:
        return np.inf
    o = np.argsort(scores, kind="stable")
    cum = np.cumsum(u[o]) / (u.sum() + u_test)
    k = int(np.searchsorted(cum, 1 - alpha - 1e-12, side="left"))
    return np.inf if k >= len(scores) else float(scores[o][k])


def make_sets(p1, q0, q1):
    """Binary prediction sets; s(x,0)=1-p0=p1, s(x,1)=1-p1.  Returns bool (n,2)."""
    return np.stack([p1 <= q0, (1.0 - p1) <= q1], axis=1)


def _logit(p):
    p = np.clip(p, P_EPS, 1 - P_EPS); return np.log(p / (1 - p))


class PlattCal:
    def __init__(self, p, y):
        from sklearn.linear_model import LogisticRegression
        self.ident = len(np.unique(y)) < 2
        if not self.ident:
            self.lr = LogisticRegression(C=1e6, max_iter=500).fit(_logit(p)[:, None], y)

    def __call__(self, p):
        if self.ident:
            return np.clip(p, P_EPS, 1 - P_EPS)
        return np.clip(self.lr.predict_proba(_logit(p)[:, None])[:, 1], P_EPS, 1 - P_EPS)


class IsoCal:
    def __init__(self, p, y):
        from sklearn.isotonic import IsotonicRegression
        self.ident = len(np.unique(y)) < 2
        if not self.ident:
            self.ir = IsotonicRegression(y_min=0.0, y_max=1.0, out_of_bounds="clip").fit(p, y)

    def __call__(self, p):
        if self.ident:
            return np.clip(p, P_EPS, 1 - P_EPS)
        return np.clip(self.ir.predict(p), P_EPS, 1 - P_EPS)


def ece_score(y, p1, n_bins=10):
    """Top-label ECE with equal-width bins on [0,1] (Guo et al. 2017)."""
    conf = np.maximum(p1, 1 - p1); correct = ((p1 >= 0.5).astype(int) == y).astype(float)
    b = np.minimum((conf * n_bins).astype(int), n_bins - 1)
    cnt = np.bincount(b, minlength=n_bins).astype(float)
    sc = np.bincount(b, weights=correct, minlength=n_bins); sf = np.bincount(b, weights=conf, minlength=n_bins)
    ok = cnt > 0
    return float(np.sum(cnt[ok] / len(y) * np.abs(sc[ok] / cnt[ok] - sf[ok] / cnt[ok])))


def brier_score(y, p1):
    return float(np.mean((p1 - y) ** 2))


def log_loss_score(y, p1):
    p = np.clip(p1, P_EPS, 1 - P_EPS)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def macro_f1(y, pred):
    f = []
    for c in (0, 1):
        tp = np.sum((pred == c) & (y == c)); fp = np.sum((pred == c) & (y != c)); fn = np.sum((pred != c) & (y == c))
        f.append(0.0 if tp == 0 else 2 * tp / (2 * tp + fp + fn))
    return float(np.mean(f))


def risk_coverage(y, p1):
    """Risk-coverage curve when ranking trials by confidence max(p,1-p)."""
    conf = np.maximum(p1, 1 - p1); err = ((p1 >= 0.5).astype(int) != y).astype(float)
    o = np.argsort(-conf, kind="stable")
    k = np.arange(1, len(y) + 1)
    return k / len(y), np.cumsum(err[o]) / k


def aurc_values(y, p1):
    _, risk = risk_coverage(y, p1)
    n = len(y); k = np.arange(1, n + 1)
    n_err = float(np.sum((p1 >= 0.5).astype(int) != y))
    oracle = np.maximum(0.0, k - (n - n_err)) / k
    return float(risk.mean()), float(oracle.mean())


def set_metrics(y, S, alpha):
    n = len(y); inset = S[np.arange(n), y]
    size = S.sum(1); single = size == 1
    cov0 = float(inset[y == 0].mean()) if np.any(y == 0) else np.nan
    cov1 = float(inset[y == 1].mean()) if np.any(y == 1) else np.nan
    yhat = S[:, 1].astype(int)
    selrisk = float(np.mean(yhat[single] != y[single])) if single.any() else np.nan
    return dict(cov=float(inset.mean()), size=float(size.mean()), cov0=cov0, cov1=cov1,
                gap=float(np.nanmax([abs(cov0 - (1 - alpha)), abs(cov1 - (1 - alpha))])),
                phi=float(single.mean()), selrisk=selrisk,
                empty=float((size == 0).mean()), full=float((size == 2).mean()))


def metrics_block(y, outs, alpha, thr=0.9):
    m = {}
    p = outs["raw"]; pred = (p >= 0.5).astype(int)
    m["acc"] = float((pred == y).mean()); m["err"] = 1.0 - m["acc"]; m["f1"] = macro_f1(y, pred)
    for c in ("raw", "platt", "iso"):
        if c in outs:
            m[f"{c}_brier"] = brier_score(y, outs[c]); m[f"{c}_ll"] = log_loss_score(y, outs[c])
            m[f"{c}_ece"] = ece_score(y, outs[c])
    for k in outs:
        if k.startswith("set_"):
            for kk, vv in set_metrics(y, outs[k], alpha).items():
                m[f"{k[4:]}_{kk}"] = vv
    conf = np.maximum(p, 1 - p); dec = conf >= thr
    m["thr_phi"] = float(dec.mean())
    m["thr_selrisk"] = float(np.mean(pred[dec] != y[dec])) if dec.any() else np.nan
    m["aurc"], m["aurc_oracle"] = aurc_values(y, p)
    return m


Fold = namedtuple("Fold", "p_te y_te p_cal y_cal u")      # u: dict name -> per-cal-trial weights (or None)


def predict_all(fold, alpha, with_cal=True):
    p_te, p_cal, y_cal = fold.p_te, fold.p_cal, fold.y_cal
    out = {"raw": p_te}
    if with_cal:
        out["platt"] = PlattCal(p_cal, y_cal)(p_te); out["iso"] = IsoCal(p_cal, y_cal)(p_te)
    s_cal = np.where(y_cal == 1, 1 - p_cal, p_cal)
    q = conformal_q(s_cal, alpha)
    out["set_std"] = make_sets(p_te, q, q)
    out["set_mon"] = make_sets(p_te, conformal_q(s_cal[y_cal == 0], alpha), conformal_q(s_cal[y_cal == 1], alpha))
    if fold.u:
        for name, u in fold.u.items():
            qw = weighted_conformal_q(s_cal, u, 1.0, alpha)
            out["set_" + name] = make_sets(p_te, qw, qw)
    return out, q


def pooled_eval(folds, alpha, with_cal=True, thr=0.9):
    outs_l, qs = [], []
    for f in folds:
        o, q = predict_all(f, alpha, with_cal); outs_l.append(o); qs.append(q)
    y = np.concatenate([f.y_te for f in folds])
    outs = {k: np.concatenate([o[k] for o in outs_l]) for k in outs_l[0]}
    m = metrics_block(y, outs, alpha, thr)
    qf = [v for v in qs if np.isfinite(v)]
    m["q_std"] = float(np.mean(qf)) if qf else np.nan
    return m, (y, outs)


def stratified_pick(y, n, rng):
    """Class-stratified random subset of size n (stochastic rounding of the class allocation)."""
    idx0, idx1 = np.flatnonzero(y == 0), np.flatnonzero(y == 1)
    n = int(min(n, len(y)))
    n1 = int(np.floor(n * len(idx1) / len(y) + rng.random()))
    n1 = int(min(max(n1, 1 if n >= 2 else 0), len(idx1), n)); n0 = int(min(n - n1, len(idx0)))
    n1 = int(min(n - n0, len(idx1)))
    return np.concatenate([rng.choice(idx0, n0, replace=False), rng.choice(idx1, n1, replace=False)])



# ---- [legacy] data structures, MOABB loader
# =====================================================================================
# 4. DATA STRUCTURES, SYNTHETIC DATA, MOABB LOADER
# =====================================================================================
class Dataset:
    """Per-trial trace-normalised covariances; arrays are sorted by subject, then chronologically."""

    def __init__(self, name, subjects, covs, tr, y, subj, order, session=None, ch_names=None, classes=None, note=""):
        self.name, self.subjects = name, list(subjects)
        self.covs = np.ascontiguousarray(covs, dtype=np.float64)
        self.tr, self.y, self.subj, self.order = tr, y.astype(int), subj.astype(int), order.astype(int)
        self.session = session if session is not None else np.zeros(len(y), int)
        self.ch_names, self.classes, self.note = ch_names, classes or ["class0", "class1"], note
        self.N = len(self.subjects); self.C = self.covs.shape[1]; self.n_trials = len(y)
        self.slices = []
        for s in range(self.N):
            idx = np.flatnonzero(self.subj == s)
            assert idx.size > 0 and np.all(np.diff(idx) == 1), "subject blocks must be contiguous"
            self.slices.append((int(idx[0]), int(idx[-1]) + 1))

    def n_of(self, s):
        a, b = self.slices[s]; return b - a


def make_synthetic(name, N, C, n_per, T, seed, shift, drift):
    """Synthetic 'EEG-like' trials: 2 lateralised mu-sources with ERD, per-subject mixing, drift, weak subjects."""
    rng = np.random.default_rng(seed)
    A0 = np.linalg.qr(rng.normal(size=(C, C)))[0]
    covs, trs, ys, subj, order, sess = [], [], [], [], [], []
    for s in range(N):
        A = A0 @ (np.eye(C) + shift * rng.normal(size=(C, C)) / np.sqrt(C))
        ability = float(rng.beta(2.0, 1.3)); erd0 = 1.4 * ability
        y = np.array([0, 1] * (n_per // 2) + [0] * (n_per % 2)); rng.shuffle(y)
        bg = 1.0 / (1.0 + 0.4 * np.arange(C))
        raw = np.empty((n_per, C, C))
        for i in range(n_per):
            erd = erd0 * (1 - drift * i / n_per)
            logv = rng.normal(0, 0.35, size=C) + np.log(bg)
            logv[0] += -erd * (y[i] == 0) + rng.normal(0, 0.25)
            logv[1] += -erd * (y[i] == 1) + rng.normal(0, 0.25)
            Z = rng.normal(size=(C, T)) * np.exp(0.5 * logv)[:, None]
            X = A @ Z + 0.05 * rng.normal(size=(C, T))
            raw[i] = X @ X.T / T
        tr = np.trace(raw, axis1=1, axis2=2)
        covs.append(trace_normalize(raw, CFG.COV_RIDGE)); trs.append(tr / tr.mean()); ys.append(y)
        subj.append(np.full(n_per, s)); order.append(np.arange(n_per)); sess.append((np.arange(n_per) >= n_per // 2).astype(int))
    return Dataset(name, list(range(1, N + 1)), np.concatenate(covs), np.concatenate(trs), np.concatenate(ys),
                   np.concatenate(subj), np.concatenate(order), np.concatenate(sess),
                   ch_names=[f"ch{i}" for i in range(C)], classes=["c0", "c1"],
                   note=f"synthetic N={N} C={C} n={n_per} shift={shift} drift={drift}")


SYN_SPECS = {"SYN_A": dict(N=8, C=10, n_per=120, T=160, seed=1, shift=0.35, drift=0.3),
             "SYN_B": dict(N=6, C=8, n_per=130, T=160, seed=2, shift=0.5, drift=0.5),
             "SYN_C": dict(N=10, C=12, n_per=110, T=160, seed=3, shift=0.25, drift=0.2)}

MOABB_SPECS = {
    "BNCI2014_002": dict(names=["BNCI2014_002", "BNCI2014002"], paradigm="mi", events=["right_hand", "feet"]),
    "BNCI2014_001": dict(names=["BNCI2014_001", "BNCI2014001"], paradigm="lr"),
    "Cho2017": dict(names=["Cho2017"], paradigm="lr", default_exclude=[32, 46, 49]),
}
MOTOR_PREF = ["FC5", "FC3", "FC1", "FCz", "FC2", "FC4", "FC6", "C5", "C3", "C1", "Cz", "C2", "C4", "C6",
              "CP5", "CP3", "CP1", "CPz", "CP2", "CP4", "CP6", "P3", "Pz", "P4", "F3", "Fz", "F4"]


def cfg_signature(name):
    d = dict(v=CFG.CACHE_VERSION, f=(CFG.FMIN, CFG.FMAX, CFG.RESAMPLE, CFG.TMIN, CFG.TMAX, CFG.COV_RIDGE),
             ms=CFG.MAX_SUBJECTS.get(name), ex=str(CFG.EXCLUDE_SUBJECTS.get(name)), syn=CFG.MODE == "smoke")
    return hashlib.md5(json.dumps(d, sort_keys=True, default=str).encode()).hexdigest()[:10]


def save_dataset_cache(ds, path):
    np.savez_compressed(path, covs=ds.covs.astype(np.float32), tr=ds.tr, y=ds.y, subj=ds.subj, order=ds.order,
                        session=ds.session, subjects=np.array(ds.subjects), classes=np.array(ds.classes),
                        ch_names=np.array(ds.ch_names if ds.ch_names else []), note=np.array(ds.note))


def load_dataset_cache(name, path):
    z = np.load(path, allow_pickle=False)
    covs = z["covs"].astype(np.float32).astype(np.float64)
    chn = [str(c) for c in z["ch_names"]] or None
    return Dataset(name, [int(s) for s in z["subjects"]], covs, z["tr"], z["y"], z["subj"], z["order"], z["session"],
                   chn, [str(c) for c in z["classes"]], str(z["note"]))


def load_moabb(name):
    from moabb import datasets as mds
    from moabb.paradigms import LeftRightImagery, MotorImagery
    spec = MOABB_SPECS[name]
    cls = next((getattr(mds, n) for n in spec["names"] if hasattr(mds, n)), None)
    if cls is None:
        raise ImportError(f"MOABB has no dataset class among {spec['names']}")
    dset = cls()
    kw = dict(fmin=CFG.FMIN, fmax=CFG.FMAX, resample=CFG.RESAMPLE)
    if CFG.TMIN is not None: kw["tmin"] = CFG.TMIN
    if CFG.TMAX is not None: kw["tmax"] = CFG.TMAX
    paradigm = LeftRightImagery(**kw) if spec["paradigm"] == "lr" else \
        MotorImagery(events=spec["events"], n_classes=len(spec["events"]), **kw)
    subjects = list(dset.subject_list)
    ex = CFG.EXCLUDE_SUBJECTS.get(name)
    if ex == "auto":
        ex = getattr(dset, "excluded_subjects", None)
        if not ex:
            ex = spec.get("default_exclude", [])
            if ex: REP.warn(f"{name}: MOABB exposes no 'excluded_subjects'; using fallback exclusion {ex} - verify in the MOABB docs")
    ex = list(ex or [])
    subjects = [s for s in subjects if s not in ex]
    if CFG.MAX_SUBJECTS.get(name):
        subjects = subjects[:CFG.MAX_SUBJECTS[name]]
    REP.log(f"{name}: loading subjects {subjects} (excluded: {ex}); first call downloads data - be patient")
    covs, trs, ys, subj, order, sess, used, classes, ch_names = [], [], [], [], [], [], [], None, None
    for k, s in enumerate(subjects):
        t0 = time.time()
        try:
            X, labels, meta = paradigm.get_data(dataset=dset, subjects=[s])
        except Exception as e:
            REP.warn(f"{name}: subject {s} failed to load ({type(e).__name__}: {str(e)[:150]}) -> skipped"); continue
        X = np.asarray(X, dtype=np.float64); labels = np.asarray(labels).astype(str)
        ok = np.isfinite(X).all(axis=(1, 2)); X, labels = X[ok], labels[ok]
        sess_s = pd.factorize(np.asarray(meta["session"]).astype(str)[ok])[0] if "session" in meta else np.zeros(len(labels), int)
        cl = sorted(np.unique(labels))
        if classes is None:
            if len(cl) != 2:
                raise RuntimeError(f"{name}: expected 2 classes, got {cl}")
            classes = cl
        if cl != classes:
            REP.warn(f"{name}: subject {s} has classes {cl} != {classes} -> skipped"); continue
        y = np.array([classes.index(l) for l in labels])
        X = X - X.mean(-1, keepdims=True); X /= np.sqrt(np.mean(X ** 2))
        raw = X @ np.swapaxes(X, -1, -2) / X.shape[-1]
        tr = np.trace(raw, axis1=1, axis2=2)
        c = trace_normalize(raw, CFG.COV_RIDGE).astype(np.float32).astype(np.float64)
        idx = len(used); used.append(s)
        covs.append(c); trs.append(tr / tr.mean()); ys.append(y); subj.append(np.full(len(y), idx))
        order.append(np.arange(len(y))); sess.append(sess_s)
        if ch_names is None and X.shape[1] > CFG.TS_MAX_CHANNELS:
            try:
                ep = paradigm.get_data(dataset=dset, subjects=[s], return_epochs=True)[0]
                ch_names = list(ep.ch_names)
            except Exception as e:
                REP.warn(f"{name}: could not read channel names ({type(e).__name__}); TS channel subset will be index-based")
        REP.log(f"  [{k + 1}/{len(subjects)}] subject {s}: {X.shape[0]} trials x {X.shape[1]} ch x {X.shape[2]} samples "
                f"({time.time() - t0:.0f}s)  class counts {np.bincount(y, minlength=2).tolist()}")
        del X
    if len(used) < 3:
        raise RuntimeError(f"{name}: fewer than 3 subjects could be loaded")
    return Dataset(name, used, np.concatenate(covs), np.concatenate(trs), np.concatenate(ys), np.concatenate(subj),
                   np.concatenate(order), np.concatenate(sess), ch_names, classes,
                   note=f"MOABB {cls.__name__}, band {CFG.FMIN}-{CFG.FMAX} Hz, resample {CFG.RESAMPLE}")


def get_dataset(name, cache_dir):
    if name in SYN_SPECS:
        return make_synthetic(name, T=SYN_SPECS[name]["T"], **{k: v for k, v in SYN_SPECS[name].items() if k != "T"})
    path = os.path.join(cache_dir, f"{name}_covs_{cfg_signature(name)}.npz")
    if os.path.exists(path) and not CFG.FORCE_RECOMPUTE:
        REP.log(f"{name}: loading covariance cache {path}")
        return load_dataset_cache(name, path)
    ds = load_moabb(name)
    save_dataset_cache(ds, path); REP.log(f"{name}: covariance cache written")
    return ds



# ---- [legacy] pipelines and models
# =====================================================================================
# 5. PIPELINES (CSP, Euclidean-Alignment + CSP, Tangent space) AND MODELS
# =====================================================================================
def subject_prototypes(covs, slices, max_trials, seed):
    rng = np.random.default_rng(seed); out = []
    for a, b in slices:
        idx = np.arange(a, b)
        if len(idx) > max_trials:
            idx = np.sort(rng.choice(idx, max_trials, replace=False))
        out.append(riemann_mean(covs[idx]))
    return out


def ea_covariances(ds):
    """Euclidean Alignment (He & Wu 2020): whiten every subject by the inverse sqrt of its mean covariance."""
    out = np.empty_like(ds.covs)
    for a, b in ds.slices:
        raw = ds.covs[a:b] * ds.tr[a:b, None, None]
        Rih = powm_spd(raw.mean(0), -0.5)
        out[a:b] = trace_normalize(_sym(Rih @ raw @ Rih), CFG.COV_RIDGE)
    return out


def select_ts_channels(ch_names, C, max_ch):
    if C <= max_ch:
        return np.arange(C)
    if ch_names:
        low = {n.lower(): i for i, n in enumerate(ch_names)}
        sel = [low[n.lower()] for n in MOTOR_PREF if n.lower() in low][:max_ch]
        if len(sel) >= 8:
            return np.array(sorted(sel))
    return np.unique(np.linspace(0, C - 1, max_ch).round().astype(int))


class Pipe:
    def __init__(self, name, kind, covs, ds, ch_idx=None):
        self.name, self.kind, self.ds = name, kind, ds
        self.covs = np.ascontiguousarray(covs); self.C = self.covs.shape[1]
        self.flat = self.covs.reshape(len(self.covs), -1)
        self.ch_idx = ch_idx
        N, C = ds.N, self.C
        self.class_sum = np.zeros((N, 2, C, C)); self.class_n = np.zeros((N, 2))
        for s, (a, b) in enumerate(ds.slices):
            for c in (0, 1):
                m = ds.y[a:b] == c
                self.class_n[s, c] = m.sum()
                if m.any(): self.class_sum[s, c] = self.covs[a:b][m].sum(0)
        self.protos = None; self.cap_idx = None
        if kind == "ts":
            self.protos = subject_prototypes(self.covs, ds.slices, CFG.PROTO_MAX_TRIALS, CFG.SEED + 7)
            if ds.n_trials > CFG.TS_CAP_THRESHOLD_TRIALS:
                rng = np.random.default_rng(CFG.SEED + 11); self.cap_idx = []
                for a, b in ds.slices:
                    idx = np.arange(a, b)
                    self.cap_idx.append(np.sort(rng.choice(idx, min(len(idx), CFG.TS_TRAIN_CAP_PER_SUBJ), replace=False)))

    def train_block(self, s):
        """(covs, y) used to TRAIN on subject s (TS pipeline may cap the number of trials)."""
        a, b = self.ds.slices[s]
        if self.cap_idx is not None:
            return self.covs[self.cap_idx[s]], self.ds.y[self.cap_idx[s]]
        return self.covs[a:b], self.ds.y[a:b]

    def view(self, s):
        a, b = self.ds.slices[s]; return self.covs[a:b]


def build_pipelines(ds):
    pipes = OrderedDict()
    pipes["CSP"] = Pipe("CSP", "csp", ds.covs, ds)
    pipes["EA-CSP"] = Pipe("EA-CSP", "csp", ea_covariances(ds), ds)
    if CFG.TS_ENABLED:
        idx = select_ts_channels(ds.ch_names, ds.C, CFG.TS_MAX_CHANNELS)
        sub = ds.covs[:, idx[:, None], idx[None, :]] if len(idx) < ds.C else ds.covs
        sub = trace_normalize(sub, CFG.COV_RIDGE) if len(idx) < ds.C else sub
        pipes["TS"] = Pipe("TS", "ts", sub, ds, ch_idx=idx)
        if len(idx) < ds.C:
            REP.log(f"{ds.name}: TS pipeline uses {len(idx)} / {ds.C} channels "
                    f"({[ds.ch_names[i] for i in idx] if ds.ch_names else idx.tolist()})")
        if pipes["TS"].cap_idx is not None:
            REP.log(f"{ds.name}: TS training capped at {CFG.TS_TRAIN_CAP_PER_SUBJ} trials per subject (speed)")
    return pipes


class Model:
    def __init__(self, kind, W, Ris, mu, sd, clf):
        self.kind, self.W, self.Ris, self.mu, self.sd, self.clf = kind, W, Ris, mu, sd, clf

    def transform(self, covs):
        if self.kind == "csp":
            return csp_features(covs.reshape(len(covs), -1), self.W)
        return tangent_features(covs, self.Ris)

    def p1(self, covs):
        return self.clf.predict_proba((self.transform(covs) - self.mu) / self.sd)[:, 1]


def new_clf(Z, y, groups, Cs, seed):
    """Standardise + L2 logistic regression; C chosen by inner CV (grouped by subject for LOSO)."""
    from sklearn.linear_model import LogisticRegression, LogisticRegressionCV
    from sklearn.model_selection import GroupKFold, StratifiedKFold
    mu, sd = Z.mean(0), Z.std(0) + 1e-8
    Zs = (Z - mu) / sd
    splits = None
    if groups is not None:
        ug = np.unique(groups)
        if len(ug) >= 3:
            splits = list(GroupKFold(n_splits=int(min(5, len(ug)))).split(Zs, y, groups))
    else:
        k = int(min(3, np.bincount(y, minlength=2).min()))
        if k >= 2:
            splits = list(StratifiedKFold(k, shuffle=True, random_state=seed).split(Zs, y))
    if splits is None:
        clf = LogisticRegression(C=1.0, max_iter=500).fit(Zs, y)
    else:
        clf = LogisticRegressionCV(Cs=list(Cs), cv=splits, scoring="neg_log_loss", max_iter=300).fit(Zs, y)
    return mu, sd, clf


def fit_model(kind, covs_blocks, y_blocks, groups, seed, class_stats=None, ref=None):
    y = np.concatenate(y_blocks)
    if kind == "csp":
        if class_stats is None:
            S = np.stack([sum(b[yb == c].sum(0) for b, yb in zip(covs_blocks, y_blocks)) for c in (0, 1)])
            n = np.array([sum(np.sum(yb == c) for yb in y_blocks) for c in (0, 1)], float)
        else:
            S, n = class_stats
        W = csp_filters(S[0] / n[0], S[1] / n[1], CFG.N_CSP_PAIRS)
        Z = np.vstack([csp_features(b.reshape(len(b), -1), W) for b in covs_blocks]); Ris, Cs = None, CFG.LR_CS
    else:
        if ref is None:
            ref = riemann_mean(np.concatenate(covs_blocks))
        Ris = powm_spd(ref, -0.5); W, Cs = None, CFG.LR_CS_TS
        Z = np.vstack([tangent_features(b, Ris) for b in covs_blocks])
    mu, sd, clf = new_clf(Z, y, groups, Cs, seed)
    return Model(kind, W, Ris, mu, sd, clf)



# ---- [legacy] LOSO Target + fit_loso
class Target:
    def __init__(self, p_test, y_test, order, cal_p, cal_y, cal_subj):
        self.p_test, self.y_test, self.order, self.cal_p, self.cal_y, self.cal_subj = p_test, y_test, order, cal_p, cal_y, cal_subj


def fit_loso(pipe, train_subj, seed):
    blocks = [pipe.train_block(s) for s in train_subj]
    covs_b, y_b = [b[0] for b in blocks], [b[1] for b in blocks]
    groups = np.concatenate([np.full(len(b[1]), s) for b, s in zip(blocks, train_subj)])
    if pipe.kind == "csp":
        S = pipe.class_sum[train_subj].sum(0); n = pipe.class_n[train_subj].sum(0)
        return fit_model("csp", covs_b, y_b, groups, seed, class_stats=(S, n))
    ref = riemann_mean(np.stack([pipe.protos[s] for s in train_subj]))
    return fit_model("ts", covs_b, y_b, groups, seed, ref=ref)


# ---- [legacy] few-shot evaluation
def fs_eval(p, y, test_idx, q):
    S = make_sets(p[test_idx], q, q); yt = y[test_idx]
    inset = S[np.arange(len(yt)), yt]; size = S.sum(1); single = size == 1
    yhat = S[:, 1].astype(int)
    return dict(cov=float(inset.mean()), size=float(size.mean()), phi=float(single.mean()),
                selrisk=float(np.mean(yhat[single] != yt[single])) if single.any() else np.nan,
                q_inf=float(np.isinf(q)), n_eval=int(len(yt)))


# ---- [legacy] statistics helpers
def holm_adjust(p):
    p = np.asarray(p, float); adj = np.full(len(p), np.nan)
    ok = np.flatnonzero(np.isfinite(p)); m = len(ok)
    run = 0.0
    for rank, i in enumerate(ok[np.argsort(p[ok])]):
        run = max(run, (m - rank) * p[i]); adj[i] = min(1.0, run)
    return adj


def wilcoxon_p(d):
    from scipy.stats import wilcoxon
    d = np.asarray(d, float); d = d[np.isfinite(d)]
    if len(d) < 5 or np.allclose(d, 0):
        return np.nan
    try:
        return float(wilcoxon(d, zero_method="wilcox", alternative="two-sided").pvalue)
    except Exception:
        return np.nan


def boot_ci(x, rng, n_boot=None):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    if len(x) < 2:
        return (np.nan, np.nan)
    B = n_boot or CFG.N_BOOT
    v = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    lo, hi = np.percentile(v, [2.5, 97.5]); return float(lo), float(hi)



# =====================================================================================
# NEW CODE 1: infrastructure (state, per-item cache, statistics + formatting helpers)
# =====================================================================================
STATE = SimpleNamespace(out=None, cache=None, fig=None, force=False, fresh=set(), t_start=time.time(),
                        legacy=None, ctx={}, sections=[])
PIPES = list(CONFIG["PIPELINES"])


def cpath(section, ds, subj, tag):
    d = os.path.join(STATE.cache, section); os.makedirs(d, exist_ok=True)
    return os.path.join(d, f"{ds}_{subj}_{tag}.pkl")


def _load_pkl(path):
    with open(path, "rb") as f:
        return pickle.load(f)


def _save_pkl(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        pickle.dump(obj, f, protocol=4)
    os.replace(tmp, path)


def cached(section, ds, subj, tag, fn):
    """Return cache/<section>/<ds>_<subj>_<tag>.pkl if it exists (skip), else compute + store."""
    path = cpath(section, ds, subj, tag)
    if os.path.exists(path) and (not STATE.force or path in STATE.fresh):
        try:
            return _load_pkl(path)
        except Exception as e:
            REP.warn(f"corrupt cache file {path} ({type(e).__name__}) -> recomputed")
    obj = fn()
    _save_pkl(path, obj); STATE.fresh.add(path)
    return obj


def cache_exists(section, ds, subj, tag):
    return os.path.exists(cpath(section, ds, subj, tag))


def have_all(section, ds, subjects, tag):
    return all(cache_exists(section, ds, s, tag) for s in subjects)


# ----------------------------------------------------------------------- statistics helpers
def is_under(cov, thr):
    """strict 'coverage < thr' without the float artefact 0.9-0.05 = 0.85000000000000009"""
    return np.asarray(cov, float) < thr - 1e-9


def uc_thr(alpha):
    return 1.0 - alpha - CFG.UNDER_COV_MARGIN


def cp_ci(k, n, conf=0.95):
    from scipy.stats import beta
    if n <= 0:
        return (np.nan, np.nan)
    a = (1 - conf) / 2
    lo = 0.0 if k == 0 else float(beta.ppf(a, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(1 - a, k + 1, n - k))
    return lo, hi


def boot_mean_ci(x, seed=0, B=None):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    if len(x) < 2:
        return (np.nan, np.nan)
    B = B or CFG.N_BOOT
    v = x[np.random.default_rng(seed).integers(0, len(x), (B, len(x)))].mean(1)
    return tuple(float(z) for z in np.percentile(v, [2.5, 97.5]))


def poisson_binomial_pmf(ps):
    pmf = np.array([1.0])
    for p in ps:
        pmf = np.convolve(pmf, [1 - p, p])
    return pmf


def spearman_rho(x, y):
    from scipy.stats import rankdata
    x = np.asarray(x, float); y = np.asarray(y, float)
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 3:
        return np.nan
    rx, ry = rankdata(x[ok]), rankdata(y[ok])
    if rx.std() == 0 or ry.std() == 0:
        return np.nan
    return float(np.corrcoef(rx, ry)[0, 1])


def auc_score(y, s):
    from scipy.stats import rankdata
    y = np.asarray(y).astype(int); s = np.asarray(s, float)
    n1, n0 = int(y.sum()), int((1 - y).sum())
    if n1 == 0 or n0 == 0:
        return np.nan
    r = rankdata(s)
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


# ----------------------------------------------------------------------- formatting
def sig3(x, nd=3):
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "NA"
    x = float(x)
    if x == 0:
        return "0"
    return np.format_float_positional(x, precision=nd, unique=False, fractional=False, trim="k").rstrip(".")


def pc(x):          # fraction -> percent, 1 decimal
    return "NA" if x is None or not np.isfinite(x) else f"{100 * x:.1f}"


def pp(x):          # fraction difference -> percentage points, signed, 1 decimal
    return "NA" if x is None or not np.isfinite(x) else f"{100 * x:+.1f}"


def msd(x, kind="pct", nd=3):
    """Mean ± SD over subjects."""
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    if len(x) == 0:
        return "NA"
    sd = x.std(ddof=1) if len(x) > 1 else 0.0
    if kind == "pct":
        return f"{100 * x.mean():.1f} ± {100 * sd:.1f}"
    return f"{sig3(x.mean(), nd)} ± {sig3(sd, nd)}"


def rate_ci(flags, ci=True):
    flags = np.asarray(flags).astype(bool); n = len(flags); k = int(flags.sum())
    if n == 0:
        return "NA"
    s = f"{100 * k / n:.1f}% ({k}/{n})"
    if ci:
        lo, hi = cp_ci(k, n); s += f" [{100 * lo:.1f}, {100 * hi:.1f}]"
    return s


def p_disp(p):
    if p is None or not np.isfinite(p):
        return "NA"
    return "<0.001" if p < 1e-3 else sig3(p)


def p_exact(p):
    return "NA" if p is None or not np.isfinite(p) else f"{p:.3e}"


def md_table(df):
    if len(df) == 0:
        return "_(empty)_"
    cols = [str(c).replace("|", "\\|") for c in df.columns]
    L = ["| " + " | ".join(cols) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for _, r in df.iterrows():
        L.append("| " + " | ".join(str(v).replace("|", "\\|") for v in r.values) + " |")
    return "\n".join(L)


def wilcoxon_two_sided(x, y):
    """paired two-sided Wilcoxon on subject-level values (NaN pairs dropped); returns (N, mean_diff, ci_lo, ci_hi, p)"""
    x = np.asarray(x, float); y = np.asarray(y, float)
    ok = np.isfinite(x) & np.isfinite(y); d = (x - y)[ok]
    if len(d) < 3:
        return len(d), np.nan, np.nan, np.nan, np.nan
    lo, hi = boot_mean_ci(d, seed=11)
    return len(d), float(d.mean()), lo, hi, wilcoxon_p(d)


class Tests:
    """Collects paired contrasts; Holm is applied inside the family given for each contrast."""

    def __init__(self):
        self.rows = []

    def add(self, family, group, contrast, metric, a, b, unit="pct", extra=None):
        N, md, lo, hi, p = wilcoxon_two_sided(a, b)
        r = dict(family=family, group=group, contrast=contrast, metric=metric, N=N, mean_diff=md, ci_lo=lo, ci_hi=hi,
                 p_raw=p, unit=unit)
        if extra: r.update(extra)
        self.rows.append(r)

    def frame(self):
        df = pd.DataFrame(self.rows)
        if df.empty:
            return df
        df["p_holm"] = np.nan
        for _, g in df.groupby(["family", "group"]):
            df.loc[g.index, "p_holm"] = holm_adjust(g.p_raw.values)
        return df

    @staticmethod
    def render(df, fam_note=True):
        if len(df) == 0:
            return pd.DataFrame()
        out = []
        for _, r in df.iterrows():
            f = (lambda v: pp(v)) if r.unit == "pct" else (lambda v: sig3(v))
            out.append({"Holm family": r.family, "group": r.group, "contrast (A − B)": r.contrast, "metric": r.metric, "N": r.N,
                        "mean diff": f(r.mean_diff), "95% CI (boot)": f"[{f(r.ci_lo)}, {f(r.ci_hi)}]",
                        "p_raw": p_disp(r.p_raw), "p_raw (exact)": p_exact(r.p_raw),
                        "p_holm": p_disp(r.p_holm), "p_holm (exact)": p_exact(r.p_holm)})
        return pd.DataFrame(out)


class Report:
    def __init__(self):
        self.parts = []; self.counters = {}; self.tables = {}

    def h2(self, t): self.parts.append(f"\n## {t}\n")

    def text(self, t): self.parts.append(t + "\n")

    def table(self, sec, title, df, note=None):
        n = self.counters.get(sec, 0) + 1; self.counters[sec] = n
        name = f"T{sec}.{n}"
        self.parts.append(f"\n### {name} — {title}\n")
        if note: self.parts.append(f"_{note}_\n")
        self.parts.append(md_table(df) + "\n")
        self.tables[name] = df
        return name

    def render(self): return "\n".join(self.parts)


def savefig(fig, name):
    os.makedirs(STATE.fig, exist_ok=True)
    for ext in ("png", "pdf"):
        p = os.path.join(STATE.fig, f"{name}.{ext}")
        fig.savefig(p, dpi=CFG.DPI if ext == "png" else None, bbox_inches="tight")
        REP.files.append(os.path.relpath(p, STATE.out))
    import matplotlib.pyplot as plt
    plt.close(fig)


# =====================================================================================
# NEW CODE 2: dataset context + shared CORE (LOSO scores, within-subject, LOSO metrics) with per-item cache
# =====================================================================================
class _LegacyUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        return Target if name == "Target" else super().find_class(module, name)


def get_dataset_ext(name):
    ddir = os.path.join(STATE.cache, "data"); os.makedirs(ddir, exist_ok=True)
    fn = f"{name}_covs_{cfg_signature(name)}.npz"; dst = os.path.join(ddir, fn)
    if not os.path.exists(dst) and STATE.legacy and os.path.exists(os.path.join(STATE.legacy, fn)):
        shutil.copy(os.path.join(STATE.legacy, fn), dst); REP.log(f"{name}: re-using covariance cache from legacy dir")
    return get_dataset(name, ddir)


def target_dict(t, ds, p_test, cal_p, src, cross_parts):
    a, b = ds.slices[t]
    return dict(p_test=np.asarray(p_test), y_test=ds.y[a:b].copy(), order=ds.order[a:b].copy(), cal_p=np.asarray(cal_p),
                cal_y=np.concatenate([ds.y[ds.slices[s][0]:ds.slices[s][1]] for s in src]),
                cal_subj=np.concatenate([np.full(ds.n_of(s), s) for s in src]))


def to_target(d):
    return Target(d["p_test"], d["y_test"], d["order"], d["cal_p"], d["cal_y"], d["cal_subj"])


def legacy_loso(ds, pipe):
    if not STATE.legacy:
        return None
    sig = json.dumps(dict(sig=cfg_signature(ds.name), pipe=pipe.name, cs=CFG.LR_CS, cst=CFG.LR_CS_TS, np_=CFG.N_CSP_PAIRS,
                          N=ds.N, n=ds.n_trials, ts=(CFG.TS_MAX_CHANNELS, CFG.TS_TRAIN_CAP_PER_SUBJ, CFG.TS_CAP_THRESHOLD_TRIALS,
                                                      CFG.PROTO_MAX_TRIALS), seed=CFG.SEED), default=str)
    path = os.path.join(STATE.legacy, f"loso_{ds.name}_{pipe.name}_{hashlib.md5(sig.encode()).hexdigest()[:10]}.pkl")
    if not os.path.exists(path):
        return None
    with open(path, "rb") as f:
        tg = _LegacyUnpickler(f).load()
    REP.log(f"LOSO scores for {ds.name}/{pipe.name} loaded from legacy cache {path}")
    return [dict(p_test=np.asarray(t.p_test), y_test=np.asarray(t.y_test), order=np.asarray(t.order), cal_p=np.asarray(t.cal_p),
                 cal_y=np.asarray(t.cal_y), cal_subj=np.asarray(t.cal_subj)) for t in tg]


def _pair_row(ctx, pname, a):
    ds, pipe = ctx.ds, ctx.pipes[pname]; N = ds.N; all_s = list(range(N)); row = {}; checks = viol = 0
    for b in range(a + 1, N):
        train = [u for u in all_s if u not in (a, b)]
        checks += 1; viol += int((a in train) or (b in train))          # leak check: neither a nor b is a training subject
        mdl = fit_loso(pipe, train, CFG.SEED + a * 131 + b)
        row[b] = (mdl.p1(pipe.view(a)), mdl.p1(pipe.view(b)))
    return dict(row=row, checks=checks, viol=viol)


def _ptest(ctx, pname, t):
    ds, pipe = ctx.ds, ctx.pipes[pname]
    train = [u for u in range(ds.N) if u != t]
    mdl = fit_loso(pipe, train, CFG.SEED + 9999 + t)
    return dict(p=mdl.p1(pipe.view(t)), checks=1, viol=int(t in train))


def core_targets(ctx, pname):
    """List of Target for every held-out subject (subject-level cross-fitting, N-2 training subjects for the calibration scores)."""
    key = (ctx.name, pname)
    if key in ctx.targets:
        return ctx.targets[key]
    ds = ctx.ds; N = ds.N; name = ds.name
    paths_ok = have_all("core", name, range(N), f"{pname}_target") and not STATE.force
    if paths_ok or all(cpath("core", name, t, f"{pname}_target") in STATE.fresh for t in range(N)):
        tg = [to_target(_load_pkl(cpath("core", name, t, f"{pname}_target"))) for t in range(N)]
    else:
        leg = legacy_loso(ds, ctx.pipes[pname]) if not STATE.force else None
        leak = (None, None)
        if leg is not None:
            dicts = leg
        else:
            rows = {}; checks = viol = 0
            prog = Progress(N, f"LOSO pair-fits {name}/{pname}", 0.1)
            for a in range(N):
                r = cached("core", name, a, f"{pname}_pairs", lambda a=a: _pair_row(ctx, pname, a))
                rows[a] = r["row"]; checks += r["checks"]; viol += r["viol"]; prog.step()
            cross = [dict() for _ in range(N)]
            for a in range(N):
                for b, (pa, pb) in rows[a].items():
                    cross[b][a] = pa; cross[a][b] = pb
            dicts = []
            for t in range(N):
                pt = cached("core", name, t, f"{pname}_ptest", lambda t=t: _ptest(ctx, pname, t))
                checks += pt["checks"]; viol += pt["viol"]
                src = [s for s in range(N) if s != t]
                dicts.append(target_dict(t, ds, pt["p"], np.concatenate([cross[t][s] for s in src]), src, None))
            leak = (checks, viol)
        for t, d in enumerate(dicts):
            _save_pkl(cpath("core", name, t, f"{pname}_target"), d); STATE.fresh.add(cpath("core", name, t, f"{pname}_target"))
        _save_pkl(cpath("core", name, "all", f"{pname}_leak"), dict(checks=leak[0], viol=leak[1], legacy=leg is not None))
        tg = [to_target(d) for d in dicts]
    ctx.targets[key] = tg
    return tg


def _ws_compute(ctx, pname, s):
    """Body identical to run_within_subject (legacy) for one subject; metrics are stored for every alpha."""
    from sklearn.model_selection import StratifiedKFold
    ds, pipe = ctx.ds, ctx.pipes[pname]
    covs_s = pipe.view(s); a, b = ds.slices[s]; y_s = ds.y[a:b]; n_s = len(y_s)
    res = {al: [] for al in CFG.ALPHAS}
    for rep in range(CFG.WS_REPEATS):
        skf = StratifiedKFold(5, shuffle=True, random_state=CFG.SEED + 1000 * rep + s)
        test_folds = [te for _, te in skf.split(np.zeros(n_s), y_s)]
        folds = []
        for k in range(5):
            te, ca = test_folds[k], test_folds[(k + 1) % 5]
            tr = np.concatenate([test_folds[j] for j in range(5) if j not in (k, (k + 1) % 5)])   # 3 train / 1 cal / 1 test
            mdl = fit_model(pipe.kind, [covs_s[tr]], [y_s[tr]], None, CFG.SEED + s + k)
            folds.append(Fold(mdl.p1(covs_s[te]), y_s[te], mdl.p1(covs_s[ca]), y_s[ca], None))
        for al in CFG.ALPHAS:
            m, _ = pooled_eval(folds, al, abs(al - CFG.ALPHA) < 1e-12, CFG.THR_BASELINE)
            res[al].append(m)
    out = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for al in CFG.ALPHAS:
            out[al] = {k: float(np.nanmean([m[k] for m in res[al]])) for k in res[al][0]}
    return dict(rows=out, n_test=n_s, n_cal=len(test_folds[0]))


def _heur_weights(ctx, t, tg):
    D = ctx.D; N = ctx.ds.N; src = [s for s in range(N) if s != t]
    med = float(np.median(D[np.ix_(src, src)][np.triu_indices(len(src), 1)]))
    return np.exp(-CFG.GAMMA_MAIN * D[t].copy() / med)[tg.cal_subj]


def _loso_compute(ctx, pname, t):
    tg = core_targets(ctx, pname)[t]
    u = _heur_weights(ctx, t, tg); m_sz = int(ctx.n_cal_ws[t]); out = {}
    for al in CFG.ALPHAS:
        main_al = abs(al - CFG.ALPHA) < 1e-12
        full, _ = pooled_eval([Fold(tg.p_test, tg.y_test, tg.cal_p, tg.cal_y, {"w": u})], al, main_al, CFG.THR_BASELINE)
        ms_ = []
        for d in range(CFG.SIZE_MATCH_DRAWS):
            rng = np.random.default_rng([CFG.SEED, 101, t, d]); sub = stratified_pick(tg.cal_y, m_sz, rng)
            mm, _ = pooled_eval([Fold(tg.p_test, tg.y_test, tg.cal_p[sub], tg.cal_y[sub], None)], al, main_al, CFG.THR_BASELINE); ms_.append(mm)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            matched = {k: float(np.nanmean([x[k] for x in ms_])) for k in ms_[0]}
        out[al] = dict(full=full, matched=matched)
    return dict(rows=out, n_test=len(tg.y_test), n_cal=len(tg.cal_y), n_cal_matched=m_sz)


def get_ctx(name):
    if name in STATE.ctx:
        return STATE.ctx[name]
    ds = get_dataset_ext(name)
    pipes = build_pipelines(ds)
    protos0 = subject_prototypes(ds.covs, ds.slices, CFG.PROTO_MAX_TRIALS, CFG.SEED + 3)
    D = pairwise_riemann(protos0)
    n_cal_ws = np.array([int(round(ds.n_of(s) / 5)) for s in range(ds.N)])
    ctx = SimpleNamespace(name=name, ds=ds, pipes=pipes, protos0=protos0, D=D, n_cal_ws=n_cal_ws, targets={}, space_cache=None)
    cnt = np.array([[np.sum(ds.y[a:b] == c) for c in (0, 1)] for a, b in ds.slices])
    meta = dict(name=name, N=ds.N, subjects=list(ds.subjects), n_trials=cnt.sum(1).tolist(), n_class1=cnt[:, 1].tolist(), C=ds.C,
                classes=list(ds.classes), note=ds.note, pipelines=list(pipes.keys()),
                ts_channels=(len(pipes["TS"].ch_idx) if "TS" in pipes else None))
    _save_pkl(cpath("core", name, "all", "meta"), meta)
    REP.check(f"{name}: covariances finite, both classes >= 20 trials / subject", np.isfinite(ds.covs).all() and bool((cnt >= 20).all()),
              f"N={ds.N}, trials/subject median={int(np.median(cnt.sum(1)))}")
    STATE.ctx[name] = ctx
    return ctx


def run_core(name):
    """Compute (or skip, if cached) everything shared by the sections: LOSO scores, WS and LOSO metrics for every alpha."""
    ctx = get_ctx(name); N = ctx.ds.N
    for pname in [p for p in PIPES if p in ctx.pipes]:
        with REP.stage(f"core {name}/{pname}: within-subject"):
            for s in range(N):
                cached("core", name, s, f"{pname}_ws", lambda s=s: _ws_compute(ctx, pname, s))
        with REP.stage(f"core {name}/{pname}: LOSO scores + metrics"):
            if not have_all("core", name, range(N), f"{pname}_loso") or STATE.force:
                core_targets(ctx, pname)
            for t in range(N):
                cached("core", name, t, f"{pname}_loso", lambda t=t: _loso_compute(ctx, pname, t))


def core_complete(name):
    meta = cpath("core", name, "all", "meta")
    if not os.path.exists(meta):
        return False
    m = _load_pkl(meta); N = m["N"]
    return all(have_all("core", name, range(N), f"{p}_ws") and have_all("core", name, range(N), f"{p}_loso") for p in m["pipelines"])


def read_meta(name):
    p = cpath("core", name, "all", "meta")
    return _load_pkl(p) if os.path.exists(p) else None


def collect_main(datasets):
    """Per-subject table (dataset, pipeline, protocol, subject, alpha, metrics...) from the cache only."""
    rows = []; sid = 0; sid_map = {}
    for name in datasets:
        meta = read_meta(name)
        if meta is None: continue
        N = meta["N"]
        for s in range(N):
            sid_map[(name, s)] = sid; sid += 1
        for pname in meta["pipelines"]:
            for s in range(N):
                pw, pl = cpath("core", name, s, f"{pname}_ws"), cpath("core", name, s, f"{pname}_loso")
                if not (os.path.exists(pw) and os.path.exists(pl)): continue
                w, l = _load_pkl(pw), _load_pkl(pl)
                for al in CFG.ALPHAS:
                    base = dict(dataset=name, pipeline=pname, subject=s, subject_id=meta["subjects"][s], sid=sid_map[(name, s)], alpha=al)
                    rows.append(dict(base, protocol="WS", n_test=w["n_test"], n_cal=w["n_cal"], **w["rows"][al]))
                    rows.append(dict(base, protocol="LOSO-matched", n_test=l["n_test"], n_cal=l["n_cal_matched"], **l["rows"][al]["matched"]))
                    rows.append(dict(base, protocol="LOSO-full", n_test=l["n_test"], n_cal=l["n_cal"], **l["rows"][al]["full"]))
    df = pd.DataFrame(rows)
    if len(df):
        for p in ("std", "mon", "w"):
            if f"{p}_cov" in df:
                df[f"{p}_dev"] = (df[f"{p}_cov"] - (1 - df["alpha"])).abs()
    return df, sid_map


# =====================================================================================
# NEW CODE 3: SECTION 1 - sensitivity analyses and statistical corrections
# =====================================================================================
def groups_of(df, datasets):
    out = [(DISP[d], df[df.dataset == d]) for d in datasets if len(df) and (df.dataset == d).any()]
    if len(out) > 1:
        out.append((DISP["ALL"], df))
    return out


def sub(df, **kw):
    m = np.ones(len(df), bool)
    for k, v in kw.items():
        m &= np.asarray(np.isclose(df[k], v) if k == "alpha" else (df[k] == v))
    return df[m]


def ser(df, col, **kw):
    d = sub(df, **kw).sort_values("sid")
    return pd.Series(d[col].values, index=d.sid.values) if len(d) and col in d else pd.Series(dtype=float)


def _audit(ctx, tg):
    alpha = CFG.ALPHA; p, y = tg.p_test, tg.y_test; chrono = np.argsort(tg.order, kind="stable")
    s_true = np.where(y == 1, 1 - p, p); n_t = len(y); out = {}
    for n in CFG.PREFIX_N:
        if n_t - n < 1:
            continue
        cal, test = chrono[:n], chrono[n:]
        q = conformal_q(s_true[cal], alpha); sm = set_metrics(y[test], make_sets(p[test], q, q), alpha)
        out[n] = dict(share1=float(y[cal].mean()), single=bool(len(np.unique(y[cal])) == 1), test_share1=float(y[test].mean()),
                      cov=sm["cov"], cov0=sm["cov0"], cov1=sm["cov1"], size=sm["size"])
    return out


def run_s1(name):
    ctx = get_ctx(name)
    with REP.stage(f"S1 prefix audit {name}"):
        tg = core_targets(ctx, "CSP")
        for t in range(ctx.ds.N):
            cached("s1", name, t, "audit", lambda t=t: _audit(ctx, tg[t]))


def report_s1(R, main, sid_map, datasets):
    R.h2("۱. حساسیت و اصلاحات آماری (Section 1)")
    if len(main) == 0:
        R.text("_Section 1 data not found in cache._"); return
    a0 = CFG.ALPHA; thrs = CFG.UC_THRESHOLDS
    # ---- T1.1 thresholds / quantiles / Clopper-Pearson
    rows = []
    for pname in PIPES:
        for lab, g in groups_of(main, datasets):
            for proto in ("WS", "LOSO-matched", "LOSO-full"):
                d = sub(g, pipeline=pname, protocol=proto, alpha=a0)
                if len(d) == 0: continue
                c = d.std_cov.values
                r = {"pipeline": pname, "dataset": lab, "protocol": proto, "N": len(c), "Cov mean ± SD (%)": msd(c),
                     "min (%)": pc(c.min()), "q05 (%)": pc(np.percentile(c, 5)), "q10 (%)": pc(np.percentile(c, 10))}
                for th in thrs:
                    r[f"under-cov < {100 * th:.0f}%  rate (k/N) [CP 95% CI]"] = rate_ci(is_under(c, th))
                rows.append(r)
    R.table(1, "Per-subject coverage tail behaviour (Standard CP, α = 0.10, nominal 90%)", pd.DataFrame(rows),
            f"Cov = per-subject empirical coverage; protocol WS = within-subject, LOSO-matched = size-matched calibration ({CFG.SIZE_MATCH_DRAWS} draws averaged per subject), LOSO-full = full source calibration. "
            "CI = exact Clopper–Pearson 95%. Rates are subject-level (one indicator per subject).")
    # ---- T1.2 Table-I analogue for several alpha
    rows = []
    for lab, g in groups_of(main, datasets):
        for al in CFG.ALPHAS:
            for proto in ("WS", "LOSO-matched", "LOSO-full"):
                d = sub(g, pipeline="CSP", protocol=proto, alpha=al)
                if len(d) == 0: continue
                c = d.std_cov.values
                rows.append({"dataset": lab, "α": al, "nominal (%)": f"{100 * (1 - al):.0f}", "protocol": proto, "N": len(d),
                             "Cov mean ± SD (%)": msd(c), "SD of Cov (pp)": pc(np.std(c, ddof=1) if len(c) > 1 else np.nan),
                             "|Cov−(1−α)| mean ± SD (pp)": msd(d.std_dev.values), "Set size mean ± SD": msd(d.std_size.values, "num", 3),
                             f"under-cov (< 1−α−5pp) rate (k/N) [CP CI]": rate_ci(is_under(c, uc_thr(al)))})
    R.table(1, "Table-I analogue for α ∈ {0.05, 0.10, 0.20} (CSP pipeline, Standard CP)", pd.DataFrame(rows),
            "Under-coverage threshold is 1−α−0.05 (0.90, 0.85, 0.75).")
    # ---- T1.3 Table-II analogue + tests
    variants = [("CSP", "std", "Standard CP"), ("CSP", "w", "Cov-weighted CP (heuristic)"), ("CSP", "mon", "Mondrian CP"),
                ("EA-CSP", "std", "EA + Standard CP"), ("TS", "std", "TS + Standard CP")]
    T = Tests(); rows = []
    for lab, g in groups_of(main, datasets):
        for al in CFG.ALPHAS:
            base = ser(g, "std_dev", pipeline="CSP", protocol="LOSO-full", alpha=al)
            for pname, meth, vl in variants:
                d = sub(g, pipeline=pname, protocol="LOSO-full", alpha=al)
                if len(d) == 0 or f"{meth}_cov" not in d or d[f"{meth}_cov"].isna().all(): continue
                c = d[f"{meth}_cov"].values
                row = {"dataset": lab, "α": al, "method": vl, "N": len(d), "Cov mean ± SD (%)": msd(c),
                       "|Cov−(1−α)| mean ± SD (pp)": msd(d[f"{meth}_dev"].values), "class gap (pp)": msd(d[f"{meth}_gap"].values),
                       "Set size": msd(d[f"{meth}_size"].values, "num", 3), "under-cov rate (k/N)": rate_ci(is_under(c, uc_thr(al)), ci=False)}
                if vl != "Standard CP":
                    T.add(f"F1.3 {lab} α={al}", lab, f"{vl} vs Standard CP", "|Cov−(1−α)|", ser(g, f"{meth}_dev", pipeline=pname, protocol="LOSO-full", alpha=al), base)
                rows.append(row)
    tdf = T.frame()
    pr = {(r.group, r.family.split("α=")[1], r.contrast.replace(" vs Standard CP", "")): (r.p_raw, r.p_holm) for _, r in tdf.iterrows()} if len(tdf) else {}
    for r in rows:
        k = (r["dataset"], str(r["α"]), r["method"])
        r["p_raw vs Standard"], r["p_holm vs Standard"] = (p_disp(pr[k][0]), p_disp(pr[k][1])) if k in pr else ("—", "—")
    R.table(1, "Table-II analogue for α ∈ {0.05, 0.10, 0.20} (LOSO-full; p-values: paired Wilcoxon on |Cov−(1−α)| vs Standard CP)", pd.DataFrame(rows),
            "Holm family = the 4 non-Standard methods within (dataset, α). The heuristic covariance weighting is kept only as a negative-result row; it is superseded by the density-ratio weighting of Section 4.")
    R.table(1, "Detailed paired tests behind T1.3", Tests.render(tdf))
    # ---- T1.5 prefix audit
    rows = []
    for name in datasets:
        meta = read_meta(name)
        if meta is None: continue
        aud = [_load_pkl(cpath("s1", name, t, "audit")) for t in range(meta["N"]) if cache_exists("s1", name, t, "audit")]
        if not aud: continue
        for n in CFG.PREFIX_N:
            a = [x[n] for x in aud if n in x]
            if not a: continue
            sh = np.array([x["share1"] for x in a]); sg = np.array([x["single"] for x in a]); cv = np.array([x["cov"] for x in a])
            rows.append({"dataset": DISP[name], "n (first stored trials)": n, "N": len(a), "class-1 share in prefix mean ± SD (%)": msd(sh),
                         "single-class prefix (k/N)": rate_ci(sg), "class-1 share in remaining trials (%)": pc(np.mean([x["test_share1"] for x in a])),
                         "chronological Cov mean ± SD (%)": msd(cv), "Cov class 0 (%)": pc(np.nanmean([x["cov0"] for x in a])),
                         "Cov class 1 (%)": pc(np.nanmean([x["cov1"] for x in a])), "subjects < 85% (k/N)": rate_ci(is_under(cv, uc_thr(a0)), ci=False)})
    R.table(1, "Audit of the first-n stored trials (CSP, α = 0.10): class balance and chronological-calibration coverage", pd.DataFrame(rows),
            "'Apparent coverage' of the chronological protocol = coverage on all trials after the first n, with the quantile calibrated on the first n. "
            "Use this table to substantiate or delete the '≈75% apparent coverage' statement for Cho2017.")
    # ---- figure
    try:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        ds_present = [d for d in datasets if (main.dataset == d).any()]
        fig, axs = plt.subplots(1, len(ds_present), figsize=(3.4 * len(ds_present), 3.2), squeeze=False, sharey=True)
        for ax, d in zip(axs[0], ds_present):
            data = [sub(main, dataset=d, pipeline="CSP", protocol=pr_, alpha=a0).std_cov.values for pr_ in ("WS", "LOSO-matched", "LOSO-full")]
            ax.boxplot(data, showmeans=True); ax.set_xticks([1, 2, 3]); ax.set_xticklabels(["WS", "LOSO\nmatched", "LOSO\nfull"])
            for i, v in enumerate(data):
                ax.scatter(np.random.default_rng(0).normal(i + 1, 0.05, len(v)), v, s=8, alpha=.5)
            ax.axhline(0.90, ls="--", c="k", lw=.7); ax.axhline(0.85, ls=":", c="r", lw=.7); ax.set_title(DISP[d], fontsize=9)
        axs[0][0].set_ylabel("per-subject coverage")
        savefig(fig, "fig_s1_coverage_distribution")
    except Exception as e:
        REP.error("fig S1", e)


# =====================================================================================
# NEW CODE 4: SECTION 2 - Beta / Beta-Binomial theory, n_min, EA + few-shot
# =====================================================================================
def conf_k(n, alpha):
    return int(np.ceil((n + 1) * (1 - alpha) - 1e-9))


def p_under_inf(n, alpha, thr):
    """P(Cov < thr) for an infinite test set: Cov | Dcal ~ Beta(k, n+1-k), k = ceil((n+1)(1-alpha)).  k > n -> full sets -> 0."""
    from scipy.stats import beta
    k = conf_k(n, alpha)
    return 0.0 if k > n else float(beta.cdf(thr - 1e-12, k, n + 1 - k))


def p_under_bb(n, m, alpha, thr):
    """P(X/m < thr), X ~ BetaBinomial(m, k, n+1-k) : finite test set of m trials."""
    from scipy.stats import betabinom
    k = conf_k(n, alpha)
    if k > n:
        return 0.0
    c = int(np.ceil(thr * m - 1e-9)) - 1
    return 0.0 if c < 0 else float(betabinom.cdf(c, m, k, n + 1 - k))


def nmin_table():
    rows = []; eps = CFG.NMIN_EPS
    for al in CFG.ALPHAS:
        thr = 1 - al - eps
        ns = np.arange(1, CFG.NMIN_MAX + 1)
        valid = np.array([conf_k(n, al) <= n for n in ns])
        for dl in CFG.NMIN_DELTAS:
            pinf = np.array([p_under_inf(n, al, thr) if v else np.nan for n, v in zip(ns, valid)])
            pbb = np.array([p_under_bb(n, CFG.NMIN_FINITE_M, al, thr) if v else np.nan for n, v in zip(ns, valid)])
            def first(p):
                ok = np.flatnonzero(valid & (p <= dl)); return int(ns[ok[0]]) if len(ok) else None
            def stable(p):
                bad = np.flatnonzero(valid & ~(p <= dl))
                if len(bad) == 0: return int(ns[valid][0])
                return int(ns[bad[-1]] + 1) if bad[-1] + 1 < len(ns) else None
            n1, n2, n3 = first(pinf), stable(pinf), first(pbb)
            rows.append(dict(alpha=al, eps=eps, delta=dl, thr=thr, n_min_inf=n1, n_min_inf_stable=n2, n_min_finite=n3,
                             p_at_nmin=(p_under_inf(n1, al, thr) if n1 else np.nan)))
    return pd.DataFrame(rows)


def _fs_runs(ctx, pname, t, tg):
    """random few-shot (30 class-stratified draws, same RNG scheme as the main pipeline) + single chronological run."""
    alpha = CFG.ALPHA; p, y = tg.p_test, tg.y_test; n_t = len(y)
    chrono = np.argsort(tg.order, kind="stable"); s_true = np.where(y == 1, 1 - p, p); out = {}
    for n in CFG.THEORY_N:
        if n_t - n < CFG.MIN_TEST:
            continue
        cov, size = [], []
        for sd in range(CFG.N_SEEDS):
            rng = np.random.default_rng([CFG.SEED, 202, t, n, sd]); pick = stratified_pick(y, n, rng)
            mask = np.ones(n_t, bool); mask[pick] = False
            r = fs_eval(p, y, np.flatnonzero(mask), conformal_q(s_true[pick], alpha)); cov.append(r["cov"]); size.append(r["size"])
        rc = fs_eval(p, y, chrono[n:], conformal_q(s_true[chrono[:n]], alpha))
        out[n] = dict(m=n_t - n, cov=np.array(cov), size=np.array(size), chrono_cov=rc["cov"], chrono_size=rc["size"])
    return out


def run_s2(name):
    ctx = get_ctx(name)
    for pname in ("CSP", "EA-CSP"):
        if pname not in ctx.pipes: continue
        with REP.stage(f"S2 few-shot {name}/{pname}"):
            tg = core_targets(ctx, pname)
            for t in range(ctx.ds.N):
                cached("s2", name, t, f"{pname}_fewshot", lambda t=t: _fs_runs(ctx, pname, t, tg[t]))


def load_s2(datasets):
    """-> long DataFrame, one row per (dataset, pipeline, subject, n) with run-level arrays summarised"""
    rows = []; sid = 0
    for name in datasets:
        meta = read_meta(name)
        if meta is None: continue
        for t in range(meta["N"]):
            for pname in ("CSP", "EA-CSP"):
                path = cpath("s2", name, t, f"{pname}_fewshot")
                if not os.path.exists(path): continue
                for n, r in _load_pkl(path).items():
                    cov = r["cov"]; thr = uc_thr(CFG.ALPHA)
                    rows.append(dict(dataset=name, pipeline=pname, subject=t, sid=sid + t, n=n, m=r["m"], cov=cov.mean(), dev=np.abs(cov - (1 - CFG.ALPHA)).mean(),
                                     size=r["size"].mean(), run_uc=float(is_under(cov, thr).mean()), seedavg_uc=float(is_under(cov.mean(), thr)),
                                     chrono_cov=r["chrono_cov"], chrono_uc=float(is_under(r["chrono_cov"], thr)), chrono_size=r["chrono_size"]))
        sid += meta["N"]
    return pd.DataFrame(rows)


def report_s2(R, datasets):
    R.h2("۲. تئوری Beta و few-shot (Section 2)")
    fs = load_s2(datasets)
    a0 = CFG.ALPHA; thr = uc_thr(a0)
    if len(fs) == 0:
        R.text("_Section 2 data not found in cache._")
    else:
        csp = fs[fs.pipeline == "CSP"]
        rows = []
        for lab, g in groups_of(csp.assign(dataset=csp.dataset), datasets):
            for n in CFG.THEORY_N:
                d = g[g.n == n]
                if len(d) == 0: continue
                th_bb = np.mean([p_under_bb(n, int(m), a0, thr) for m in d.m]); th_inf = p_under_inf(n, a0, thr)
                k_runs = int(round(d.run_uc.sum() * CFG.N_SEEDS)); n_runs = len(d) * CFG.N_SEEDS
                lo, hi = cp_ci(k_runs, n_runs); blo, bhi = boot_mean_ci(d.run_uc.values, seed=5)
                row = {"dataset": lab, "n": n, "N subj. (eligible)": len(d), "k=⌈(n+1)(1−α)⌉": conf_k(n, a0),
                       "P_theory Beta (m=∞) (%)": pc(th_inf), "P_theory Beta-Binomial (m=N_trials−n) (%)": pc(th_bb),
                       "empirical single-run under-cov (%)": pc(d.run_uc.mean()),
                       "binomial CP 95% CI, runs treated independent (%)": f"[{100 * lo:.1f}, {100 * hi:.1f}] (runs={n_runs})",
                       "cluster-bootstrap 95% CI over subjects (%)": f"[{100 * blo:.1f}, {100 * bhi:.1f}]",
                       "empirical − theory BB (pp)": pp(d.run_uc.mean() - th_bb),
                       "seed-averaged subject under-cov (k/N)": rate_ci(d.seedavg_uc.values.astype(bool), ci=False),
                       "mean Cov (%)": pc(d["cov"].mean())}
                rows.append(row)
        R.table(2, "Theory vs. empirical single-run under-coverage, random few-shot (CSP, α = 0.10, under-cov = Cov < 85%)", pd.DataFrame(rows),
                "Theory: Cov | Dcal ~ Beta(k, n+1−k) (Cov<0.85 with m=∞) and X ~ BetaBinomial(m, k, n+1−k) for a finite test set (X/m < 0.85), averaged over the eligible subjects. "
                "Seed-averaged under-coverage ≈ 0 is a direct consequence of CP expectation validity, not an EEG-specific finding. n only where N_trials − n ≥ MIN_TEST.")
        rows = []
        for name in datasets:
            d0 = csp[(csp.dataset == name)]
            if len(d0) == 0 or name == "Cho2017": continue
            for n in CFG.THEORY_N:
                d = d0[d0.n == n]
                if len(d) == 0: continue
                ps = [p_under_bb(n, int(m), a0, thr) for m in d.m]; k = int(d.chrono_uc.sum()); pmf = poisson_binomial_pmf(ps)
                rows.append({"dataset": DISP[name], "n": n, "N": len(d), "chronological under-cov observed (k/N)": f"{k}/{len(d)} ({100 * k / len(d):.1f}%)",
                             "expected under theory (count)": sig3(sum(ps)), "expected (%)": pc(np.mean(ps)),
                             "P(count ≥ observed) (Poisson-binomial)": sig3(float(pmf[k:].sum())), "P(count ≤ observed)": sig3(float(pmf[:k + 1].sum())),
                             "chronological mean Cov (%)": pc(d.chrono_cov.mean())})
        R.table(2, "Chronological calibration (BNCI only) vs. the exchangeability prediction", pd.DataFrame(rows),
                "Single run per subject; Poisson-binomial tail probabilities use each subject's own Beta-Binomial under-coverage probability. Cho2017 is excluded (stored trial order is class-grouped, not chronological).")
    # ---- n_min
    nm = nmin_table().rename(columns={"n_min_inf_stable": "n_min (m=∞), stable: condition holds for ALL n' ≥ n_min", "n_min_inf": "first n meeting the bound (m=∞; non-monotone in n)",
                                      "n_min_finite": f"first n meeting the bound (m={CFG.NMIN_FINITE_M})", "p_at_nmin": "P(Cov<thr) at first n (m=∞)"})
    nm = nm[["alpha", "eps", "delta", "thr", "n_min (m=∞), stable: condition holds for ALL n' ≥ n_min", "first n meeting the bound (m=∞; non-monotone in n)",
             f"first n meeting the bound (m={CFG.NMIN_FINITE_M})", "P(Cov<thr) at first n (m=∞)"]]
    for c in nm.columns:
        nm[c] = nm[c].map(lambda v: "—" if v is None or (isinstance(v, float) and np.isnan(v)) else (str(int(v)) if ("n_min" in c or c.startswith("first n")) else sig3(v)))
    R.table(2, "n_min(α, ε = 0.05, δ): smallest n with P(Cov < 1−α−ε) ≤ δ", nm,
            "Headline n_min = smallest n from which P(Cov<1−α−ε) ≤ δ holds for every larger n (P is not monotone in n because k = ⌈(n+1)(1−α)⌉ jumps, e.g. tiny n with k = n). Only n with k ≤ n (non-trivial sets) are considered. — = never reached up to NMIN_MAX (for finite m the binomial noise sets a floor).")
    # ---- EA + few-shot
    if len(fs):
        T = Tests(); rows = []
        for lab, g in groups_of(fs, datasets):
            for n in CFG.EA_FEWSHOT_N:
                a = g[(g.pipeline == "CSP") & (g.n == n)].set_index("sid"); b = g[(g.pipeline == "EA-CSP") & (g.n == n)].set_index("sid")
                idx = a.index.intersection(b.index)
                if len(idx) == 0: continue
                a, b = a.loc[idx], b.loc[idx]
                for nm, d in (("CSP", a), ("EA-CSP", b)):
                    rows.append({"dataset": lab, "n": n, "pipeline": nm, "N": len(d), "Cov mean ± SD (%)": msd(d["cov"].values),
                                 "|Cov−0.90| mean ± SD (pp)": msd(d.dev.values), "Set size": msd(d["size"].values, "num", 3),
                                 "single-run under-cov (%)": pc(d.run_uc.mean()), "seed-averaged under-cov (k/N)": rate_ci(d.seedavg_uc.values.astype(bool), ci=False)})
                for met, col, unit in (("|Cov−0.90|", "dev", "pct"), ("Cov", "cov", "pct"), ("set size", "size", "num"), ("single-run under-cov rate", "run_uc", "pct")):
                    T.add(f"F2.EA {lab} / {met}", lab, f"EA-CSP vs CSP (n={n})", met, b[col].values, a[col].values, unit)
        R.table(2, "EA + random few-shot vs CSP + random few-shot (30 class-stratified draws per subject and n)", pd.DataFrame(rows))
        R.table(2, "Paired Wilcoxon (EA-CSP − CSP), subject-level means over the 30 draws", Tests.render(T.frame()),
                "Holm family = the three n values for a given (dataset, metric).")
    # ---- figure
    try:
        if len(fs) == 0: return
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        ds_present = [d for d in datasets if (fs.dataset == d).any()]
        fig, axs = plt.subplots(1, len(ds_present), figsize=(3.6 * len(ds_present), 3.3), squeeze=False, sharey=True)
        for ax, d in zip(axs[0], ds_present):
            g = fs[(fs.dataset == d) & (fs.pipeline == "CSP")]
            ns = [n for n in CFG.THEORY_N if (g.n == n).any()]
            ax.plot(ns, [100 * p_under_inf(n, a0, thr) for n in ns], "k--", label="Beta (m=∞)")
            ax.plot(ns, [100 * np.mean([p_under_bb(n, int(m), a0, thr) for m in g[g.n == n].m]) for n in ns], "k-", label="Beta-Binomial")
            ax.plot(ns, [100 * g[g.n == n].run_uc.mean() for n in ns], "o-", label="empirical (random)")
            if d != "Cho2017":
                ax.plot(ns, [100 * g[g.n == n].chrono_uc.mean() for n in ns], "s:", label="chronological")
            ax.set_title(DISP[d], fontsize=9); ax.set_xlabel("n calibration trials")
        axs[0][0].set_ylabel("single-run under-coverage (%)"); axs[0][-1].legend(fontsize=7)
        savefig(fig, "fig_s2_beta_theory_vs_empirical")
    except Exception as e:
        REP.error("fig S2", e)


# =====================================================================================
# NEW CODE 5: SECTION 3 - fair selective-classification baselines and CRC (unconditional false-decisive rate)
# =====================================================================================
METHOD_ORDER = ["No abstention", "Fixed threshold max p>=0.90", "Source-matched threshold", "CP-singleton (alpha=0.10)"] + \
               [f"CRC r={r:.2f}" for r in CONFIG["CRC_R"]]


def crc_tau(conf_cal, err_cal, r, grid):
    """tau_hat = min{tau in grid : n/(n+1) * mean_i L_i(tau) + 1/(n+1) <= r},  L_i(tau) = 1[conf_i >= tau AND err_i]."""
    n = len(conf_cal); ec = np.sort(conf_cal[err_cal])
    risks = (len(ec) - np.searchsorted(ec, grid, side="left")) / n              # non-increasing in tau
    bound = n / (n + 1) * risks + 1.0 / (n + 1)
    ok = np.flatnonzero(bound <= r + 1e-12)
    return (float(grid[ok[0]]), float(risks[ok[0]]), float(bound[ok[0]])) if len(ok) else (np.inf, np.nan, np.nan)


def matched_tau(conf_cal, phi_src):
    """threshold on max p-hat whose decisive rate on the SOURCE calibration set equals the CP-singleton decisive rate."""
    srt = np.sort(conf_cal); cand = np.unique(conf_cal)
    rates = (len(srt) - np.searchsorted(srt, cand, side="left")) / len(srt)
    diff = np.abs(rates - phi_src); best = np.flatnonzero(diff <= diff.min() + 1e-12)[-1]
    return float(cand[best])


def _sel_target(tg, alpha):
    p, y = tg.p_test, tg.y_test; conf = np.maximum(p, 1 - p); err = (p >= 0.5).astype(int) != y
    cp_, cy = tg.cal_p, tg.cal_y; cconf = np.maximum(cp_, 1 - cp_); cerr = (cp_ >= 0.5).astype(int) != cy
    s_cal = np.where(cy == 1, 1 - cp_, cp_); q = conformal_q(s_cal, alpha)
    S = make_sets(p, q, q); size = S.sum(1); Sc = make_sets(cp_, q, q); sizec = Sc.sum(1)
    tau_m = matched_tau(cconf, float((sizec == 1).mean()))
    tau_cp = np.inf if not np.isfinite(q) else max(q, 1 - q)
    rule = (lambda c: c > q) if q >= 0.5 else (lambda c: c >= 1 - q)              # singleton  <=>  threshold on max p-hat
    mism = int((rule(conf) != (size == 1)).sum() + (rule(cconf) != (sizec == 1)).sum())
    dec = {"No abstention": np.ones(len(y), bool), "Fixed threshold max p>=0.90": conf >= CFG.THR_BASELINE,
           "Source-matched threshold": conf >= tau_m, "CP-singleton (alpha=0.10)": size == 1}
    grid = np.linspace(*CFG.CRC_GRID); crc = {}
    for r in CFG.CRC_R:
        tau, emp, bnd = crc_tau(cconf, cerr, r, grid)
        dec[f"CRC r={r:.2f}"] = (conf >= tau) if np.isfinite(tau) else np.zeros(len(y), bool)
        crc[r] = dict(tau=tau, emp=emp, bound=bnd, ok=(not np.isfinite(tau)) or (bnd <= r + 1e-12))
    meth = {}
    for k, d in dec.items():
        meth[k] = dict(dr=float(d.mean()), fdr=float((d & err).mean()), cr=float(err[d].mean()) if d.any() else np.nan, n_dec=int(d.sum()))
    ar, ao = aurc_values(y, p); _, risk = risk_coverage(y, p)
    g = np.linspace(0.05, 1.0, CFG.RC_GRID_PTS); rc = risk[np.clip(np.ceil(g * len(y)).astype(int) - 1, 0, len(y) - 1)]
    return dict(methods=meth, crc=crc, empty=float((size == 0).mean()), full=float((size == 2).mean()), q=q, tau_m=tau_m, tau_cp=tau_cp,
                agree=float((dec["Source-matched threshold"] == dec["CP-singleton (alpha=0.10)"]).mean()), mism=mism,
                aurc=ar, aurc_oracle=ao, rc=rc, err=float(err.mean()))


def run_s3(name):
    ctx = get_ctx(name)
    for pname in CFG.SEL_PIPES:
        if pname not in ctx.pipes: continue
        with REP.stage(f"S3 selective {name}/{pname}"):
            tg = core_targets(ctx, pname)
            for t in range(ctx.ds.N):
                cached("s3", name, t, f"{pname}_sel", lambda t=t: _sel_target(tg[t], CFG.ALPHA))


def load_s3(datasets):
    rows, extra, rcs = [], [], {}; sid = 0
    for name in datasets:
        meta = read_meta(name)
        if meta is None: continue
        for pname in CFG.SEL_PIPES:
            for t in range(meta["N"]):
                path = cpath("s3", name, t, f"{pname}_sel")
                if not os.path.exists(path): continue
                r = _load_pkl(path)
                for k, v in r["methods"].items():
                    rows.append(dict(dataset=name, pipeline=pname, subject=t, sid=sid + t, method=k, **v))
                for rr, v in r["crc"].items():
                    extra.append(dict(dataset=name, pipeline=pname, subject=t, sid=sid + t, kind="crc", r=rr, **v,
                                      fdr=r["methods"][f"CRC r={rr:.2f}"]["fdr"]))
                extra.append(dict(dataset=name, pipeline=pname, subject=t, sid=sid + t, kind="info", empty=r["empty"], full=r["full"], q=r["q"], tau_m=r["tau_m"],
                                  tau_cp=r["tau_cp"], agree=r["agree"], mism=r["mism"], aurc=r["aurc"], aurc_oracle=r["aurc_oracle"], err=r["err"]))
                rcs.setdefault((name, pname), []).append(r["rc"])
        sid += meta["N"]
    return pd.DataFrame(rows), pd.DataFrame(extra), rcs


def report_s3(R, datasets):
    R.h2("۳. Selective classification: baseline منصفانه و CRC (Section 3)")
    dm, ex, rcs = load_s3(datasets)
    if len(dm) == 0:
        R.text("_Section 3 data not found in cache._"); return
    R.text("**Binary-case note.** For two classes the singleton CP rule is *exactly* a threshold on max p̂ (τ_CP = max(q̂, 1−q̂)); the 'source-matched threshold' therefore coincides with CP "
           "(see T3.4). CP's value is the automatic choice of the operating point, not a better ranking (AURC is identical for all rules). The fixed 0.90 rule is a straw man and is kept only as the previous reference. "
           "Empty prediction sets (|C| = 0) are counted as abstentions. CRC controls the *unconditional* false-decisive rate E[1(decisive ∧ error)] on a pooled-source exchangeability assumption; it is NOT a guarantee on P(err | decisive).")
    rows = []
    for pname in CFG.SEL_PIPES:
        for lab, g in groups_of(dm[dm.pipeline == pname], datasets):
            for mname in METHOD_ORDER:
                d = g[g.method == mname]
                if len(d) == 0: continue
                rows.append({"pipeline": pname, "dataset": lab, "method": mname, "N": len(d), "decisive rate (%)": msd(d.dr.values),
                             "false-decisive rate (%) [unconditional]": msd(d.fdr.values),
                             "conditional selective risk (%)": msd(d.cr.values), "N with ≥1 decisive": int(d.cr.notna().sum())})
    R.table(3, "Selective-classification operating points (mean ± SD over target subjects; LOSO, α = 0.10 for CP)", pd.DataFrame(rows))
    inf = ex[ex.kind == "info"]; rows = []
    for pname in CFG.SEL_PIPES:
        for lab, g in groups_of(inf[inf.pipeline == pname], datasets):
            rows.append({"pipeline": pname, "dataset": lab, "N": len(g), "AURC (%) (all rules share the ranking)": msd(g.aurc.values),
                         "AURC oracle (%)": msd(g.aurc_oracle.values), "no-abstention error (%)": msd(g.err.values),
                         "CP empty-set rate |C|=0 (%)": msd(g["empty"].values), "CP full-set rate |C|=2 (%)": msd(g["full"].values)})
    R.table(3, "AURC, empty-set and full-set rates", pd.DataFrame(rows))
    crc = ex[ex.kind == "crc"]; rows = []
    for pname in CFG.SEL_PIPES:
        for lab, g in groups_of(crc[crc.pipeline == pname], datasets):
            for r in CFG.CRC_R:
                d = g[np.isclose(g.r, r)]
                if len(d) == 0: continue
                viol = (d.fdr.values > r + 1e-12)
                fin = d.tau.values[np.isfinite(d.tau.values)]
                rows.append({"pipeline": pname, "dataset": lab, "r (target FDR)": r, "N": len(d), "mean FDR (%)": pc(d.fdr.mean()),
                             "targets with FDR > r (k/N) [CP 95% CI]": rate_ci(viol), "τ̂ mean (finite)": sig3(fin.mean()) if len(fin) else "NA",
                             "τ̂ = ∞ (count)": int((~np.isfinite(d.tau.values)).sum()),
                             "Dcal empirical L at τ̂ (mean, %)": pc(np.nanmean(d.emp.values)) if np.isfinite(d.emp.values).any() else "NA"})
    R.table(3, "CRC: share of held-out subjects whose false-decisive rate exceeds r", pd.DataFrame(rows),
            "The CRC guarantee is for pooled-source exchangeability; under per-subject shift it need not hold for an individual subject. This table reports that empirical violation share (a finding, not a failure of the script).")
    rows = []
    for pname in CFG.SEL_PIPES:
        for lab, g in groups_of(inf[inf.pipeline == pname], datasets):
            fin = g[np.isfinite(g.tau_cp)]
            rows.append({"pipeline": pname, "dataset": lab, "N": len(g), "mean decision agreement matched vs CP on target (%)": pc(g.agree.mean()),
                         "max |τ_matched − τ_CP| (finite)": sig3(np.abs(fin.tau_m - fin.tau_cp).max()) if len(fin) else "NA",
                         "singleton ≠ threshold-rule mismatches (total count)": int(g.mism.sum())})
    R.table(3, "Binary equivalence: source-matched threshold vs CP-singleton, and singleton ≡ threshold on max p̂", pd.DataFrame(rows))
    T = Tests()
    for lab, g in groups_of(dm[dm.pipeline == "CSP"], datasets):
        def v(m, c): return g[g.method == m].set_index("sid")[c]
        T.add(f"F3a {lab}", lab, "CP-singleton − Fixed 0.90", "decisive rate", v(METHOD_ORDER[3], "dr"), v(METHOD_ORDER[1], "dr"))
        T.add(f"F3a {lab}", lab, "CP-singleton − Fixed 0.90", "false-decisive rate", v(METHOD_ORDER[3], "fdr"), v(METHOD_ORDER[1], "fdr"))
        T.add(f"F3a {lab}", lab, "CP-singleton − Fixed 0.90", "conditional risk", v(METHOD_ORDER[3], "cr"), v(METHOD_ORDER[1], "cr"))
        T.add(f"F3b {lab}", lab, "Source-matched − CP-singleton", "decisive rate", v(METHOD_ORDER[2], "dr"), v(METHOD_ORDER[3], "dr"))
        T.add(f"F3b {lab}", lab, "Source-matched − CP-singleton", "false-decisive rate", v(METHOD_ORDER[2], "fdr"), v(METHOD_ORDER[3], "fdr"))
        T.add(f"F3c {lab}", lab, "CRC r=0.10 − CP-singleton", "decisive rate", v("CRC r=0.10", "dr"), v(METHOD_ORDER[3], "dr"))
        T.add(f"F3c {lab}", lab, "CRC r=0.10 − CP-singleton", "false-decisive rate", v("CRC r=0.10", "fdr"), v(METHOD_ORDER[3], "fdr"))
        T.add(f"F3d {lab}", lab, "CP-singleton − No abstention", "conditional risk", v(METHOD_ORDER[3], "cr"), v(METHOD_ORDER[0], "cr"))
    R.table(3, "Paired Wilcoxon contrasts (CSP pipeline; subject = unit; identical Wilcoxon p for ties/zero differences is NA)", Tests.render(T.frame()),
            "Holm families: F3a = 3 metrics (CP vs fixed 0.90); F3b = 2 metrics (matched vs CP); F3c = 2 metrics (CRC 0.10 vs CP); F3d = 1 metric. Within each dataset (+ pooled).")
    try:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        ds_present = [d for d in datasets if (d, "CSP") in rcs]
        fig, axs = plt.subplots(1, len(ds_present), figsize=(3.7 * len(ds_present), 3.4), squeeze=False, sharey=True)
        grid = np.linspace(0.05, 1.0, CFG.RC_GRID_PTS)
        for ax, d in zip(axs[0], ds_present):
            ax.plot(grid, 100 * np.mean(rcs[(d, "CSP")], 0), "k-", lw=1.2, label="risk–coverage curve (all rules)")
            g = dm[(dm.dataset == d) & (dm.pipeline == "CSP")]
            for mname, mk in zip(METHOD_ORDER[:6], ["s", "x", "o", "^", "v", "D"]):
                x = g[g.method == mname]
                if len(x): ax.scatter(x.dr.mean(), 100 * np.nanmean(x.cr), marker=mk, s=40, label=mname if d == ds_present[0] else None)
            ax.set_title(DISP[d], fontsize=9); ax.set_xlabel("decisive rate (coverage)")
        axs[0][0].set_ylabel("selective risk (%)"); axs[0][0].legend(fontsize=6)
        savefig(fig, "fig_s3_risk_coverage")
    except Exception as e:
        REP.error("fig S3", e)


# =====================================================================================
# NEW CODE 6: SECTION 4 - density-ratio weighted CP (Tibshirani), ESS, unlabeled prediction of high-risk subjects
# =====================================================================================
def weighted_sets(p_te, s_cal, w_cal, w_te, alpha):
    """Per-test-trial weighted split CP (binary).  p_i = w_i / (sum_j w_j + w_test); q = (1-alpha)-quantile of
       sum_i p_i delta_{s_i} + p_test delta_{+inf}.  Vectorised: calibration scores sorted once, only w_test differs per trial."""
    s_cal = np.asarray(s_cal, float); w_cal = np.asarray(w_cal, float); w_te = np.asarray(w_te, float)
    o = np.argsort(s_cal, kind="stable"); ss = s_cal[o]; C = np.cumsum(w_cal[o]); W = C[-1]; n = len(ss)
    target = (1 - alpha) * (W + w_te) - 1e-9
    idx = np.searchsorted(C, target, side="left")
    q = np.where(idx < n, ss[np.minimum(idx, n - 1)], np.inf)
    return np.stack([p_te <= q, (1.0 - p_te) <= q], axis=1)


def space_info(ctx):
    if ctx.space_cache is not None:
        return ctx.space_cache
    ds, pipes = ctx.ds, ctx.pipes; sp = {}
    sp["csp_raw"] = dict(kind="csp", pipe=pipes["CSP"]); sp["csp_ea"] = dict(kind="csp", pipe=pipes["EA-CSP"])
    if "TS" in pipes:
        sp["ts_raw"] = dict(kind="ts", covs=pipes["TS"].covs, protos=pipes["TS"].protos)
        idx = pipes["TS"].ch_idx; ea = pipes["EA-CSP"].covs
        sub_ = trace_normalize(ea[:, idx[:, None], idx[None, :]], CFG.COV_RIDGE) if len(idx) < ds.C else ea
        sp["ts_ea"] = dict(kind="ts", covs=sub_, protos=subject_prototypes(sub_, ds.slices, CFG.PROTO_MAX_TRIALS, CFG.SEED + 7))
    ctx.space_cache = sp
    return sp


def domain_features(ctx, space, src):
    """Feature matrix of ALL trials in `space`; every fitted element (CSP filters, tangent reference, PCA, scaler) uses SOURCE subjects only."""
    info = space_info(ctx)[space]; ds = ctx.ds
    src_rows = np.concatenate([np.arange(*ds.slices[s]) for s in src])
    if info["kind"] == "csp":
        pipe = info["pipe"]; S = pipe.class_sum[src].sum(0); n = pipe.class_n[src].sum(0)
        W = csp_filters(S[0] / n[0], S[1] / n[1], CFG.N_CSP_PAIRS); F = csp_features(pipe.flat, W)
    else:
        from sklearn.decomposition import PCA
        ref = riemann_mean(np.stack([info["protos"][s] for s in src])); Ris = powm_spd(ref, -0.5)
        T = tangent_features(info["covs"], Ris)
        dim = int(min(CFG.TS_PCA_DIM, T.shape[1], len(src_rows) - 1))
        F = PCA(n_components=dim, random_state=0).fit(T[src_rows]).transform(T)
    mu, sd = F[src_rows].mean(0), F[src_rows].std(0) + 1e-8
    return (F - mu) / sd, src_rows


def crossfit_domain(Xs, Xt, g_src, f_tgt, M, seed):
    from sklearn.linear_model import LogisticRegressionCV
    from sklearn.model_selection import StratifiedKFold
    ps = np.full(len(Xs), np.nan); pt = np.full(len(Xt), np.nan); checks = viol = 0
    for m in range(M):
        tr_s, tr_t = g_src != m, f_tgt != m; te_s, te_t = g_src == m, f_tgt == m
        X = np.vstack([Xs[tr_s], Xt[tr_t]]); yd = np.r_[np.zeros(tr_s.sum()), np.ones(tr_t.sum())]
        clf = LogisticRegressionCV(Cs=list(CFG.DR_C_GRID), cv=StratifiedKFold(3, shuffle=True, random_state=seed + m), scoring="neg_log_loss",
                                   class_weight="balanced", max_iter=500).fit(X, yd)
        if te_s.any(): ps[te_s] = clf.predict_proba(Xs[te_s])[:, 1]
        if te_t.any(): pt[te_t] = clf.predict_proba(Xt[te_t])[:, 1]
        checks += int(te_s.sum() + te_t.sum()); viol += int((tr_s & te_s).sum() + (tr_t & te_t).sum())   # a point never scored by a model trained on it
    return ps, pt, checks, viol


def _dr_target(ctx, t):
    ds = ctx.ds; N = ds.N; src = [s for s in range(N) if s != t]; a, b = ds.slices[t]; n_t = b - a
    M = int(min(CFG.DR_FOLDS, len(src)))
    rng = np.random.default_rng([CFG.SEED, 404, t])
    perm = rng.permutation(src); grp = {int(s): i % M for i, s in enumerate(perm)}                     # subject-level source groups
    g_src = np.concatenate([np.full(ds.n_of(s), grp[s]) for s in src])
    f_tgt = rng.permutation(np.arange(n_t) % M)                                                          # random target folds
    spaces, W = {}, {}
    for sp in [s for s in CFG.DR_SPACES if s in space_info(ctx)]:
        F, src_rows = domain_features(ctx, sp, src)
        Xs, Xt = F[src_rows], F[a:b]
        ps, pt, checks, viol = crossfit_domain(Xs, Xt, g_src, f_tgt, M, CFG.SEED + 31 * t)
        nan_n = int(np.isnan(ps).sum() + np.isnan(pt).sum())
        ps = np.clip(ps, CFG.DR_PROB_EPS, 1 - CFG.DR_PROB_EPS); pt = np.clip(pt, CFG.DR_PROB_EPS, 1 - CFG.DR_PROB_EPS)
        ws, wt = ps / (1 - ps), pt / (1 - pt)                                   # class_weight='balanced' -> no n_src/n_tgt factor
        cap = float(np.percentile(ws, CFG.DR_CLIP_PCT)); clipped = float((ws > cap).mean())
        ws, wt = np.minimum(ws, cap), np.minimum(wt, cap)                       # same cap for source weights and w(x_test)
        auc = auc_score(np.r_[np.zeros(len(ps)), np.ones(len(pt))], np.r_[ps, pt])
        ess = float(ws.sum() ** 2 / np.sum(ws ** 2))
        W[sp] = (ws, wt)
        spaces[sp] = dict(auc=auc, ess=ess, ess_frac=ess / len(ws), logw_tgt=float(np.mean(np.log(wt))), cap=cap, clipped=clipped,
                          wmin=float(min(ws.min(), wt.min())), n_src=len(ws), checks=checks, viol=viol, nan=nan_n)
    wcp = {}; alpha = CFG.ALPHA
    for pname in PIPES:
        sp = CFG.DR_PIPE_SPACE.get(pname)
        if pname not in ctx.pipes or sp not in W: continue
        tg = core_targets(ctx, pname)[t]; p, y = tg.p_test, tg.y_test
        s_cal = np.where(tg.cal_y == 1, 1 - tg.cal_p, tg.cal_p); ws, wt = W[sp]
        assert len(ws) == len(tg.cal_p), "source weights must align with the calibration set"
        mw = set_metrics(y, weighted_sets(p, s_cal, ws, wt, alpha), alpha)
        Su = weighted_sets(p, s_cal, np.ones(len(s_cal)), np.ones(len(p)), alpha)
        q = conformal_q(s_cal, alpha); Ss = make_sets(p, q, q); sm = set_metrics(y, Ss, alpha)
        wcp[pname] = dict(w_cov=mw["cov"], w_size=mw["size"], w_gap=mw["gap"], s_cov=sm["cov"], s_size=sm["size"], s_gap=sm["gap"],
                          mism_uniform=int((Su != Ss).sum()), n_test=len(y))
    ref = riemann_mean(np.stack([ctx.protos0[s] for s in src]))
    return dict(spaces=spaces, wcp=wcp, dist=riemann_dist(ctx.protos0[t], ref))


def run_s4(name):
    ctx = get_ctx(name)
    with REP.stage(f"S4 density-ratio weighting {name}"):
        prog = Progress(ctx.ds.N, f"S4 {name}", 0.2)
        for t in range(ctx.ds.N):
            cached("s4", name, t, "dr", lambda t=t: _dr_target(ctx, t)); prog.step()


def load_s4(datasets):
    """per-subject DataFrame: predictors, ESS/AUC per space, weighted-CP metrics per pipeline."""
    rows = []; sid = 0
    for name in datasets:
        meta = read_meta(name)
        if meta is None: continue
        for t in range(meta["N"]):
            path = cpath("s4", name, t, "dr")
            if not os.path.exists(path): continue
            r = _load_pkl(path); row = dict(dataset=name, subject=t, sid=sid + t, dist=r["dist"])
            for sp, v in r["spaces"].items():
                for k in ("auc", "ess", "ess_frac", "logw_tgt", "clipped", "wmin", "cap", "checks", "viol", "nan", "n_src"):
                    row[f"{k}__{sp}"] = v[k]
            for pn, v in r["wcp"].items():
                for k, val in v.items(): row[f"{k}__{pn}"] = val
            rows.append(row)
        sid += meta["N"]
    return pd.DataFrame(rows)


def boot_spearman(x, y, seed=3):
    from scipy.stats import rankdata
    x = np.asarray(x, float); y = np.asarray(y, float); ok = np.isfinite(x) & np.isfinite(y); x, y = x[ok], y[ok]; n = len(x)
    rho = spearman_rho(x, y)
    if n < 4 or not np.isfinite(rho): return rho, np.nan, np.nan, n
    idx = np.random.default_rng(seed).integers(0, n, (CFG.N_BOOT, n))
    rx, ry = rankdata(x[idx], axis=1), rankdata(y[idx], axis=1)
    rx = rx - rx.mean(1, keepdims=True); ry = ry - ry.mean(1, keepdims=True)
    den = np.sqrt((rx ** 2).sum(1) * (ry ** 2).sum(1)); good = den > 0
    r = (rx * ry).sum(1)[good] / den[good]
    lo, hi = np.percentile(r, [2.5, 97.5]) if len(r) > 10 else (np.nan, np.nan)
    return rho, float(lo), float(hi), n


def loso_auc(x, y, seed=4, B=None):
    """Leave-one-subject-out logistic regression on ONE predictor -> held-out score -> AUC; bootstrap CI over subjects."""
    from sklearn.linear_model import LogisticRegression
    x = np.asarray(x, float); y = np.asarray(y).astype(int); n = len(x)
    if y.sum() < 2 or (1 - y).sum() < 2: return np.nan, np.nan, np.nan
    sc = np.full(n, np.nan)
    for i in range(n):
        tr = np.arange(n) != i
        if y[tr].sum() == 0 or y[tr].sum() == tr.sum(): continue
        mu, sd = x[tr].mean(), x[tr].std() + 1e-12
        lr = LogisticRegression(C=1.0).fit(((x[tr] - mu) / sd)[:, None], y[tr]); sc[i] = lr.decision_function([[(x[i] - mu) / sd]])[0]
    ok = np.isfinite(sc); a = auc_score(y[ok], sc[ok])
    rng = np.random.default_rng(seed); vals = []
    for _ in range(B or min(CFG.N_BOOT, 2000)):
        k = rng.integers(0, ok.sum(), ok.sum()); v = auc_score(y[ok][k], sc[ok][k])
        if np.isfinite(v): vals.append(v)
    lo, hi = np.percentile(vals, [2.5, 97.5]) if len(vals) > 10 else (np.nan, np.nan)
    return a, float(lo), float(hi)


def report_s4(R, main, datasets):
    from scipy.stats import rankdata
    R.h2("۴. نسبت چگالی و ESS (Section 4)")
    s4 = load_s4(datasets)
    if len(s4) == 0:
        R.text("_Section 4 data not found in cache._"); return
    R.text("**Reading guide.** Importance weighting corrects covariate shift only; if P(Y|X) also changes it cannot help. ESS and domain-AUC are *diagnostic evidence*, not a proof of why weighting fails. "
           "The domain classifier is cross-fitted (5 folds; source folds by subject, target folds random); weights are w = p/(1−p) with class_weight='balanced', clipped at the source 99th percentile (same cap for w(x_test)). "
           "The weighting is transductive: it uses the *unlabeled* target trials (stated in the paper).")
    a0 = CFG.ALPHA
    T = Tests(); rows = []
    for lab, g in groups_of(s4, datasets):
        for pname in PIPES:
            if f"w_cov__{pname}" not in g: continue
            d = g.dropna(subset=[f"w_cov__{pname}"])
            if len(d) == 0: continue
            sc, wc = d[f"s_cov__{pname}"].values, d[f"w_cov__{pname}"].values
            sdev, wdev = np.abs(sc - (1 - a0)), np.abs(wc - (1 - a0))
            rows.append({"dataset": lab, "pipeline": pname, "N": len(d), "weights from": CFG.DR_PIPE_SPACE[pname],
                         "Standard Cov (%)": msd(sc), "DR-weighted Cov (%)": msd(wc),
                         "Standard |Cov−0.90| (pp)": msd(sdev), "DR-weighted |Cov−0.90| (pp)": msd(wdev),
                         "Standard size": msd(d[f"s_size__{pname}"].values, "num", 3), "DR-weighted size": msd(d[f"w_size__{pname}"].values, "num", 3),
                         "Standard under-cov (k/N)": rate_ci(is_under(sc, uc_thr(a0)), ci=False), "DR-weighted under-cov (k/N)": rate_ci(is_under(wc, uc_thr(a0)), ci=False)})
            T.add(f"F4a {lab} |dev|", lab, f"DR-weighted vs Standard [{pname}]", "|Cov−0.90|", wdev, sdev)
            T.add(f"F4b {lab} size", lab, f"DR-weighted vs Standard [{pname}]", "set size", d[f"w_size__{pname}"].values, d[f"s_size__{pname}"].values, "num")
    R.table(4, "Density-ratio weighted CP vs Standard CP (LOSO, α = 0.10)", pd.DataFrame(rows))
    hv = main[(main.pipeline == "CSP") & (main.protocol == "LOSO-full") & np.isclose(main.alpha, a0)] if len(main) else pd.DataFrame()
    if len(hv):
        hvi = hv.set_index("sid")
        for lab, g in groups_of(s4, datasets):
            d = g.dropna(subset=["w_cov__CSP"]) if "w_cov__CSP" in g else pd.DataFrame()
            if len(d) == 0: continue
            T.add(f"F4h {lab}", lab, "DR-weighted − heuristic Cov-weighted [CSP]", "|Cov−0.90|",
                  np.abs(d["w_cov__CSP"].values - (1 - a0)), hvi.loc[d.sid.values, "w_dev"].values)
    R.table(4, "Paired tests for T4.1 (+ comparison with the earlier heuristic covariance weighting)", Tests.render(T.frame()),
            "Holm families: F4a = 3 pipelines (|dev|), F4b = 3 pipelines (set size), F4h = single contrast; within each dataset (+ pooled).")
    rows = []
    for lab, g in groups_of(s4, datasets):
        for sp in CFG.DR_SPACES:
            if f"ess_frac__{sp}" not in g: continue
            e, a, ess = g[f"ess_frac__{sp}"].values, g[f"auc__{sp}"].values, g[f"ess__{sp}"].values
            rows.append({"dataset": lab, "space": sp, "N": len(g), "ESS/n_src mean ± SD": msd(e, "num", 3), "ESS/n_src min": sig3(np.nanmin(e)),
                         "ESS (absolute) mean": sig3(np.nanmean(ess)), "domain AUC (OOF) mean ± SD": msd(a, "num", 3),
                         "AUC min / max": f"{sig3(np.nanmin(a))} / {sig3(np.nanmax(a))}", "source trials clipped at p99 (%)": pc(g[f"clipped__{sp}"].mean())})
    R.table(4, "Effective sample size and domain-classifier AUC (cross-fitted)", pd.DataFrame(rows),
            "ESS = (Σw)²/Σw² over the (clipped) source weights; AUC computed on the out-of-fold domain probabilities (source = 0, target = 1).")
    out = main[(main.protocol == "LOSO-full") & np.isclose(main.alpha, a0)] if len(main) else pd.DataFrame()
    rows_s, rows_a, appendix = [], [], None
    for pname in PIPES:
        sp = CFG.DR_PIPE_SPACE.get(pname)
        if len(out) == 0 or sp is None or f"auc__{sp}" not in s4: continue
        o = out[out.pipeline == pname].set_index("sid")
        d = s4[s4.sid.isin(o.index)].copy()
        d["dev"] = o.loc[d.sid.values, "std_dev"].values; d["uc"] = is_under(o.loc[d.sid.values, "std_cov"].values, uc_thr(a0)).astype(int)
        preds = [(f"ESS/n_src [{sp}]", f"ess_frac__{sp}"), (f"domain AUC [{sp}]", f"auc__{sp}"), (f"mean log w(x_test) [{sp}]", f"logw_tgt__{sp}"),
                 ("Riemannian distance to source mean", "dist")]
        pooled = d.copy()
        for col in [c for _, c in preds] + ["dev"]:
            pooled[col + "__r"] = pooled.groupby("dataset")[col].transform(lambda v: rankdata(v) / (len(v) + 1))
        for lab, g in groups_of(d, datasets):
            for pl, col in preds:
                rho, lo, hi, n = boot_spearman(g[col].values, g["dev"].values)
                rows_s.append({"outcome pipeline": pname, "dataset": lab, "predictor": pl, "N": n, "Spearman ρ with |Cov−0.90|": sig3(rho), "95% bootstrap CI": f"[{sig3(lo)}, {sig3(hi)}]"})
                xs = pooled.loc[g.index, col + "__r"].values if lab == DISP["ALL"] else g[col].values      # pooled: within-dataset ranks
                a_, alo, ahi = loso_auc(xs, g.uc.values)
                rows_a.append({"outcome pipeline": pname, "dataset": lab, "predictor": pl, "N": len(g), "under-cov events (<85%)": f"{int(g.uc.sum())}/{len(g)}",
                               "LOSO AUC [95% bootstrap CI]": "NA (events or non-events < 2)" if not np.isfinite(a_) else f"{sig3(a_)} [{sig3(alo)}, {sig3(ahi)}]"})
        if pname == "CSP": appendix = d
        for pl, col in preds:
            rho, lo, hi, n = boot_spearman(pooled[col + "__r"].values, pooled["dev__r"].values)
            rows_s.append({"outcome pipeline": pname, "dataset": "ALL (pooled, within-dataset ranks)", "predictor": pl, "N": n,
                           "Spearman ρ with |Cov−0.90|": sig3(rho), "95% bootstrap CI": f"[{sig3(lo)}, {sig3(hi)}]"})
    R.table(4, "Unlabeled predictors of coverage deviation: Spearman ρ (subject = unit, bootstrap CI over subjects)", pd.DataFrame(rows_s),
            "Predictors use only unlabeled target information. Outcome |Cov−0.90| = Standard-CP coverage deviation of the stated pipeline (LOSO-full). "
            "The pooled row ranks predictor and outcome within each dataset before pooling. Few subjects/events: exploratory.")
    R.table(4, "Predicting the under-coverage indicator (Cov < 85%) from ONE unlabeled predictor: LOSO AUC", pd.DataFrame(rows_a),
            "Leave-one-subject-out logistic regression on a single standardised predictor, AUC on the held-out scores. Events are rare (e.g., 4/14, 1/9, 10/49 for CSP): exploratory; AUC < 0.5 = learned direction did not generalise.")
    if appendix is not None:
        d = appendix
        ap = pd.DataFrame({"dataset": [DISP[x] for x in d.dataset], "subject (index)": d.subject, "|Cov−0.90| Standard CSP (pp)": [pc(v) for v in d.dev],
                           "under-cov (<85%)": d.uc, "ESS/n_src [csp_raw]": [sig3(v) for v in d["ess_frac__csp_raw"]],
                           "AUC [csp_raw]": [sig3(v) for v in d["auc__csp_raw"]], "mean log w [csp_raw]": [sig3(v) for v in d["logw_tgt__csp_raw"]],
                           "Riemannian dist": [sig3(v) for v in d.dist]})
        R.table(4, "Per-subject appendix (CSP pipeline, raw CSP feature space)", ap)
    try:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        dsp = [x for x in datasets if (s4.dataset == x).any()]
        fig, axs = plt.subplots(2, len(dsp), figsize=(3.4 * len(dsp), 5.4), squeeze=False)
        o = out[out.pipeline == "CSP"].set_index("sid") if len(out) else None
        for j, x in enumerate(dsp):
            g = s4[s4.dataset == x]
            if o is None or "ess_frac__csp_raw" not in g: continue
            dv = o.loc[g.sid.values, "std_dev"].values
            axs[0][j].scatter(g["ess_frac__csp_raw"], 100 * dv, s=14); axs[0][j].set_xlabel("ESS / n_src"); axs[0][j].set_title(DISP[x], fontsize=9)
            axs[1][j].scatter(g["auc__csp_raw"], 100 * dv, s=14); axs[1][j].set_xlabel("domain AUC")
        axs[0][0].set_ylabel("|Cov−0.90| (pp)"); axs[1][0].set_ylabel("|Cov−0.90| (pp)")
        savefig(fig, "fig_s4_ess_auc_vs_deviation")
    except Exception as e:
        REP.error("fig S4", e)


# =====================================================================================
# NEW CODE 7: SECTION 5 - EEGNet / EA-EEGNet + temperature scaling (BNCI only, GPU; run LAST)
#   Single-logit EEGNet-8,2 + BCE, EA on raw trials (with ridge), KFold(random_state = seed + subject) source cross-fitting,
#   per-seed cache  sec5/<ds>_<subj>_<Model>_seed<sd>.pkl.
# =====================================================================================
def make_paradigm(name):
    from moabb import datasets as mds
    from moabb.paradigms import LeftRightImagery, MotorImagery
    spec = MOABB_SPECS[name]
    cls = next((getattr(mds, n) for n in spec["names"] if hasattr(mds, n)), None)
    dset = cls()
    kw = dict(fmin=CFG.FMIN, fmax=CFG.FMAX, resample=CFG.RESAMPLE)
    if CFG.TMIN is not None: kw["tmin"] = CFG.TMIN
    if CFG.TMAX is not None: kw["tmax"] = CFG.TMAX
    paradigm = LeftRightImagery(**kw) if spec["paradigm"] == "lr" else MotorImagery(events=spec["events"], n_classes=len(spec["events"]), **kw)
    return dset, paradigm


def load_raw_epochs_cached(ctx):
    """Preprocessed raw EEG epochs (same filter / window / resampling as the CSP pipeline; per-trial time-mean removal;
       per-subject global RMS scaling). Cached in cache/sec5/raw_epochs_<name>_<signature>.npz. Labels are asserted to equal the covariance dataset."""
    ds = ctx.ds; name = ds.name
    path = os.path.join(STATE.cache, "sec5", f"raw_epochs_{name}_{cfg_signature(name)}.npz"); os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path) and not STATE.force:
        REP.log(f"Section 5: loading cached raw epochs {path}")
        z = np.load(path, allow_pickle=False)
        return dict(X=z["X"].astype(np.float32), y=z["y"].astype(int), subj=z["subj"].astype(int), subjects=[int(s) for s in z["subjects"]])
    dset, paradigm = make_paradigm(name); classes = [str(c) for c in ds.classes]
    Xs, ys, subjs, used = [], [], [], []
    REP.log(f"Section 5: downloading/extracting raw epochs for {name} ({len(ds.subjects)} subjects)...")
    for k, s in enumerate(ds.subjects):
        X, labels, _ = paradigm.get_data(dataset=dset, subjects=[s])
        X = np.asarray(X, dtype=np.float64); labels = np.asarray(labels).astype(str)
        ok = np.isfinite(X).all(axis=(1, 2)); X, labels = X[ok], labels[ok]
        y = np.array([classes.index(l) for l in labels], dtype=int)
        a, b = ds.slices[k]
        assert len(y) == b - a and np.all(y == ds.y[a:b]), f"{name} subject {s}: raw-epoch labels do not match the covariance dataset"
        X = X - X.mean(-1, keepdims=True); X /= np.sqrt(np.mean(X ** 2))
        Xs.append(X.astype(np.float32)); ys.append(y); subjs.append(np.full(len(y), k, dtype=int)); used.append(int(s))
    min_T = min(x.shape[2] for x in Xs)                      # align time length if a 1-sample difference exists
    Xs = [x[:, :, :min_T] for x in Xs]
    data = dict(X=np.concatenate(Xs, axis=0), y=np.concatenate(ys, axis=0), subj=np.concatenate(subjs, axis=0), subjects=used)
    np.savez_compressed(path, X=data["X"], y=data["y"], subj=data["subj"], subjects=np.array(used))
    REP.log(f"Section 5: cached raw epochs {path} (shape={data['X'].shape})")
    return data


def apply_ea_raw_epochs(X, subj):
    """Euclidean Alignment directly on raw EEG trials per subject (unlabeled, transductive)."""
    X_ea = np.empty_like(X, dtype=np.float32)
    for s in np.unique(subj):
        m = subj == s
        Xs = X[m].astype(np.float64)
        covs = Xs @ np.swapaxes(Xs, -1, -2) / Xs.shape[-1]
        R = covs.mean(0); C = R.shape[0]
        R = (1.0 - CFG.COV_RIDGE) * R + CFG.COV_RIDGE * (np.trace(R) / C) * np.eye(C)
        X_ea[m] = np.einsum("ij,njt->nit", powm_spd(R, -0.5), Xs).astype(np.float32)
    return X_ea


def _train_eegnet_binary(X_tr, y_tr, X_ev, seed, device):
    """Exact EEGNet-8,2 (Lawhern et al. 2018), single-logit head + BCE, fixed epochs; returns logits of X_ev."""
    import torch
    import torch.nn as nn
    torch.manual_seed(seed); np.random.seed(seed)
    if torch.cuda.is_available(): torch.cuda.manual_seed_all(seed)
    C, T = X_tr.shape[1], X_tr.shape[2]
    F1, D, F2, kern_len = CFG.EEG_F1, CFG.EEG_D, CFG.EEG_F2, CFG.EEG_KERN

    class EEGNet82(nn.Module):
        def __init__(self):
            super().__init__()
            self.block1 = nn.Sequential(
                nn.Conv2d(1, F1, (1, kern_len), padding=(0, kern_len // 2), bias=False), nn.BatchNorm2d(F1),
                nn.Conv2d(F1, F1 * D, (C, 1), groups=F1, bias=False), nn.BatchNorm2d(F1 * D), nn.ELU(),
                nn.AvgPool2d((1, 4)), nn.Dropout(CFG.EEG_DROPOUT))
            self.block2 = nn.Sequential(
                nn.Conv2d(F1 * D, F1 * D, (1, 16), padding=(0, 8), groups=F1 * D, bias=False),
                nn.Conv2d(F1 * D, F2, (1, 1), bias=False), nn.BatchNorm2d(F2), nn.ELU(),
                nn.AvgPool2d((1, 8)), nn.Dropout(CFG.EEG_DROPOUT))
            with torch.no_grad():
                dummy = torch.zeros(1, 1, C, T)
                feat_dim = self.block2(self.block1(dummy)).flatten(1).shape[1]
            self.head = nn.Linear(feat_dim, 1)

        def forward(self, x):
            return self.head(self.block2(self.block1(x)).flatten(1)).squeeze(-1)

    model = EEGNet82().to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=CFG.EEG_LR, weight_decay=CFG.EEG_WD)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=CFG.EEG_EPOCHS)
    crit = nn.BCEWithLogitsLoss()
    x_tr_t = torch.from_numpy(X_tr[:, None, :, :]).float().to(device)
    y_tr_t = torch.from_numpy(y_tr).float().to(device)
    n_tr = x_tr_t.shape[0]; bs = CFG.EEG_BATCH
    model.train()
    for _ in range(CFG.EEG_EPOCHS):
        perm = torch.randperm(n_tr, device=device)
        for i in range(0, n_tr, bs):
            idx = perm[i: i + bs]
            opt.zero_grad(set_to_none=True)
            loss = crit(model(x_tr_t[idx]), y_tr_t[idx]); loss.backward(); opt.step()
        sched.step()
    model.eval(); logits_list = []
    with torch.no_grad():
        for i in range(0, len(X_ev), 256):
            bx = torch.from_numpy(X_ev[i: i + 256, None, :, :]).float().to(device)
            logits_list.append(model(bx).cpu().numpy())
    del model, x_tr_t, y_tr_t
    if torch.cuda.is_available(): torch.cuda.empty_cache()
    return np.concatenate(logits_list, axis=0).astype(np.float64)


def _eeg_target(X_use, y_all, subj_all, N, s, sd, device):
    """K-fold subject-level cross-fitting on the N-1 source subjects (OOF logits -> Dcal) + deployed model on ALL N-1 sources."""
    from sklearn.model_selection import KFold
    src_subj = np.array([u for u in range(N) if u != s])
    K = int(min(CFG.EEG_K, len(src_subj)))
    kf = KFold(n_splits=K, shuffle=True, random_state=sd + s)
    cal_logits_list, cal_y_list = [], []; checks = viol = 0
    for fold_i, (tr_i, va_i) in enumerate(kf.split(src_subj)):
        tr_s, va_s = src_subj[tr_i], src_subj[va_i]
        checks += 1; viol += int(s in tr_s or s in va_s or len(set(tr_s.tolist()) & set(va_s.tolist())) > 0)
        tr_m = np.isin(subj_all, tr_s); va_m = np.isin(subj_all, va_s)
        z_va = _train_eegnet_binary(X_use[tr_m], y_all[tr_m], X_use[va_m], seed=sd * 100 + s * 10 + fold_i, device=device)
        cal_logits_list.append(z_va); cal_y_list.append(y_all[va_m])
    all_src_m = np.isin(subj_all, src_subj); tgt_m = subj_all == s
    checks += 1; viol += int(s in src_subj)
    z_te = _train_eegnet_binary(X_use[all_src_m], y_all[all_src_m], X_use[tgt_m], seed=sd * 100 + s * 10 + 99, device=device)
    return dict(cal_z=np.concatenate(cal_logits_list), cal_y=np.concatenate(cal_y_list), z_test=z_te, y_test=y_all[tgt_m],
                checks=checks, viol=viol)


def _s5_get(r):
    """accept both key spellings of the stored logits (cal_z/z_test and z_cal/z_te)."""
    return (r["cal_z"] if "cal_z" in r else r["z_cal"], r["cal_y"] if "cal_y" in r else r["y_cal"],
            r["z_test"] if "z_test" in r else r["z_te"], r["y_test"] if "y_test" in r else r["y_te"])


def s5_tag(model_name, seed):
    return f"{model_name}_seed{seed}"


def run_s5(name, seeds=None):
    import torch
    ctx = get_ctx(name); N = ctx.ds.N
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    with REP.stage(f"S5 EEGNet {name}"):
        REP.log(f"Section 5 device: {device}" + (f" ({torch.cuda.get_device_name(0)})" if device.type == "cuda" else " (CPU fallback)"))
        data = {}
        for seed in (seeds or CFG.EEG_SEEDS):
            for model_name in ("EEGNet", "EA-EEGNet"):
                tag = s5_tag(model_name, seed)
                for t in range(N):
                    if cache_exists("sec5", name, t, tag) and not STATE.force: continue
                    if "raw" not in data:
                        rd = load_raw_epochs_cached(ctx); data.update(raw=rd["X"], y=rd["y"], subj=rd["subj"])
                        assert len(rd["subjects"]) == N, f"{name}: raw-epoch subject count != covariance dataset"
                    if model_name == "EA-EEGNet" and "ea" not in data:
                        data["ea"] = apply_ea_raw_epochs(data["raw"], data["subj"])
                    X_use = data["ea"] if model_name == "EA-EEGNet" else data["raw"]
                    t0 = time.time()
                    cached("sec5", name, t, tag, lambda t=t: _eeg_target(X_use, data["y"], data["subj"], N, t, seed, device))
                    REP.log(f"   S5 {name} {tag} target {t + 1}/{N} done ({time.time() - t0:.0f}s)")


# ----------------------------------------------------------------------- temperature scaling and model metrics
def fit_temperature(z, y):
    from scipy.optimize import minimize_scalar
    z = np.asarray(z, float); y = np.asarray(y, float)
    def nll(logT):
        zz = z / np.exp(logT)
        return float(np.mean(np.logaddexp(0, zz) - y * zz))
    r = minimize_scalar(nll, bounds=(-3, 3), method="bounded")
    return float(np.exp(r.x))


def expit(z):
    return 0.5 * (1 + np.tanh(0.5 * np.asarray(z, float)))


def model_metrics(z_cal, y_cal, z_te, y_te, alpha):
    """raw and temperature-scaled probabilities; CP computed on both (should be identical for a monotone map)."""
    T = fit_temperature(z_cal, y_cal)
    out = {"T": T}
    sets = {}
    for lab, (zc, zt) in {"raw": (z_cal, z_te), "temp": (z_cal / T, z_te / T)}.items():
        pc_, pt_ = expit(zc), expit(zt)
        s_cal = np.where(y_cal == 1, 1 - pc_, pc_); q = conformal_q(s_cal, alpha); S = make_sets(pt_, q, q); sets[lab] = S
        sm = set_metrics(y_te, S, alpha)
        pe = np.clip(pt_, P_EPS, 1 - P_EPS)
        out.update({f"{lab}_ece": ece_score(y_te, pt_), f"{lab}_brier": brier_score(y_te, pt_), f"{lab}_ll": log_loss_score(y_te, pe)})
        if lab == "raw":
            out.update(acc=float(((pt_ >= 0.5).astype(int) == y_te).mean()), cov=sm["cov"], size=sm["size"], gap=sm["gap"], dev=abs(sm["cov"] - (1 - alpha)))
        else:
            out.update(cov_T=sm["cov"], size_T=sm["size"])
    out["set_mismatch"] = int((sets["raw"] != sets["temp"]).sum())
    return out


def load_s5(datasets):
    """per-subject DataFrame for the four models; EEGNet metrics averaged over seeds per subject."""
    rows = []; sid = 0
    for name in datasets:
        meta = read_meta(name)
        if meta is None: continue
        # seeds that are complete for ALL subjects and both networks (a partially finished seed is ignored)
        seeds_ok = [sd for sd in CFG.EEG_SEEDS if all(cache_exists("sec5", name, t, s5_tag(mn, sd)) for t in range(meta["N"]) for mn in ("EEGNet", "EA-EEGNet"))]
        for t in range(meta["N"]):
            for pname, label in (("CSP", "CSP-LR"), ("EA-CSP", "EA-CSP-LR")):
                path = cpath("core", name, t, f"{pname}_target")
                if os.path.exists(path):
                    tg = _load_pkl(path)
                    m = model_metrics(_logit(tg["cal_p"]), tg["cal_y"], _logit(tg["p_test"]), tg["y_test"], CFG.ALPHA)
                    rows.append(dict(dataset=name, subject=t, sid=sid + t, model=label, **m, n_train_deployed=meta["N"] - 2))
            for model_name in ("EEGNet", "EA-EEGNet"):
                ms_ = []
                for seed in seeds_ok:
                    r = _load_pkl(cpath("sec5", name, t, s5_tag(model_name, seed))); zc, yc, zt, yt = _s5_get(r)
                    ms_.append(model_metrics(zc, yc, zt, yt, CFG.ALPHA) | dict(_checks=float(r.get("checks") or 0), _viol=float(r.get("viol") or 0)))
                if ms_:
                    avg = {k: float(np.mean([m[k] for m in ms_])) for k in ms_[0]}
                    rows.append(dict(dataset=name, subject=t, sid=sid + t, model=model_name, **avg, n_train_deployed=meta["N"] - 1, n_seeds=len(seeds_ok)))
        sid += meta["N"]
    return pd.DataFrame(rows)


MODELS5 = ["CSP-LR", "EA-CSP-LR", "EEGNet", "EA-EEGNet"]


def report_s5(R, datasets):
    R.h2("۵. EEGNet / EA-EEGNet و Temperature Scaling (Section 5)")
    ds5 = [d for d in datasets if d in CFG.EEG_DATASETS]
    m5 = load_s5(ds5)
    if len(m5) == 0 or not m5.model.isin(["EEGNet", "EA-EEGNet"]).any():
        R.text("_Section 5 data not found in cache (run --section 5 on a GPU)._"); return
    R.text("**Protocol notes.** Binary (right/left, right-hand/feet) datasets BNCI2014-002 and BNCI2014-001 only; Cho2017 is not run (Limitations). "
           f"EEGNet-8,2 (single-logit head, BCE-with-logits), {CFG.EEG_EPOCHS} fixed epochs, cosine annealing, AdamW (lr {CFG.EEG_LR}, wd {CFG.EEG_WD}), batch {CFG.EEG_BATCH}, dropout {CFG.EEG_DROPOUT}; no early stopping, no label smoothing; seeds {CFG.EEG_SEEDS}. "
           f"EA-EEGNet applies Euclidean Alignment (ridge {CFG.COV_RIDGE}) to the raw trials of every subject. "
           f"Calibration scores come from K = {CFG.EEG_K}-fold subject-level cross-fitting (KFold, shuffle, random_state = seed + subject); the deployed network is trained on all N−1 source subjects, whereas the CSP-LR deployed model uses N−2 "
           "(different training-set size between rows). Temperature T is fitted on the source OOF logits only. In the binary case temperature scaling is a monotone map and does not change CP sets (only ECE/NLL/Brier).")
    m5 = m5[m5.model.isin(MODELS5)]
    if "n_seeds" in m5:
        R.text("**Seeds actually used (complete for every subject; metrics averaged over seeds within subject before testing):** " +
               "; ".join(f"{DISP[d]}: {int(g.n_seeds.iloc[0])} of {len(CFG.EEG_SEEDS)} configured" for d, g in m5[m5.model == "EEGNet"].groupby("dataset")))
    rows = []
    for lab, g in groups_of(m5, ds5):
        for mdl in MODELS5:
            d = g[g.model == mdl]
            if len(d) == 0: continue
            rows.append({"dataset": lab, "model": mdl, "N": len(d), "Acc (%)": msd(d.acc.values),
                         "ECE raw": msd(d.raw_ece.values, "num"), "ECE temp": msd(d.temp_ece.values, "num"),
                         "Brier raw": msd(d.raw_brier.values, "num"), "Brier temp": msd(d.temp_brier.values, "num"),
                         "LogLoss raw": msd(d.raw_ll.values, "num"), "LogLoss temp": msd(d.temp_ll.values, "num"),
                         "T (mean)": sig3(d["T"].mean()), "Cov (%)": msd(d["cov"].values), "SD of Cov (pp)": pc(d["cov"].std(ddof=1) if len(d) > 1 else np.nan),
                         "|Cov−0.90| (pp)": msd(d.dev.values), "under-cov < 85% (k/N)": rate_ci(is_under(d["cov"].values, uc_thr(CFG.ALPHA)), ci=False),
                         "Set size": msd(d["size"].values, "num")})
    R.table(5, "Four models, raw and temperature-scaled calibration, and Standard-CP validity (LOSO, α = 0.10)", pd.DataFrame(rows))
    T = Tests()
    contrasts = [("EA-CSP-LR vs CSP-LR", "EA-CSP-LR", "CSP-LR"), ("EA-EEGNet vs EEGNet", "EA-EEGNet", "EEGNet"),
                 ("EEGNet vs CSP-LR", "EEGNet", "CSP-LR"), ("EA-EEGNet vs EA-CSP-LR", "EA-EEGNet", "EA-CSP-LR")]
    for lab, g in groups_of(m5, ds5):
        for met, col, unit in (("accuracy", "acc", "pct"), ("ECE raw", "raw_ece", "num"), ("ECE temp", "temp_ece", "num"), ("|Cov−0.90|", "dev", "pct"), ("set size", "size", "num")):
            for cl, a, b in contrasts:
                va = g[g.model == a].set_index("sid")[col]; vb = g[g.model == b].set_index("sid")[col]
                idx = va.index.intersection(vb.index)
                if len(idx): T.add(f"F5 {lab} / {met}", lab, cl, met, va.loc[idx].values, vb.loc[idx].values, unit)
    R.table(5, "Paired Wilcoxon contrasts (subject = unit)", Tests.render(T.frame()), "Holm family = the 4 contrasts for a given (dataset, metric).")
    try:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        fig, axs = plt.subplots(2, len(ds5), figsize=(3.8 * len(ds5), 5.6), squeeze=False)
        for j, d in enumerate(ds5):
            g = m5[m5.dataset == d]
            axs[0][j].boxplot([g[g.model == m].acc.values for m in MODELS5], showmeans=True)
            axs[1][j].boxplot([g[g.model == m]["cov"].values for m in MODELS5], showmeans=True)
            axs[1][j].set_xticks(range(1, 5)); axs[1][j].set_xticklabels([m.replace("-", "-\n") for m in MODELS5], fontsize=7)
            axs[1][j].axhline(0.9, ls="--", c="k", lw=.7); axs[1][j].axhline(0.85, ls=":", c="r", lw=.7); axs[0][j].set_title(DISP[d], fontsize=9)
        axs[0][0].set_ylabel("accuracy"); axs[1][0].set_ylabel("coverage")
        savefig(fig, "fig_s5_models")
    except Exception as e:
        REP.error("fig S5", e)


# =====================================================================================
# NEW CODE 8: sanity tests, final report (extension_results_report.md), CLI
# =====================================================================================
def versions_text():
    v = {"python": platform.python_version(), "platform": platform.platform()}
    for m in ("numpy", "scipy", "sklearn", "pandas", "matplotlib", "torch", "moabb", "mne"):
        try:
            mod = __import__(m); v[m] = getattr(mod, "__version__", "?")
        except Exception:
            v[m] = "not installed"
    try:
        import torch
        v["cuda"] = str(torch.cuda.is_available()) + (f" ({torch.cuda.get_device_name(0)})" if torch.cuda.is_available() else "")
    except Exception:
        pass
    return v


def _row(name, status, value, detail=""):
    return {"test": name, "status": status, "value": value, "detail": detail}


def sanity_rows(main, datasets):
    rows = []; a0 = CFG.ALPHA; tol = CFG.REPRO_TOL
    # 1. reproduction of Table I / II
    for name in datasets:
        ref = CFG.REFERENCE.get(name); meta = read_meta(name)
        if ref is None or meta is None or len(main) == 0: continue
        exp_n = {"BNCI2014_002": 14, "BNCI2014_001": 9, "Cho2017": 49}.get(name)
        if meta["N"] != exp_n:
            rows.append(_row(f"Reproduce Table I/II — {DISP[name]}", "SKIPPED", f"N={meta['N']} (subset run)", "")); continue
        d = lambda proto, pipe="CSP": sub(main, dataset=name, pipeline=pipe, protocol=proto, alpha=a0)
        chk = [("WS accuracy (%)", 100 * d("WS").acc.mean(), ref["ws_acc"], tol["acc_pp"]),
               ("LOSO accuracy (%)", 100 * d("LOSO-full").acc.mean(), ref["loso_acc"], tol["acc_pp"]),
               ("LOSO ECE", d("LOSO-full").raw_ece.mean(), ref["loso_ece"], tol["ece"]),
               ("WS coverage (%)", 100 * d("WS").std_cov.mean(), ref["ws_cov"], tol["cov_pp"]),
               ("LOSO-matched coverage (%)", 100 * d("LOSO-matched").std_cov.mean(), ref["matched_cov"], tol["cov_pp"]),
               ("LOSO-full coverage (%)", 100 * d("LOSO-full").std_cov.mean(), ref["full_cov"], tol["cov_pp"]),
               ("LOSO-full set size", d("LOSO-full").std_size.mean(), ref["full_size"], tol["size"]),
               ("LOSO-full #under-covered subjects", float(is_under(d("LOSO-full").std_cov.values, uc_thr(a0)).sum()), ref["full_uc"], tol["uc_subjects"]),
               ("EA+Standard coverage (%)", 100 * d("LOSO-full", "EA-CSP").std_cov.mean(), ref["ea_cov"], tol["cov_pp"]),
               ("TS+Standard coverage (%)", 100 * d("LOSO-full", "TS").std_cov.mean(), ref["ts_cov"], tol["cov_pp"])]
        for lab, val, rv, tl in chk:
            ok = np.isfinite(val) and abs(val - rv) <= tl + 1e-9
            rows.append(_row(f"Reproduce {DISP[name]}: {lab}", "PASS" if ok else "FAIL", sig3(val), f"manuscript {sig3(rv)}; allowed |Δ| ≤ {tl}"))
    # 2. Beta(10,1)
    v = p_under_inf(10, 0.10, 0.85); rows.append(_row("Beta(10,1): P(Cov<0.85), n=10, α=0.1", "PASS" if abs(v - 0.85 ** 10) < 1e-9 and abs(v - 0.197) < 1e-3 else "FAIL", f"{v:.4f}", "0.85^10 = 0.1969"))
    # 3. n_min expectation
    nm = nmin_table(); g = lambda dl: int(nm[(np.isclose(nm.alpha, 0.10)) & (np.isclose(nm.delta, dl))].n_min_inf_stable.iloc[0])
    rows.append(_row("Stable n_min(α=0.10, ε=0.05): δ=0.10 ≈ 60, δ=0.05 ≈ 100 (accepted 95–115)", "PASS" if 55 <= g(0.10) <= 65 and 95 <= g(0.05) <= 115 else "FAIL", f"{g(0.10)} / {g(0.05)}", ""))
    # 4. weighted-CP with uniform weights == Standard CP (inline random test + data)
    rng = np.random.default_rng(0); mis = 0; ntest = 0
    for n in (9, 10, 19, 50, 137):
        for al in (0.05, 0.10, 0.20):
            s = rng.random(n); p = rng.random(300); q = conformal_q(s, al); S0 = make_sets(p, q, q)
            mis += int((S0 != weighted_sets(p, s, np.ones(n), np.ones(300), al)).sum()); ntest += 1
    rows.append(_row("Weighted-CP with uniform weights = Standard CP (synthetic scores)", "PASS" if mis == 0 else "FAIL", f"{mis} mismatching set entries", f"{ntest} (n, α) configurations"))
    s4 = load_s4(datasets)
    if len(s4):
        mm = int(sum(s4[c].sum() for c in s4.columns if c.startswith("mism_uniform__")))
        rows.append(_row("Weighted-CP uniform = Standard CP (real targets, all pipelines)", "PASS" if mm == 0 else "FAIL", f"{mm} mismatching entries", f"{len(s4)} target subjects"))
        ess_ok = True; wneg = 0; viol = 0; chk = 0; nan = 0; emin = np.inf; emax = -np.inf
        for sp in CFG.DR_SPACES:
            if f"ess__{sp}" not in s4: continue
            e, n = s4[f"ess__{sp}"].values, s4[f"n_src__{sp}"].values
            ess_ok &= bool(np.all(e >= 1 - 1e-9) and np.all(e <= n + 1e-6)); emin = min(emin, np.min(e / n)); emax = max(emax, np.max(e / n))
            wneg += int((s4[f"wmin__{sp}"].values < 0).sum()); viol += int(s4[f"viol__{sp}"].sum()); chk += int(s4[f"checks__{sp}"].sum()); nan += int(s4[f"nan__{sp}"].sum())
        rows.append(_row("ESS ∈ [1, n_src]", "PASS" if ess_ok else "FAIL", f"ESS/n_src ∈ [{sig3(emin)}, {sig3(emax)}]", ""))
        rows.append(_row("Density-ratio weights non-negative", "PASS" if wneg == 0 else "FAIL", f"{wneg} subjects with negative weight", ""))
        rows.append(_row("Cross-fitting: no point weighted by a classifier trained on it; every point scored exactly once", "PASS" if viol == 0 and nan == 0 else "FAIL",
                         f"violations={viol}, unscored points={nan}", f"{chk} point-scorings checked"))
    # 5. singleton == threshold ; CRC
    dm, ex, _ = load_s3(datasets)
    if len(ex):
        mm = int(ex[ex.kind == "info"].mism.sum())
        rows.append(_row("Singleton-CP ≡ threshold on max p̂ (target + calibration points)", "PASS" if mm == 0 else "FAIL", f"max difference: {mm} mismatching decisions", f"{int((ex.kind == 'info').sum())} (subject, pipeline) pairs"))
        c = ex[ex.kind == "crc"]
        rows.append(_row("CRC: calibration empirical bound ≤ r at τ̂", "PASS" if bool(c.ok.astype(bool).all()) else "FAIL", f"{int((~c.ok.astype(bool)).sum())} violations", f"τ̂ = ∞ (no feasible τ) in {int((~np.isfinite(c.tau)).sum())} of {len(c)} cases"))
    # 6. temperature scaling leaves binary CP sets unchanged
    z = rng.normal(0, 3, 500); y = (rng.random(500) < expit(z)).astype(int); zt = rng.normal(0, 3, 200); yt = (rng.random(200) < expit(zt)).astype(int)
    mmx = model_metrics(z, y, zt, yt, 0.10)["set_mismatch"]
    rows.append(_row("Temperature scaling keeps binary CP sets identical (synthetic logits)", "PASS" if mmx == 0 else "FAIL", f"{mmx} mismatching set entries", ""))
    m5 = load_s5([d for d in datasets if d in CFG.EEG_DATASETS]) if any(d in CFG.EEG_DATASETS for d in datasets) else pd.DataFrame()
    if len(m5):
        mm = int(m5.set_mismatch.sum())
        rows.append(_row("Temperature scaling keeps CP sets identical (real models)", "PASS" if mm == 0 else "FAIL", f"{mm} mismatching set entries", f"{len(m5)} (subject, model) pairs"))
    # 7. leakage
    checks = viol = 0; legacy = False
    for name in datasets:
        for p in PIPES:
            path = cpath("core", name, "all", f"{p}_leak")
            if os.path.exists(path):
                r = _load_pkl(path)
                if r["checks"] is None: legacy = True
                else: checks += r["checks"]; viol += r["viol"]
        for t in range(read_meta(name)["N"] if read_meta(name) else 0):
            for tag in [s5_tag(m, s) for m in ("EEGNet", "EA-EEGNet") for s in CFG.EEG_SEEDS]:
                path = cpath("sec5", name, t, tag)
                if os.path.exists(path):
                    r = _load_pkl(path)
                    if r.get("checks") is None: legacy = True
                    else: checks += r["checks"]; viol += r["viol"]
    rows.append(_row("No leakage: held-out subject never in the training set of CSP / LR / EEGNet (structural check per fit)", "PASS" if viol == 0 else "FAIL",
                     f"violations={viol}", f"{checks} fits checked" + ("; LOSO scores loaded from the legacy cache were not re-verified" if legacy else "") +
                     ". Scaler/PCA/CSP/tangent reference (Section 4) and temperature (Section 5) are fitted on source data only by construction; the unlabeled target trials enter only EA and the domain classifier."))
    tot = sum((read_meta(d) or {"N": 0})["N"] for d in datasets if d in CFG.REFERENCE)
    if CFG.MODE == "full" and set(datasets) >= set(CFG.REFERENCE):
        rows.append(_row("Independent subjects N = 72 (14 + 9 + 49)", "PASS" if tot == CFG.EXPECTED_N else "FAIL", str(tot), ""))
    return rows


def build_report(datasets, runtime_secs, invocations):
    main, sid_map = collect_main(datasets)
    R = Report(); v = versions_text()
    R.parts.append("# extension_results_report.md\n")
    R.parts.append(f"Generated: {datetime.datetime.now().isoformat(timespec='minutes')}  |  total compute time over all invocations: {runtime_secs / 60:.1f} min  |  invocations: {invocations}\n")
    R.parts.append("## Header\n")
    R.parts.append("**Library versions**\n\n```\n" + json.dumps(v, indent=1) + "\n```\n")
    R.parts.append("**CONFIG (complete)**\n\n```\n" + "\n".join(f"{k}: {json.dumps(val, default=str)}" for k, val in CONFIG.items()) + "\n```\n")
    R.parts.append(f"**Seeds**: global SEED={CFG.SEED}; few-shot RNG = default_rng([SEED, 202, subject, n, draw]); size-matched draws [SEED, 101, subject, draw]; "
                   f"domain cross-fitting [SEED, 404, subject]; EEGNet source folds KFold(random_state = seed + subject), network seeds = seed*100 + subject*10 + fold (99 = deployed); EEGNet seeds {CFG.EEG_SEEDS}.\n")
    subj = []
    for d in datasets:
        m = read_meta(d)
        if m: subj.append(f"- {DISP[d]}: N={m['N']}; subject ids {m['subjects']}; trials/subject (median) {int(np.median(m['n_trials']))}; channels {m['C']}; {m['note']}")
    R.parts.append("**Subjects used**\n\n" + "\n".join(subj) + "\n")
    R.parts.append("**Conventions.** Subject = statistical unit; repeated draws/seeds are averaged within subject before any test. Paired two-sided Wilcoxon; Holm within the stated small family; "
                   "bootstrap CIs resample subjects (B = %d). Percent columns have 1 decimal, other numbers 3 significant digits. p < 0.001 is shown as '<0.001' with the exact value in the next column. "
                   "Under-coverage = per-subject coverage < 1−α−0.05 (strict, float-safe). pp = percentage points.\n" % CFG.N_BOOT)
    R.h2("۰. تست‌های صحت (Sanity)")
    rows = sanity_rows(main, datasets)
    R.table(0, "Sanity tests", pd.DataFrame(rows))
    n_fail = sum(1 for r in rows if r["status"] == "FAIL")
    R.text(f"**Summary: {sum(1 for r in rows if r['status'] == 'PASS')} PASS, {n_fail} FAIL, {sum(1 for r in rows if r['status'] == 'SKIPPED')} SKIPPED.**")
    for fn, args in ((report_s1, (R, main, sid_map, datasets)), (report_s2, (R, datasets)), (report_s3, (R, datasets)),
                     (report_s4, (R, main, datasets)), (report_s5, (R, datasets))):
        try:
            fn(*args)
        except Exception as e:
            REP.error(fn.__name__, e); R.text(f"_ERROR while building {fn.__name__}: {type(e).__name__}: {e}_")
    R.h2("۶. فهرست فایل‌های خروجی")
    figs = sorted(f for f in os.listdir(STATE.fig)) if os.path.isdir(STATE.fig) else []
    R.text("Figures (PNG + vector PDF): " + (", ".join(f"figures/{f}" for f in figs) or "none"))
    cs = []
    for sec in sorted(os.listdir(STATE.cache)) if os.path.isdir(STATE.cache) else []:
        p = os.path.join(STATE.cache, sec)
        if os.path.isdir(p):
            fl = os.listdir(p); cs.append(f"cache/{sec}/: {len(fl)} files, {sum(os.path.getsize(os.path.join(p, f)) for f in fl) / 1e6:.1f} MB")
    R.text("Cache (resume points): " + "; ".join(cs))
    R.text("Report: extension_results_report.md")
    R.h2("Run diagnostics (this invocation)")
    R.text("Stages: " + "; ".join(f"{s['name']} [{s['status']}] {s['secs']:.0f}s" for s in REP.stages)[:6000])
    if REP.errors:
        R.text("Errors:\n```\n" + "\n".join(f"{st}: {msg}" for st, msg, _ in REP.errors)[:3000] + "\n```")
    if REP.warnings:
        R.text("Warnings:\n```\n" + "\n".join(REP.warnings[:40]) + "\n```")
    return R.render()


# =====================================================================================
# CLI
# =====================================================================================
def apply_smoke():
    set_cfg(MODE="smoke", DATASETS=["SYN_A", "SYN_B", "SYN_C"], WS_REPEATS=1, SIZE_MATCH_DRAWS=10, N_BOOT=300, N_SEEDS=6,
            LR_CS=[1e-2, 1.0, 100.0], LR_CS_TS=[1e-3, 1e-1, 1.0], PROTO_MAX_TRIALS=40, THEORY_N=[10, 20, 40, 80], EEG_DATASETS=[],
            TS_PCA_DIM=6, DR_C_GRID=[1e-2, 1.0], REFERENCE={}, DPI=100)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--section", default="all"); ap.add_argument("--datasets", default=None); ap.add_argument("--force", action="store_true")
    ap.add_argument("--quick", action="store_true"); ap.add_argument("--report-only", action="store_true"); ap.add_argument("--out", default=None)
    ap.add_argument("--legacy-cache", default=None); ap.add_argument("--no-drive", action="store_true"); ap.add_argument("--synthetic", action="store_true"); ap.add_argument("--allow-cpu", action="store_true")
    ap.add_argument("--eegnet-seeds", type=int, default=None, help="number of Section-5 seeds (42, 43, ...); default 5")
    args, _ = ap.parse_known_args(argv)
    warnings.filterwarnings("ignore"); os.environ["PYTHONWARNINGS"] = "ignore"
    if args.synthetic: apply_smoke()
    if args.eegnet_seeds is not None: set_cfg(EEG_SEEDS=[42 + i for i in range(args.eegnet_seeds)])
    if args.datasets: set_cfg(DATASETS=args.datasets.split(","))
    suffix = ""
    if args.quick:
        set_cfg(MAX_SUBJECTS={d: CFG.QUICK_N_SUBJECTS for d in CFG.DATASETS}, N_SEEDS=min(CFG.N_SEEDS, 10), SIZE_MATCH_DRAWS=min(CFG.SIZE_MATCH_DRAWS, 20),
                N_BOOT=min(CFG.N_BOOT, 500), EEG_EPOCHS=2, EEG_SEEDS=[42], REFERENCE={}); suffix = "_quick"
    if CFG.MODE == "smoke": suffix = "_smoke"
    STATE.force = bool(args.force or CFG.FORCE_RECOMPUTE)
    root = os.getcwd()
    if in_colab() and CFG.USE_DRIVE and not args.no_drive:
        root = "/content"
        if os.path.isdir("/content/drive/MyDrive"): root = "/content/drive/MyDrive"
        else:
            try:
                from google.colab import drive; drive.mount("/content/drive"); root = "/content/drive/MyDrive"
            except Exception as e:
                print(f"Drive not mounted ({type(e).__name__}); outputs go to /content (lost on runtime reset).")
    elif in_colab():
        root = "/content"
    out = args.out or CFG.OUT_DIR or os.path.join(root, "claude_ext_results" + suffix)
    STATE.out = out; STATE.cache = os.path.join(out, "cache"); STATE.fig = os.path.join(out, "figures")
    for d in (STATE.cache, STATE.fig, os.path.join(out, "logs")): os.makedirs(d, exist_ok=True)
    STATE.legacy = args.legacy_cache or CFG.LEGACY_CACHE_DIR
    if STATE.legacy and not os.path.isdir(STATE.legacy):
        print(f"legacy cache dir not found: {STATE.legacy} (ignored)"); STATE.legacy = None
    REP.open(os.path.join(out, "logs", "run.log")); REP.log(f"OUTPUT DIRECTORY: {out}")
    secs = {"1", "2", "3", "4", "5"} if args.section == "all" else set(args.section.replace(" ", "").split(","))
    t0 = time.time()
    try:
        datasets = list(CFG.DATASETS)
        if not args.report_only:
            ensure_packages(need_moabb=CFG.MODE != "smoke")
            try:
                import mne, logging; mne.set_log_level("ERROR"); logging.getLogger("moabb").setLevel(logging.ERROR)
            except Exception: pass
            REP.log(json.dumps(versions_text()))
            for name in datasets:                                         # pass A: sections 1-4 (CPU)
                if not (secs & {"1", "2", "3", "4"}): break
                with REP.stage(f"DATASET {name} (sections {sorted(secs & {'1', '2', '3', '4'})})"):
                    run_core(name)
                    if "1" in secs: run_s1(name)
                    if "2" in secs: run_s2(name)
                    if "3" in secs: run_s3(name)
                    if "4" in secs: run_s4(name)
                STATE.ctx.pop(name, None)
                import gc; gc.collect()
            if "5" in secs:                                               # pass B: GPU, last
                try:
                    import torch; has_gpu = bool(torch.cuda.is_available())
                except Exception:
                    has_gpu = False
                run5 = has_gpu or args.quick or args.allow_cpu
                if not run5:
                    msg = ("SECTION 5 SKIPPED: no GPU detected (CPU would take tens of hours). Colab: Runtime > Change runtime type > GPU, "
                           "then re-run with --section 5 (finished work is cached). Use --allow-cpu to override.")
                    REP.warn(msg); print(msg)
                for seed in (CFG.EEG_SEEDS if run5 else []):                  # seed OUTERMOST: the first seed finishes for all datasets first
                    for name in [d for d in datasets if d in CFG.EEG_DATASETS]:
                        with REP.stage(f"DATASET {name} (section 5, seed {seed})"):
                            run_core(name)                                    # CSP / EA-CSP LOSO scores are needed for the comparison (cached)
                            run_s5(name, seeds=[seed])
                        STATE.ctx.pop(name, None)
        # runtime bookkeeping + report
        rt_path = os.path.join(out, "logs", "runtime.json")
        hist = json.load(open(rt_path)) if os.path.exists(rt_path) else []
        if not args.report_only:
            hist.append(dict(when=datetime.datetime.now().isoformat(timespec="seconds"), sections=sorted(secs), secs=time.time() - t0))
            json.dump(hist, open(rt_path, "w"))
        present = [d for d in datasets if read_meta(d) is not None]
        with REP.stage("build report"):
            txt = build_report(present, sum(h["secs"] for h in hist), len(hist))
            with open(os.path.join(out, "extension_results_report.md"), "w", encoding="utf-8") as f: f.write(txt)
        REP.log(f"REPORT: {os.path.join(out, 'extension_results_report.md')}")
    except Exception as e:
        REP.error("FATAL", e)
    finally:
        if in_colab():
            try:
                from google.colab import files; files.download(os.path.join(out, "extension_results_report.md"))
            except Exception: pass
    return out


if __name__ == "__main__":
    main()
