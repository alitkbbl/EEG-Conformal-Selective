#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=====================================================================================
 Statistical Evaluation and Coverage Improvement of Conformal Prediction and
 Selective Classification under Cross-Subject Distribution Shift in MI-EEG
 (Bachelor's project - Ali Taghizadeh - Amirkabir University of Technology)
=====================================================================================
 ONE self-contained script.  Run in Google Colab:

     !python bci_conformal_experiments.py --mode smoke     # ~3 min, synthetic data, checks the code
     !python bci_conformal_experiments.py --mode quick     # BNCI2014-002 + BNCI2014-001 (real data)
     !python bci_conformal_experiments.py --mode full      # + Cho2017 (52 subjects, big download!)

 (or paste it into one notebook cell and call main() / change CFG.MODE at the top)

 What it produces (inside OUT_DIR):
     figures/   publication-style figures (PNG 300 dpi + vector PDF)
     tables/    CSV + LaTeX (booktabs) tables that map 1:1 to the paper's Tables I..IV
     data/      per-subject / per-seed raw result tables (CSV)
     paper/     key_findings.md  + paper_numbers.json  (numbers to fill the \\todo{} blocks)
     FEEDBACK_send_me.md   <- send this file back to debug / fix anything
     results_bundle.zip    everything above in one zip

 Design notes
   * Everything heavy is computed from per-trial covariance matrices (CSP, Euclidean
     Alignment and tangent-space features are all functions of covariances), so the raw
     EEG is touched once per subject and then discarded.  No pyRiemann dependency
     (own numpy implementation of Riemannian mean / distance / tangent space).
   * LOSO uses subject-level cross-fitting.  The fold model for scoring source subject s
     while target = t is trained on all \\ {s,t}; this is symmetric in (s,t), so each
     unordered pair is fitted once (N(N-1)/2 fits instead of N(N-1)).
   * No finite-sample coverage guarantee is claimed for cross-subject deployment.
=====================================================================================
"""
import os, sys, time, json, math, pickle, hashlib, warnings, traceback, platform
import argparse, zipfile, shutil, subprocess, datetime, itertools, contextlib, re
from types import SimpleNamespace
from collections import namedtuple, OrderedDict
import numpy as np
import pandas as pd

# =====================================================================================
# 0. CONFIGURATION  (edit here)
# =====================================================================================
CFG = SimpleNamespace(
    MODE="full",                    # smoke | quick | full   (command line --mode overrides)
    OUT_DIR="bci_cp_results",       # relative to /content in Colab
    USE_DRIVE=True,                 # Colab: save outputs + caches to Google Drive (survives disconnects)
    FORCE_RECOMPUTE=False,          # ignore caches
    CACHE_VERSION="v1",             # bump to invalidate caches after a code fix
    SHOW_FIGS=True,                 # plt.show() inside notebooks
    SEED=42,
    ALPHA=0.10,                     # nominal miscoverage  (90 % coverage)
    DATASETS=["BNCI2014_002", "BNCI2014_001", "Cho2017"],
    MAX_SUBJECTS={},                # e.g. {"Cho2017": 12} to subsample for speed
    EXCLUDE_SUBJECTS={"Cho2017": "auto"},   # "auto" = MOABB attribute if present, else [32,46,49]
    # --- preprocessing (MOABB: zero-phase 4th-order Butterworth via MNE iir + filtfilt)
    FMIN=8.0, FMAX=30.0, RESAMPLE=128, TMIN=None, TMAX=None,   # None -> dataset's own MI interval
    COV_RIDGE=1e-3,                 # shrinkage of trial covariances toward scaled identity
    N_CSP_PAIRS=3,                  # M = 6 spatial components (3 per class)
    LR_CS=[1e-3, 1e-2, 1e-1, 1.0, 10.0, 100.0],
    LR_CS_TS=[1e-4, 1e-3, 1e-2, 1e-1, 1.0],
    # --- protocols
    WS_REPEATS=3,                   # repetitions of the 5-fold within-subject protocol
    SIZE_MATCH_DRAWS=100,           # random draws for the size-matched LOSO calibration set
    ALPHA_SWEEP_DRAWS=20,
    FEWSHOT_N=[5, 10, 20, 40, 80], N_SEEDS=30,
    GAMMA_MAIN=2.0, GAMMA_SWEEP=[0.5, 1.0, 2.0, 4.0, 8.0],     # gamma = GAMMA / median source-source distance
    ALPHA_GRID=[0.02, 0.05, 0.10, 0.15, 0.20, 0.30, 0.40, 0.50],
    DRIFT_BLOCKS=5,
    THR_BASELINE=0.90,              # plain confidence-threshold baseline: abstain if max p < THR
    # --- tangent-space robustness pipeline
    TS_ENABLED=True, TS_MAX_CHANNELS=24, TS_CAP_THRESHOLD_TRIALS=6000, TS_TRAIN_CAP_PER_SUBJ=60,
    PROTO_MAX_TRIALS=100,           # trials per subject used for the Riemannian subject prototype
    # --- statistics / reporting
    N_BOOT=5000, UNDER_COV_MARGIN=0.05, LOW_PERF_THRESH=0.70,
    DPI=300,
)
P_EPS = 1e-6                        # probability clipping for log-loss / calibrators
DISP = {"BNCI2014_002": "BNCI2014-002", "BNCI2014_001": "BNCI2014-001", "Cho2017": "Cho2017",
        "SYN_A": "Synthetic-A", "SYN_B": "Synthetic-B", "SYN_C": "Synthetic-C"}


def apply_mode(mode):
    CFG.MODE = mode
    if mode == "smoke":
        CFG.DATASETS = ["SYN_A", "SYN_B", "SYN_C"]
        CFG.N_SEEDS = 8; CFG.WS_REPEATS = 1; CFG.SIZE_MATCH_DRAWS = 12; CFG.ALPHA_SWEEP_DRAWS = 5
        CFG.N_BOOT = 400; CFG.DPI = 110; CFG.GAMMA_SWEEP = [1.0, 2.0, 4.0]; CFG.LR_CS = [1e-2, 1.0, 100.0]
        CFG.LR_CS_TS = [1e-3, 1e-1, 1.0]; CFG.PROTO_MAX_TRIALS = 40
    elif mode == "quick":
        CFG.DATASETS = ["BNCI2014_002", "BNCI2014_001"]
    elif mode == "full":
        pass
    else:
        raise ValueError("mode must be smoke|quick|full")


# =====================================================================================
# 1. ENVIRONMENT, LOGGING AND THE FEEDBACK REPORT
# =====================================================================================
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


# =====================================================================================
# 6. PROTOCOLS: within-subject CV and LOSO with subject-level cross-fitting
# =====================================================================================
def run_within_subject(ds, pipe):
    from sklearn.model_selection import StratifiedKFold
    rows, store = [], {}
    prog = Progress(ds.N, f"within-subject {ds.name}/{pipe.name}", 0.25)
    for s in range(ds.N):
        covs_s = pipe.view(s); a, b = ds.slices[s]; y_s = ds.y[a:b]; n_s = len(y_s); ms = []
        for rep in range(CFG.WS_REPEATS):
            skf = StratifiedKFold(5, shuffle=True, random_state=CFG.SEED + 1000 * rep + s)
            test_folds = [te for _, te in skf.split(np.zeros(n_s), y_s)]
            folds = []
            for k in range(5):
                te, ca = test_folds[k], test_folds[(k + 1) % 5]
                tr = np.concatenate([test_folds[j] for j in range(5) if j not in (k, (k + 1) % 5)])   # 3 train / 1 cal / 1 test
                mdl = fit_model(pipe.kind, [covs_s[tr]], [y_s[tr]], None, CFG.SEED + s + k)
                folds.append(Fold(mdl.p1(covs_s[te]), y_s[te], mdl.p1(covs_s[ca]), y_s[ca], None))
            m, (yy, outs) = pooled_eval(folds, CFG.ALPHA, True, CFG.THR_BASELINE)
            ms.append(m)
            if rep == 0:
                store[s] = dict(folds=folds, y=yy, outs=outs)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            row = {k: float(np.nanmean([m[k] for m in ms])) for k in ms[0]}
        row.update(dataset=ds.name, pipeline=pipe.name, protocol="WS", subject=s, subject_id=ds.subjects[s],
                   n_test=n_s, n_cal=len(test_folds[0]))
        rows.append(row); prog.step()
    return rows, store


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


def loso_raw(ds, pipe, cache_dir):
    sig = json.dumps(dict(sig=cfg_signature(ds.name), pipe=pipe.name, cs=CFG.LR_CS, cst=CFG.LR_CS_TS, np_=CFG.N_CSP_PAIRS,
                          N=ds.N, n=ds.n_trials, ts=(CFG.TS_MAX_CHANNELS, CFG.TS_TRAIN_CAP_PER_SUBJ, CFG.TS_CAP_THRESHOLD_TRIALS,
                                                      CFG.PROTO_MAX_TRIALS), seed=CFG.SEED), default=str)
    path = os.path.join(cache_dir, f"loso_{ds.name}_{pipe.name}_{hashlib.md5(sig.encode()).hexdigest()[:10]}.pkl")
    if os.path.exists(path) and not CFG.FORCE_RECOMPUTE:
        REP.log(f"LOSO cache hit: {path}")
        with open(path, "rb") as f:
            return pickle.load(f)
    N = ds.N; all_s = list(range(N))
    cross = [dict() for _ in range(N)]; p_test = [None] * N
    prog = Progress(N * (N - 1) // 2 + N, f"LOSO fits {ds.name}/{pipe.name}", 0.1)
    for a in range(N):
        for b in range(a + 1, N):
            mdl = fit_loso(pipe, [u for u in all_s if u not in (a, b)], CFG.SEED + a * 131 + b)
            cross[b][a] = mdl.p1(pipe.view(a)); cross[a][b] = mdl.p1(pipe.view(b))
            prog.step()
    for t in range(N):
        mdl = fit_loso(pipe, [u for u in all_s if u != t], CFG.SEED + 9999 + t)
        p_test[t] = mdl.p1(pipe.view(t)); prog.step()
    targets = []
    for t in range(N):
        src = [s for s in all_s if s != t]; a, b = ds.slices[t]
        cal_p = np.concatenate([cross[t][s] for s in src])
        cal_y = np.concatenate([ds.y[ds.slices[s][0]:ds.slices[s][1]] for s in src])
        cal_subj = np.concatenate([np.full(ds.n_of(s), s) for s in src])
        targets.append(Target(p_test[t], ds.y[a:b].copy(), ds.order[a:b].copy(), cal_p, cal_y, cal_subj))
    with open(path, "wb") as f:
        pickle.dump(targets, f)
    return targets


# =====================================================================================
# 7. ANALYSES ON THE STORED PROBABILITIES
# =====================================================================================
def fs_eval(p, y, test_idx, q):
    S = make_sets(p[test_idx], q, q); yt = y[test_idx]
    inset = S[np.arange(len(yt)), yt]; size = S.sum(1); single = size == 1
    yhat = S[:, 1].astype(int)
    return dict(cov=float(inset.mean()), size=float(size.mean()), phi=float(single.mean()),
                selrisk=float(np.mean(yhat[single] != yt[single])) if single.any() else np.nan,
                q_inf=float(np.isinf(q)), n_eval=int(len(yt)))


def fewshot_target(t, tg, ds, pname):
    """Random vs chronological target calibration + size-matched source-subsampling control."""
    alpha = CFG.ALPHA; p, y = tg.p_test, tg.y_test; n_t = len(y)
    chrono = np.argsort(tg.order, kind="stable")
    s_true = np.where(y == 1, 1 - p, p); cal_s = np.where(tg.cal_y == 1, 1 - tg.cal_p, tg.cal_p)
    rows = []
    base = dict(dataset=ds.name, pipeline=pname, subject=t)
    for n in CFG.FEWSHOT_N:
        if n_t - n < 20:
            continue
        ch_cal, ch_test = chrono[:n], chrono[n:]
        r = fs_eval(p, y, ch_test, conformal_q(s_true[ch_cal], alpha))
        rows.append(dict(base, strategy="chrono", n=n, seed=0, **r))
        for sd in range(CFG.N_SEEDS):
            rng = np.random.default_rng([CFG.SEED, 202, t, n, sd])
            pick = stratified_pick(y, n, rng)
            mask = np.ones(n_t, bool); mask[pick] = False; test_idx = np.flatnonzero(mask)
            rows.append(dict(base, strategy="random", n=n, seed=sd, **fs_eval(p, y, test_idx, conformal_q(s_true[pick], alpha))))
            sp = stratified_pick(tg.cal_y, n, rng); q_src = conformal_q(cal_s[sp], alpha)
            rows.append(dict(base, strategy="src_ctrl_random", n=n, seed=sd, **fs_eval(p, y, test_idx, q_src)))
            rows.append(dict(base, strategy="src_ctrl_chrono", n=n, seed=sd, **fs_eval(p, y, ch_test, q_src)))
    return rows


def analyze_loso(ds, pname, targets, D, n_cal_ws, ws_store):
    alpha, thr = CFG.ALPHA, CFG.THR_BASELINE
    N = ds.N
    R = dict(full=[], matched=[], gamma=[], alpha=[], fs=[], drift=[], pooled={})
    sweep_names = [f"w{g:g}" for g in CFG.GAMMA_SWEEP]
    prog = Progress(N, f"LOSO analysis {ds.name}/{pname}", 0.25)
    for t in range(N):
        tg = targets[t]; src = [s for s in range(N) if s != t]
        Dss = D[np.ix_(src, src)]; med = float(np.median(Dss[np.triu_indices(len(src), 1)]))
        d_t = D[t].copy(); wv, ess = {}, {}
        for g, nm in zip(CFG.GAMMA_SWEEP, sweep_names):
            u_sub = np.exp(-g * d_t / med); u_sub[t] = 0.0
            wv[nm] = u_sub[tg.cal_subj]; ess[nm] = float(u_sub.sum() ** 2 / np.sum(u_sub ** 2) / len(src))
        wv["w"] = np.exp(-CFG.GAMMA_MAIN * d_t / med)[tg.cal_subj]
        base = dict(dataset=ds.name, pipeline=pname, subject=t, subject_id=ds.subjects[t], n_test=len(tg.y_test), n_cal=len(tg.cal_y))
        fold = Fold(tg.p_test, tg.y_test, tg.cal_p, tg.cal_y, wv)
        m, (yy, outs) = pooled_eval([fold], alpha, True, thr)
        row = {k: v for k, v in m.items() if not any(k.startswith(sn + "_") for sn in sweep_names)}
        row.update(base, protocol="LOSO-full", dist_to_pool=float(d_t[src].mean() / med))
        R["full"].append(row)
        for g, nm in zip(CFG.GAMMA_SWEEP, sweep_names):
            R["gamma"].append(dict(base, gamma=g, ess_frac=ess[nm], cov=m[f"{nm}_cov"], size=m[f"{nm}_size"], gap=m[f"{nm}_gap"],
                                   phi=m[f"{nm}_phi"], selrisk=m[f"{nm}_selrisk"], std_cov=m["std_cov"], mon_cov=m["mon_cov"]))
        R["pooled"][t] = dict(y=yy, outs={k: v for k, v in outs.items() if k in ("raw", "platt", "iso", "set_std", "set_mon", "set_w")})
        # ---- size-matched LOSO calibration set (same size as the within-subject calibration fold)
        m_sz = int(n_cal_ws[t]); ms = []
        for d in range(CFG.SIZE_MATCH_DRAWS):
            rng = np.random.default_rng([CFG.SEED, 101, t, d]); sub = stratified_pick(tg.cal_y, m_sz, rng)
            mm, _ = pooled_eval([Fold(tg.p_test, tg.y_test, tg.cal_p[sub], tg.cal_y[sub], None)], alpha, True, thr); ms.append(mm)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            rm = {k: float(np.nanmean([x[k] for x in ms])) for k in ms[0]}
        rm.update(base, protocol="LOSO-matched", n_cal=m_sz); R["matched"].append(rm)
        # ---- coverage versus nominal level (alpha sweep): WS, LOSO-matched, LOSO-full
        for alp in CFG.ALPHA_GRID:
            mf, _ = pooled_eval([Fold(tg.p_test, tg.y_test, tg.cal_p, tg.cal_y, {"w": wv["w"]})], alp, False, thr)
            R["alpha"].append(dict(base, protocol="LOSO-full", alpha=alp, **{k: mf[k] for k in mf if k.split("_")[0] in ("std", "mon", "w") and k.split("_")[1] in ("cov", "size", "phi", "selrisk")}))
            dm = []
            for d in range(CFG.ALPHA_SWEEP_DRAWS):
                rng = np.random.default_rng([CFG.SEED, 303, t, d]); sub = stratified_pick(tg.cal_y, m_sz, rng)
                dm.append(pooled_eval([Fold(tg.p_test, tg.y_test, tg.cal_p[sub], tg.cal_y[sub], None)], alp, False, thr)[0])
            R["alpha"].append(dict(base, protocol="LOSO-matched", alpha=alp, **{k: float(np.nanmean([x[k] for x in dm])) for k in dm[0] if k.split("_")[0] in ("std", "mon") and k.split("_")[1] in ("cov", "size", "phi", "selrisk")}))
            if t in ws_store:
                mw, _ = pooled_eval(ws_store[t]["folds"], alp, False, thr)
                R["alpha"].append(dict(base, protocol="WS", alpha=alp, **{k: mw[k] for k in mw if k.split("_")[0] in ("std", "mon") and k.split("_")[1] in ("cov", "size", "phi", "selrisk")}))
        # ---- temporal drift of the zero-shot standard CP (chronological blocks of the target session)
        S = outs["set_std"]; pr = (tg.p_test >= 0.5).astype(int)
        for bi, bidx in enumerate(np.array_split(np.argsort(tg.order, kind="stable"), CFG.DRIFT_BLOCKS)):
            sm = set_metrics(tg.y_test[bidx], S[bidx], alpha)
            R["drift"].append(dict(base, block=bi, acc=float(np.mean(pr[bidx] == tg.y_test[bidx])), cov=sm["cov"], size=sm["size"], phi=sm["phi"], selrisk=sm["selrisk"]))
        # ---- few-shot calibration
        R["fs"].extend(fewshot_target(t, tg, ds, pname))
        prog.step()
    return R


def process_dataset(name, cache_dir):
    ds = get_dataset(name, cache_dir)
    cnt = np.array([[np.sum(ds.y[a:b] == c) for c in (0, 1)] for a, b in ds.slices])
    info = pd.DataFrame(dict(subject=range(ds.N), subject_id=ds.subjects, n_trials=cnt.sum(1), n_class0=cnt[:, 0], n_class1=cnt[:, 1],
                             n_sessions=[len(np.unique(ds.session[a:b])) for a, b in ds.slices]))
    REP.section(f"Data summary: {name}",
                f"{ds.note}\nclasses={ds.classes}  N={ds.N}  channels={ds.C}  total trials={ds.n_trials}\n"
                f"trials/subject: min={info.n_trials.min()} median={int(info.n_trials.median())} max={info.n_trials.max()}\n"
                f"class balance (class1 share): min={np.min(cnt[:, 1] / cnt.sum(1)):.2f} max={np.max(cnt[:, 1] / cnt.sum(1)):.2f}\n"
                f"sessions/subject: {sorted(set(info.n_sessions.tolist()))}")
    REP.check(f"{name}: covariances finite", np.isfinite(ds.covs).all())
    REP.check(f"{name}: covariances SPD (min eig>0 on 200 random trials)",
              all(np.linalg.eigvalsh(ds.covs[i]).min() > 0 for i in np.random.default_rng(0).choice(ds.n_trials, min(200, ds.n_trials), replace=False)))
    REP.check(f"{name}: every subject has both classes with >=20 trials", bool((cnt >= 20).all()), f"min count {cnt.min()}")
    pipes = build_pipelines(ds)
    protos0 = subject_prototypes(ds.covs, ds.slices, CFG.PROTO_MAX_TRIALS, CFG.SEED + 3)
    D = pairwise_riemann(protos0)
    REP.log(f"{name}: subject-prototype Riemannian distances: median {np.median(D[np.triu_indices(ds.N, 1)]):.3f}, max {D.max():.3f}")
    n_cal_ws = np.array([int(round(ds.n_of(s) / 5)) for s in range(ds.N)])
    out = dict(name=name, N=ds.N, C=ds.C, classes=ds.classes, subjects=ds.subjects, info=info, D=D, note=ds.note,
               ts_channels=(len(pipes["TS"].ch_idx) if "TS" in pipes else None),
               main=[], gamma=[], alpha=[], fs=[], drift=[], pooled={}, ws_store={})
    for pname in [p for p in ("CSP", "TS") if p in pipes]:
        with REP.stage(f"within-subject {name}/{pname}"):
            rows, store = run_within_subject(ds, pipes[pname])
            out["main"] += rows; out["ws_store"][pname] = store
            out["pooled"][(pname, "WS")] = {s: dict(y=v["y"], outs={k: o for k, o in v["outs"].items() if k in ("raw", "platt", "iso", "set_std", "set_mon")}) for s, v in store.items()}
    for pname in pipes:
        with REP.stage(f"LOSO {name}/{pname}"):
            targets = loso_raw(ds, pipes[pname], cache_dir)
            R = analyze_loso(ds, pname, targets, D, n_cal_ws, out["ws_store"].get(pname, {}))
            out["main"] += R["full"] + R["matched"]; out["gamma"] += R["gamma"]; out["alpha"] += R["alpha"]
            out["fs"] += R["fs"]; out["drift"] += R["drift"]; out["pooled"][(pname, "LOSO-full")] = R["pooled"]
            del targets, R
    out["ws_store"] = None          # free memory (folds not needed any more)
    return out


# =====================================================================================
# 8. STATISTICS
# =====================================================================================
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


def sel(main, ds, pipe, proto):
    d = main[(main.dataset == ds) & (main.pipeline == pipe) & (main.protocol == proto)]
    return d.sort_values("subject").reset_index(drop=True)


def vec(main, ds, pipe, proto, col):
    d = sel(main, ds, pipe, proto)
    return pd.Series(d[col].values, index=d.subject.values) if len(d) and col in d else pd.Series(dtype=float)


def collect_results(R):
    alpha = CFG.ALPHA
    main = pd.concat([pd.DataFrame(r["main"]) for r in R.values()], ignore_index=True)
    for p in ("std", "mon", "w"):
        if f"{p}_cov" in main:
            main[f"{p}_dev"] = (main[f"{p}_cov"] - (1 - alpha)).abs()
    gam = pd.concat([pd.DataFrame(r["gamma"]) for r in R.values()], ignore_index=True)
    alp = pd.concat([pd.DataFrame(r["alpha"]) for r in R.values()], ignore_index=True)
    fs = pd.concat([pd.DataFrame(r["fs"]) for r in R.values()], ignore_index=True)
    fs["dev"] = (fs["cov"] - (1 - alpha)).abs(); fs["covok"] = (fs["cov"] >= (1 - alpha) - 1e-12).astype(float)
    drift = pd.concat([pd.DataFrame(r["drift"]) for r in R.values()], ignore_index=True)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fs_s = fs.groupby(["dataset", "pipeline", "strategy", "n", "subject"], as_index=False).agg(
            cov=("cov", "mean"), dev=("dev", "mean"), size=("size", "mean"), phi=("phi", "mean"),
            selrisk=("selrisk", "mean"), covok=("covok", "mean"), q_inf=("q_inf", "mean"), n_eval=("n_eval", "mean"))
    return main, gam, alp, fs, fs_s, drift


class StatBook:
    def __init__(self, seed):
        self.rows = []; self.rng = np.random.default_rng(seed)

    def add(self, ds, family, comp, metric, a, b):
        """paired comparison a - b over subjects (pd.Series indexed by subject)."""
        idx = a.index.intersection(b.index)
        x, y = a.loc[idx].values.astype(float), b.loc[idx].values.astype(float)
        ok = np.isfinite(x) & np.isfinite(y); x, y = x[ok], y[ok]
        if len(x) < 3:
            return
        d = x - y; lo, hi = boot_ci(d, self.rng)
        self.rows.append(dict(dataset=ds, family=family, comparison=comp, metric=metric, N=len(x), mean_A=float(x.mean()),
                              mean_B=float(y.mean()), diff=float(d.mean()), ci_lo=lo, ci_hi=hi, p_raw=wilcoxon_p(d)))

    def frame(self):
        df = pd.DataFrame(self.rows)
        if df.empty:
            return df
        df["p_holm"] = np.nan
        for (ds, fam), g in df.groupby(["dataset", "family"]):
            df.loc[g.index, "p_holm"] = holm_adjust(g.p_raw.values)
        df["significant"] = df.p_holm < 0.05
        return df


def run_statistics(main, fs_s, datasets):
    """Holm families are deliberately small and explicit (Holm is applied inside each family, per dataset):
       F1 [WS vs LOSO-x]  primary metrics (acc, ECE, coverage, |cov-nominal|, set size);  F1x = exploratory metrics
       F2 [protocol: calibrator pair] (ECE, Brier, LL);  F3 [CP-variant pair] (|dev|, class gap, set size)
       F4 [pipeline, contrast, metric] over n;  F5 [protocol] selective-risk tests;  F6 [pipeline/protocol] coverage vs nominal."""
    alpha = CFG.ALPHA; nominal = 1 - alpha; B = StatBook(CFG.SEED + 5)
    for ds in datasets:
        for proto in ("LOSO-matched", "LOSO-full"):
            for met in ("acc", "raw_ece", "std_cov", "std_dev", "std_size"):
                B.add(ds, f"F1 WS vs {proto}", f"WS vs {proto}", met, vec(main, ds, "CSP", "WS", met), vec(main, ds, "CSP", proto, met))
            for met in ("f1", "raw_brier", "raw_ll", "std_gap", "mon_gap"):
                B.add(ds, f"F1x exploratory WS vs {proto}", f"WS vs {proto}", met, vec(main, ds, "CSP", "WS", met), vec(main, ds, "CSP", proto, met))
        for proto in ("WS", "LOSO-full"):
            for met in ("ece", "brier", "ll"):
                v = {c: vec(main, ds, "CSP", proto, f"{c}_{met}") for c in ("raw", "platt", "iso")}
                for lab, x, y in (("Platt vs raw", v["platt"], v["raw"]), ("Isotonic vs raw", v["iso"], v["raw"]), ("Isotonic vs Platt", v["iso"], v["platt"])):
                    B.add(ds, f"F2 {proto}: {lab}", lab, met, x, y)
        for met in ("dev", "gap", "size"):
            c = lambda pipe, m: vec(main, ds, pipe, "LOSO-full", f"{m}_{met}")
            for lab, x, y in (("Mondrian vs Standard", c("CSP", "mon"), c("CSP", "std")), ("Cov-weighted vs Standard", c("CSP", "w"), c("CSP", "std")),
                              ("EA+Standard vs CSP+Standard", c("EA-CSP", "std"), c("CSP", "std")), ("Cov-weighted vs Mondrian", c("CSP", "w"), c("CSP", "mon"))):
                B.add(ds, f"F3 {lab}", lab, met, x, y)
        for pipe in sorted(fs_s[fs_s.dataset == ds].pipeline.unique()):
            g = fs_s[(fs_s.dataset == ds) & (fs_s.pipeline == pipe)]
            for n in CFG.FEWSHOT_N:
                if n < 10: continue
                v = lambda strat, m: g[(g.strategy == strat) & (g.n == n)].set_index("subject")[m]
                for met in ("dev", "cov", "size"):
                    for kind, x, y in (("random vs source-control", "random", "src_ctrl_random"), ("chrono vs random", "chrono", "random"), ("chrono vs source-control", "chrono", "src_ctrl_chrono")):
                        B.add(ds, f"F4 [{pipe}] {kind} / {met}", f"{kind} (n={n})", met, v(x, met), v(y, met))
        for proto in ("WS", "LOSO-full"):
            a_ = lambda m: vec(main, ds, "CSP", proto, m)
            B.add(ds, f"F5 ({proto})", "CP-std selective risk vs error (no abstention)", "risk", a_("std_selrisk"), a_("err"))
            B.add(ds, f"F5 ({proto})", "CP-std vs conf-threshold: decisive rate", "phi", a_("std_phi"), a_("thr_phi"))
            B.add(ds, f"F5 ({proto})", "CP-std vs conf-threshold: selective risk", "risk", a_("std_selrisk"), a_("thr_selrisk"))
        for pipe in ("CSP", "EA-CSP", "TS"):
            for proto in ("WS", "LOSO-matched", "LOSO-full"):
                for meth in ("std", "mon", "w"):
                    a_ = vec(main, ds, pipe, proto, f"{meth}_cov")
                    if len(a_) and a_.notna().any():
                        B.add(ds, f"F6 {pipe}/{proto}", f"{pipe}/{proto}/{meth} vs {nominal:.2f}", "cov", a_, pd.Series(nominal, index=a_.index))
    return B.frame()


# =====================================================================================
# 9. DERIVED SUMMARIES AND TABLES
# =====================================================================================
def ms(x, scale=1.0, nd=1):
    x = np.asarray(x, float) * scale; x = x[np.isfinite(x)]
    return "--" if len(x) == 0 else f"{x.mean():.{nd}f} ± {x.std(ddof=1) if len(x) > 1 else 0:.{nd}f}"


def under_cov_rate(cov):
    cov = np.asarray(cov, float); cov = cov[np.isfinite(cov)]
    return float(np.mean(cov < 1 - CFG.ALPHA - CFG.UNDER_COV_MARGIN)) if len(cov) else np.nan


def tex_escape(s):
    s = str(s).replace("±", r"$\pm$")
    for a, b in (("&", r"\&"), ("%", r"\%"), ("_", r"\_"), ("#", r"\#")):
        s = s.replace(a, b)
    return s


def df_to_latex(df, caption, label, colfmt=None):
    cols = list(df.columns); colfmt = colfmt or ("l" * 2 + "c" * (len(cols) - 2) if len(cols) > 2 else "l" * len(cols))
    L = [r"\begin{table}[t]", r"\centering", f"\\caption{{{tex_escape(caption)}}}", f"\\label{{{label}}}", r"\small",
         f"\\begin{{tabular}}{{{colfmt}}}", r"\toprule", " & ".join(r"\textbf{" + tex_escape(c) + "}" for c in cols) + r" \\", r"\midrule"]
    prev = None
    for _, r in df.iterrows():
        if prev is not None and str(r.iloc[0]) != prev:
            L.append(r"\midrule")
        prev = str(r.iloc[0])
        L.append(" & ".join(tex_escape(v) for v in r.values) + r" \\")
    L += [r"\bottomrule", r"\end{tabular}", r"\end{table}"]
    return "\n".join(L)


def latex_table1(df):
    """Exactly the layout of Table I in the paper (multirow per dataset)."""
    L = [r"\begin{table}[t]", r"\centering",
         r"\caption{Within-Subject vs. Calibration-Size-Matched and Full-Calibration Zero-Shot LOSO Classification, Probability Calibration, and Split Conformal Metrics ($\alpha = 0.10$, Mean $\pm$ SD across Subjects).}",
         r"\label{tab:matched_baseline}", r"\begin{tabular}{llcccc}", r"\toprule",
         r"\textbf{Dataset} & \textbf{Protocol} & \textbf{Acc. (\%)} & \textbf{ECE} & \textbf{Cov. (\%)} & \textbf{Set Size} \\", r"\midrule"]
    names = {"WS": "Within-Subj.", "LOSO-matched": "LOSO (size-matched cal.)", "LOSO-full": "LOSO (full cal.)"}
    for i, (dsn, g) in enumerate(df.groupby("Dataset", sort=False)):
        for j, (_, r) in enumerate(g.iterrows()):
            first = f"\\multirow{{3}}{{*}}{{{tex_escape(dsn)}}}" if j == 0 else ""
            L.append(f"{first} & {names[r['ProtocolKey']]} & {tex_escape(r['Acc. (%)'])} & {tex_escape(r['ECE'])} & {tex_escape(r['Cov. (%)'])} & {tex_escape(r['Set Size'])} \\\\")
        L.append(r"\midrule" if i < df.Dataset.nunique() - 1 else r"\bottomrule")
    L += [r"\end{tabular}", r"\end{table}"]
    return "\n".join(L)


def save_table(df, name, tdir, caption=None, tex=True, colfmt=None):
    df.to_csv(os.path.join(tdir, f"{name}.csv"), index=False)
    if tex and caption:
        with open(os.path.join(tdir, f"{name}.tex"), "w", encoding="utf-8") as f:
            f.write(df_to_latex(df, caption, "tab:" + name, colfmt))
    REP.files.append(f"tables/{name}.csv")


def build_tables(main, fs, fs_s, gam, stats, pooled_sel, datasets, tdir):
    alpha = CFG.ALPHA; T = {}
    # ---- Table I: matched baseline
    rows = []
    for ds in datasets:
        for proto in ("WS", "LOSO-matched", "LOSO-full"):
            d = sel(main, ds, "CSP", proto)
            if len(d) == 0: continue
            rows.append({"Dataset": DISP[ds], "Protocol": {"WS": "Within-Subj.", "LOSO-matched": "LOSO (size-matched cal.)", "LOSO-full": "LOSO (full cal.)"}[proto],
                         "ProtocolKey": proto, "Acc. (%)": ms(d.acc, 100), "ECE": ms(d.raw_ece, 1, 3), "Cov. (%)": ms(d.std_cov, 100),
                         "Set Size": ms(d.std_size, 1, 2), "N": len(d)})
    t1 = pd.DataFrame(rows); T["table1_matched_baseline"] = t1
    t1.drop(columns=["ProtocolKey"]).to_csv(os.path.join(tdir, "table1_matched_baseline.csv"), index=False)
    with open(os.path.join(tdir, "table1_matched_baseline.tex"), "w", encoding="utf-8") as f:
        f.write(latex_table1(t1))
    REP.files += ["tables/table1_matched_baseline.csv", "tables/table1_matched_baseline.tex"]
    # ---- Table I-b: extended
    rows = []
    for ds in datasets:
        for proto in ("WS", "LOSO-matched", "LOSO-full"):
            d = sel(main, ds, "CSP", proto)
            if len(d) == 0: continue
            rows.append({"Dataset": DISP[ds], "Protocol": proto, "N": len(d), "Acc. (%)": ms(d.acc, 100), "F1 (%)": ms(d.f1, 100),
                         "Brier": ms(d.raw_brier, 1, 3), "LogLoss": ms(d.raw_ll, 1, 3), "ECE": ms(d.raw_ece, 1, 3),
                         "ECE Platt": ms(d.platt_ece, 1, 3), "ECE Iso": ms(d.iso_ece, 1, 3), "Cov. (%)": ms(d.std_cov, 100),
                         "Cov. gap (%)": ms(d.std_gap, 100), "Set size": ms(d.std_size, 1, 2),
                         "Under-cov. (%)": f"{100 * under_cov_rate(d.std_cov):.0f}", "Mondrian Cov. (%)": ms(d.mon_cov, 100)})
    save_table(pd.DataFrame(rows), "table1b_matched_baseline_extended", tdir, "Extended matched baseline (CSP pipeline).")
    # ---- Table II-a: probability calibration; II-b: CP variants
    rows = []
    for ds in datasets:
        for proto in ("WS", "LOSO-full"):
            d = sel(main, ds, "CSP", proto)
            for lab, c in (("Raw", "raw"), ("Platt", "platt"), ("Isotonic", "iso")):
                if len(d): rows.append({"Dataset": DISP[ds], "Protocol": proto, "Probabilities": lab, "ECE": ms(d[f"{c}_ece"], 1, 3),
                                        "Brier": ms(d[f"{c}_brier"], 1, 3), "LogLoss": ms(d[f"{c}_ll"], 1, 3)})
    save_table(pd.DataFrame(rows), "table2a_probability_calibration", tdir, "Post-hoc probability calibration (CSP pipeline).")
    rows = []
    variants = [("CSP", "std", "Standard CP"), ("CSP", "w", "Covariance-weighted CP"), ("CSP", "mon", "Mondrian CP"),
                ("EA-CSP", "std", "EA + Standard CP"), ("TS", "std", "TS + Standard CP"), ("TS", "mon", "TS + Mondrian CP"), ("TS", "w", "TS + Cov-weighted CP")]
    for ds in datasets:
        for pipe, meth, lab in variants:
            d = sel(main, ds, pipe, "LOSO-full")
            if len(d) == 0 or f"{meth}_cov" not in d: continue
            rows.append({"Dataset": DISP[ds], "Method": lab, "Acc. (%)": ms(d.acc, 100), "Cov. (%)": ms(d[f"{meth}_cov"], 100),
                         "Class gap (%)": ms(d[f"{meth}_gap"], 100), "Set size": ms(d[f"{meth}_size"], 1, 2),
                         "Under-cov. (%)": f"{100 * under_cov_rate(d[f'{meth}_cov']):.0f}"})
    save_table(pd.DataFrame(rows), "table2b_zero_shot_cp", tdir, "Zero-shot conformal prediction under LOSO (alpha=0.10).")
    # ---- Table III: few-shot
    rows = []
    names = {"random": "Random few-shot", "chrono": "Chronological few-shot", "src_ctrl_random": "Source control (random test)", "src_ctrl_chrono": "Source control (chrono test)"}
    for ds in datasets:
        for strat in ("random", "chrono", "src_ctrl_random", "src_ctrl_chrono"):
            for n in CFG.FEWSHOT_N:
                g = fs_s[(fs_s.dataset == ds) & (fs_s.pipeline == "CSP") & (fs_s.strategy == strat) & (fs_s.n == n)]
                if len(g) == 0: continue
                lo, hi = boot_ci(g["cov"].values, np.random.default_rng(1))
                runs = fs[(fs.dataset == ds) & (fs.pipeline == "CSP") & (fs.strategy == strat) & (fs.n == n)]
                rows.append({"Dataset": DISP[ds], "Strategy": names[strat], "n": n, "Cov. (%)": f"{100 * g['cov'].mean():.1f} [{100 * lo:.1f}, {100 * hi:.1f}]",
                             "Runs cov>=1-a (%)": f"{100 * runs.covok.mean():.0f}", "Under-cov. subj. (%)": f"{100 * under_cov_rate(g['cov']):.0f}",
                             "Set size": f"{g['size'].mean():.2f}", "Decisive rate (%)": f"{100 * g.phi.mean():.1f}",
                             "Sel. risk (%)": f"{100 * np.nanmean(g.selrisk):.1f}" if g.selrisk.notna().any() else "--"})
    save_table(pd.DataFrame(rows), "table3_fewshot", tdir, "Few-shot conformal recalibration (CSP pipeline).")
    # ---- Table IV: selective classification
    rows = []
    for ds in datasets:
        for proto in ("LOSO-full", "WS"):
            d = sel(main, ds, "CSP", proto)
            if len(d) == 0: continue
            def r(lab, phi, risk): rows.append({"Dataset": DISP[ds], "Protocol": proto, "Rule": lab, "Decisive rate (%)": ms(phi, 100), "Selective risk (%)": ms(risk, 100)})
            r("No abstention", np.ones(len(d)), d.err)
            r(f"Confidence threshold (max p >= {CFG.THR_BASELINE:.2f})", d.thr_phi, d.thr_selrisk)
            r("CP singleton (Standard)", d.std_phi, d.std_selrisk); r("CP singleton (Mondrian)", d.mon_phi, d.mon_selrisk)
            if "w_phi" in d and d.w_phi.notna().any(): r("CP singleton (Cov-weighted)", d.w_phi, d.w_selrisk)
            rows.append({"Dataset": DISP[ds], "Protocol": proto, "Rule": "AURC (confidence ranking = CP ranking)", "Decisive rate (%)": "--",
                         "Selective risk (%)": f"{ms(d.aurc, 100)}  (oracle {ms(d.aurc_oracle, 100)})"})
    save_table(pd.DataFrame(rows), "table4_selective_classification", tdir, "Selective classification (CSP pipeline).")
    # ---- Table V: BCI illiteracy
    if pooled_sel is not None and len(pooled_sel):
        rows = []
        for ds in datasets:
            g = pooled_sel[(pooled_sel.dataset == ds) & (pooled_sel.pipeline == "CSP")]
            if len(g) == 0 or g.ws_acc.isna().all(): continue
            from scipy.stats import spearmanr
            rho1 = spearmanr(g.ws_acc, g.abstain); rho2 = spearmanr(g.loso_acc, g.abstain)
            for lab, m in (("low (WS acc < %.0f%%)" % (100 * CFG.LOW_PERF_THRESH), g.ws_acc < CFG.LOW_PERF_THRESH), ("high", g.ws_acc >= CFG.LOW_PERF_THRESH)):
                h = g[m]
                if len(h) == 0: continue
                rows.append({"Dataset": DISP[ds], "Group": lab, "N": len(h), "WS acc (%)": ms(h.ws_acc, 100), "LOSO acc (%)": ms(h.loso_acc, 100),
                             "Abstention (%)": ms(h.abstain, 100), "Sel. risk (%)": ms(h.selrisk, 100), "Errors rejected (%)": ms(h.err_rejected, 100),
                             "Correct retained (%)": ms(h.corr_retained, 100), "Spearman(WS acc, abst.)": f"{rho1.statistic:.2f} (p={rho1.pvalue:.3f})",
                             "Spearman(LOSO acc, abst.)": f"{rho2.statistic:.2f} (p={rho2.pvalue:.3f})"})
        save_table(pd.DataFrame(rows), "table5_bci_illiteracy", tdir, "Abstention behaviour for low-performing users.")
    # ---- Table VI: gamma sensitivity
    if len(gam):
        rows = []
        for ds in datasets:
            for pipe in ("CSP",):
                for g_, h in gam[(gam.dataset == ds) & (gam.pipeline == pipe)].groupby("gamma"):
                    rows.append({"Dataset": DISP[ds], "gamma0": g_, "Cov. (%)": ms(h["cov"], 100), "|Cov-0.9| (%)": ms((h["cov"] - (1 - alpha)).abs(), 100),
                                 "Std |Cov-0.9| (%)": ms((h["std_cov"] - (1 - alpha)).abs(), 100), "Set size": ms(h["size"], 1, 2), "ESS fraction": f"{h.ess_frac.mean():.2f}"})
        save_table(pd.DataFrame(rows), "table6_gamma_sensitivity", tdir, "Sensitivity of covariance-weighted CP to the bandwidth.")
    # ---- minimum n
    rows = []
    for ds in datasets:
        for pipe in sorted(fs_s[fs_s.dataset == ds].pipeline.unique()):
            for strat in ("random", "chrono"):
                nmin_mean = nmin_uc = None
                for n in CFG.FEWSHOT_N:
                    if n < 10: continue
                    g = fs_s[(fs_s.dataset == ds) & (fs_s.pipeline == pipe) & (fs_s.strategy == strat) & (fs_s.n == n)]
                    if len(g) == 0: continue
                    if nmin_mean is None and g["cov"].mean() >= 1 - alpha - 1e-12: nmin_mean = n
                    if nmin_uc is None and under_cov_rate(g["cov"]) <= 0.10: nmin_uc = n
                rows.append(dict(dataset=ds, pipeline=pipe, strategy=strat, n_min_mean_cov=nmin_mean, n_min_undercov_le10pct=nmin_uc))
    save_table(pd.DataFrame(rows), "table7_min_n", tdir, tex=False)
    # ---- stats
    if stats is not None and len(stats):
        st = stats.copy()
        for c in ("mean_A", "mean_B", "diff", "ci_lo", "ci_hi"): st[c] = st[c].map(lambda v: f"{v:.4f}")
        for c in ("p_raw", "p_holm"): st[c] = st[c].map(lambda v: "--" if not np.isfinite(v) else f"{v:.4f}")
        stats.to_csv(os.path.join(tdir, "stats_all_tests.csv"), index=False); REP.files.append("tables/stats_all_tests.csv")
        key = stats[stats.family.str.startswith(("F1", "F3", "F5")) & stats.metric.isin(["acc", "raw_ece", "std_cov", "std_dev", "std_gap", "dev", "gap", "size", "risk", "phi"])]
        k2 = key[["dataset", "family", "comparison", "metric", "N", "mean_A", "mean_B", "diff", "p_holm"]].copy()
        for c in ("mean_A", "mean_B", "diff"): k2[c] = k2[c].map(lambda v: f"{v:.3f}")
        k2["p_holm"] = k2["p_holm"].map(lambda v: "--" if not np.isfinite(v) else f"{v:.3f}")
        k2["dataset"] = k2["dataset"].map(DISP)
        save_table(k2, "table8_key_tests", tdir, "Key subject-level paired Wilcoxon tests (Holm-adjusted p).", colfmt="lllcccccc")
    return T


def selective_subject_table(R, main, datasets):
    """Per-subject abstention diagnostics for the BCI-illiteracy analysis (needs trial-level arrays)."""
    rows = []
    for ds in datasets:
        if ds not in R: continue
        ws_acc = vec(main, ds, "CSP", "WS", "acc")
        for pipe in ("CSP",):
            pl = R[ds]["pooled"].get((pipe, "LOSO-full"), {})
            for s, v in pl.items():
                y, p, S = v["y"], v["outs"]["raw"], v["outs"]["set_std"]
                wrong = (p >= 0.5).astype(int) != y; abst = S.sum(1) != 1; dec = ~abst
                rows.append(dict(dataset=ds, pipeline=pipe, subject=s, ws_acc=float(ws_acc.get(s, np.nan)), loso_acc=float(1 - wrong.mean()),
                                 abstain=float(abst.mean()), selrisk=float(wrong[dec].mean()) if dec.any() else np.nan,
                                 err_rejected=float((wrong & abst).sum() / wrong.sum()) if wrong.any() else np.nan,
                                 corr_retained=float((~wrong & dec).sum() / (~wrong).sum()) if (~wrong).any() else np.nan))
    return pd.DataFrame(rows)


def rc_matrix(R_ds, pipe, proto, grid):
    pl = R_ds["pooled"].get((pipe, proto), {})
    if not pl: return None
    out = []
    for s in sorted(pl):
        y, p = pl[s]["y"], pl[s]["outs"]["raw"]; cov, risk = risk_coverage(y, p)
        k = np.clip(np.ceil(grid * len(y)).astype(int) - 1, 0, len(y) - 1); out.append(risk[k])
    return np.array(out)


# =====================================================================================
# 10. FIGURES  (IEEE-sized, colour-blind-safe Okabe-Ito palette; PNG + vector PDF)
# =====================================================================================
import matplotlib
try:
    get_ipython(); IN_NOTEBOOK = True          # noqa
except NameError:
    IN_NOTEBOOK = False
    matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

COL = dict(blue="#0072B2", orange="#E69F00", green="#009E73", red="#D55E00", purple="#CC79A7", sky="#56B4E9", yellow="#F0E442", black="#222222", grey="#8c8c8c")
PROTO_COL = {"WS": COL["blue"], "LOSO-matched": COL["orange"], "LOSO-full": COL["green"]}
PROTO_LAB = {"WS": "Within-subject", "LOSO-matched": "LOSO (size-matched cal.)", "LOSO-full": "LOSO (full cal.)"}


def set_style():
    plt.rcParams.update({
        "font.size": 8, "axes.titlesize": 9, "axes.labelsize": 8, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5,
        "legend.fontsize": 7, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.25,
        "grid.linewidth": 0.5, "figure.dpi": 110, "savefig.dpi": CFG.DPI, "savefig.bbox": "tight", "pdf.fonttype": 42,
        "ps.fonttype": 42, "axes.axisbelow": True, "legend.frameon": False, "axes.titleweight": "bold"})


def save_fig(fig, name, fdir):
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(fdir, f"{name}.{ext}"))
        REP.files.append(f"figures/{name}.{ext}")
    if CFG.SHOW_FIGS and IN_NOTEBOOK:
        plt.show()
    plt.close(fig)


def grid_fig(nrows, datasets, row_h=2.1, w_per=2.4, sharey=False):
    D = len(datasets); W = max(3.6, w_per * D + 0.35)
    fig, axes = plt.subplots(nrows, D, figsize=(W, row_h * nrows + 0.3), squeeze=False, sharey=sharey, constrained_layout=True)
    for j, ds in enumerate(datasets):
        axes[0, j].set_title(DISP.get(ds, ds))
    return fig, axes


def letter(ax, s):
    ax.text(-0.02, 1.02, s, transform=ax.transAxes, fontsize=9, fontweight="bold", va="bottom", ha="right")


def ci_mean(x, B=1500):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    if len(x) == 0: return np.nan, np.nan, np.nan
    lo, hi = boot_ci(x, np.random.default_rng(0), B); return float(x.mean()), lo, hi


def draw_box(ax, data, pos, color, width=0.6, alpha=0.55, dots=True, mean=True):
    for d, p in zip(data, pos):
        d = np.asarray(d, float); d = d[np.isfinite(d)]
        if len(d) == 0: continue
        bp = ax.boxplot([d], positions=[p], widths=width, patch_artist=True, showfliers=False, medianprops=dict(color="k", lw=1.0),
                        whiskerprops=dict(lw=0.7), capprops=dict(lw=0.7), boxprops=dict(lw=0.7))
        bp["boxes"][0].set_facecolor(color); bp["boxes"][0].set_alpha(alpha)
        if dots and len(d) <= 80:
            ax.scatter(p + np.random.default_rng(int(p * 100) % 1000).uniform(-width / 3, width / 3, len(d)), d, s=5, color=color, alpha=0.75, lw=0, zorder=3)
        if mean: ax.scatter([p], [d.mean()], marker="D", s=13, color="k", zorder=5)


def spearman_txt(x, y):
    from scipy.stats import spearmanr
    x, y = np.asarray(x, float), np.asarray(y, float); ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 4 or np.ptp(x[ok]) == 0 or np.ptp(y[ok]) == 0: return "ρ = n/a"
    r = spearmanr(x[ok], y[ok]); return f"ρ = {r.statistic:.2f} (p={r.pvalue:.3f})"


def wilson(k, n, z=1.96):
    p = k / n; den = 1 + z ** 2 / n; c = (p + z ** 2 / (2 * n)) / den; h = z * np.sqrt(p * (1 - p) / n + z ** 2 / (4 * n ** 2)) / den
    return c - h, c + h


# ---------------------------------------------------------------------- Fig 0 overview
def fig_overview(C, name="fig00_subject_accuracy"):
    fig, ax = grid_fig(1, C.datasets, row_h=2.4)
    for j, ds in enumerate(C.datasets):
        a = ax[0, j]; w = sel(C.main, ds, "CSP", "WS"); l = sel(C.main, ds, "CSP", "LOSO-full")
        if len(w) == 0 or len(l) == 0: continue
        o = np.argsort(w.acc.values); x = np.arange(len(w))
        a.scatter(x, w.acc.values[o] * 100, color=COL["blue"], s=12, label="Within-subject", zorder=3)
        a.scatter(x, l.acc.values[o] * 100, color=COL["orange"], s=12, marker="s", label="LOSO", zorder=3)
        for i in x: a.plot([i, i], [w.acc.values[o][i] * 100, l.acc.values[o][i] * 100], color=COL["grey"], lw=0.6, zorder=1)
        a.axhline(50, color="k", lw=0.6, ls=":"); a.axhline(70, color=COL["red"], lw=0.8, ls="--")
        a.set_xlabel("Subjects (sorted by within-subject accuracy)"); a.set_ylim(35, 102)
        if j == 0: a.set_ylabel("Accuracy (%)"); a.legend(loc="lower right")
        a.text(0.02, 0.04, "70 % = BCI-illiteracy line", color=COL["red"], transform=a.transAxes, fontsize=6.5)
    fig.suptitle("Per-subject decoding accuracy (CSP + L2 logistic regression)", y=1.02, fontsize=9, fontweight="bold")
    save_fig(fig, name, C.fdir)


# ---------------------------------------------------------------------- Fig 1 paired slopes
def fig_paired_slopes(C, name="fig01_within_vs_loso_paired"):
    protos = ["WS", "LOSO-matched", "LOSO-full"]; mets = [("std_cov", "Coverage", 1.0), ("acc", "Accuracy", 1.0), ("raw_ece", "ECE (raw)", 1.0)]
    fig, ax = grid_fig(3, C.datasets, row_h=2.1)
    for j, ds in enumerate(C.datasets):
        for i, (m, lab, _) in enumerate(mets):
            a = ax[i, j]; Y = []
            for p in protos:
                Y.append(vec(C.main, ds, "CSP", p, m))
            idx = Y[0].index
            for p in protos[1:]: idx = idx.intersection(Y[protos.index(p)].index)
            M = np.stack([y.loc[idx].values for y in Y], 1)
            for r in M: a.plot(range(3), r, color=COL["grey"], lw=0.6, alpha=0.55, zorder=1)
            for k, p in enumerate(protos):
                a.scatter(np.full(len(M), k), M[:, k], s=7, color=PROTO_COL[p], zorder=3, lw=0)
                mu, lo, hi = ci_mean(M[:, k]); a.errorbar([k], [mu], yerr=[[mu - lo], [hi - mu]], fmt="D", color="k", ms=4, capsize=2, lw=1, zorder=5)
            if m == "std_cov": a.axhline(1 - CFG.ALPHA, color=COL["red"], ls="--", lw=0.9); a.set_ylim(0.45, 1.03)
            if m == "acc": a.axhline(0.5, color="k", ls=":", lw=0.6)
            a.set_xticks(range(3)); a.set_xticklabels(["WS", "LOSO\nmatched", "LOSO\nfull"] if i == 2 else [""] * 3)
            if j == 0: a.set_ylabel(lab)
            letter(a, "abc"[i] if j == 0 else "")
    fig.suptitle("Within-subject vs. LOSO on the same subjects (lines = subjects; diamond = mean, 95 % bootstrap CI; dashed = nominal 90 %)", y=1.01, fontsize=8)
    save_fig(fig, name, C.fdir)


# ---------------------------------------------------------------------- Fig 2 coverage by method
METHODS = [("WS (std)", "CSP", "WS", "std", COL["blue"]), ("LOSO std", "CSP", "LOSO-full", "std", COL["green"]),
           ("LOSO Mondrian", "CSP", "LOSO-full", "mon", COL["orange"]), ("LOSO Cov-W", "CSP", "LOSO-full", "w", COL["purple"]),
           ("EA + std", "EA-CSP", "LOSO-full", "std", COL["sky"]), ("TS + std", "TS", "LOSO-full", "std", COL["red"])]


def fig_methods(C, name="fig02_zero_shot_cp_methods"):
    rows = [("cov", "Marginal coverage"), ("size", "Mean set size"), ("gap", "Class-cond. coverage gap")]
    fig, ax = grid_fig(3, C.datasets, row_h=2.15)
    for j, ds in enumerate(C.datasets):
        for i, (m, lab) in enumerate(rows):
            a = ax[i, j]; ticks, labs = [], []
            for k, (nm, pipe, proto, meth, col) in enumerate(METHODS):
                d = sel(C.main, ds, pipe, proto)
                if len(d) == 0 or f"{meth}_{m}" not in d or d[f"{meth}_{m}"].isna().all(): continue
                draw_box(a, [d[f"{meth}_{m}"].values], [k], col)
                if m == "cov":
                    a.text(k, 1.075, f"{100 * under_cov_rate(d[f'{meth}_cov']):.0f}%", ha="center", fontsize=6.3, color=COL["red"])
                ticks.append(k); labs.append(nm)
            if m == "cov": a.axhline(1 - CFG.ALPHA, color=COL["red"], ls="--", lw=0.9); a.set_ylim(0.45, 1.11)
            if m == "size": a.axhline(1, color="k", ls=":", lw=0.6)
            a.set_xticks(ticks); a.set_xticklabels(labs if i == 2 else [""] * len(ticks), rotation=40, ha="right")
            if j == 0: a.set_ylabel(lab)
    fig.text(0.5, -0.02, "Boxes: subjects (dots), diamond: mean. Red % above the boxes: share of subjects with coverage < 85 %.", ha="center", fontsize=6.5)
    save_fig(fig, name, C.fdir)


# ---------------------------------------------------------------------- Fig 3 reliability diagrams
def reliability_curve(y, p, nb=10):
    b = np.minimum((p * nb).astype(int), nb - 1); xs, ys, ns = [], [], []
    for k in range(nb):
        m = b == k
        if m.sum() >= 8: xs.append(p[m].mean()); ys.append(y[m].mean()); ns.append(m.sum())
    return np.array(xs), np.array(ys), np.array(ns)


def fig_reliability(C, name="fig03_reliability_diagrams"):
    fig, ax = grid_fig(2, C.datasets, row_h=2.3)
    for j, ds in enumerate(C.datasets):
        for i, proto in enumerate(("WS", "LOSO-full")):
            a = ax[i, j]; pl = C.R[ds]["pooled"].get(("CSP", proto))
            if not pl: continue
            y = np.concatenate([v["y"] for v in pl.values()])
            a.plot([0, 1], [0, 1], color="k", lw=0.7, ls="--")
            for key, lab, col, mk in (("raw", "Raw", COL["blue"], "o"), ("platt", "Platt", COL["orange"], "s"), ("iso", "Isotonic", COL["green"], "^")):
                p = np.concatenate([v["outs"][key] for v in pl.values()]); xs, ys, ns = reliability_curve(y, p)
                a.plot(xs, ys, marker=mk, ms=3.5, lw=1.1, color=col, label=f"{lab} (ECE={ece_score(y, p):.3f})")
            a.set_xlim(0, 1); a.set_ylim(0, 1); a.set_aspect("equal")
            a.set_xlabel("Predicted P(class 1)"); a.legend(loc="upper left", fontsize=6)
            if j == 0: a.set_ylabel(f"{PROTO_LAB[proto]}\nobserved frequency")
    save_fig(fig, name, C.fdir)


# ---------------------------------------------------------------------- Fig 4 calibration metrics
def fig_calibration_bars(C, name="fig04_calibration_metrics"):
    mets = [("ece", "ECE"), ("brier", "Brier score"), ("ll", "Log-loss")]
    fig, ax = grid_fig(3, C.datasets, row_h=1.9)
    for j, ds in enumerate(C.datasets):
        for i, (m, lab) in enumerate(mets):
            a = ax[i, j]
            for k, (c, cl) in enumerate((("raw", "Raw"), ("platt", "Platt"), ("iso", "Isotonic"))):
                for q, proto in enumerate(("WS", "LOSO-full")):
                    d = sel(C.main, ds, "CSP", proto)
                    if len(d) == 0: continue
                    mu, lo, hi = ci_mean(d[f"{c}_{m}"].values); x = k + (q - 0.5) * 0.38
                    a.bar(x, mu, width=0.36, color=PROTO_COL[proto], alpha=0.85, label=PROTO_LAB[proto] if (k == 0) else None)
                    a.errorbar([x], [mu], yerr=[[mu - lo], [hi - mu]], color="k", capsize=2, lw=0.8)
            a.set_xticks(range(3)); a.set_xticklabels(["Raw", "Platt", "Isotonic"] if i == 2 else [""] * 3)
            if j == 0: a.set_ylabel(lab)
            if i == 0 and j == 0: a.legend(loc="upper left", fontsize=6)
    save_fig(fig, name, C.fdir)


# ---------------------------------------------------------------------- Fig 5 CP validity across alpha
def fig_validity(C, name="fig05_coverage_vs_nominal"):
    fig, ax = grid_fig(2, C.datasets, row_h=2.3)
    A = C.alp
    for j, ds in enumerate(C.datasets):
        for i, met in enumerate(("cov", "size")):
            a = ax[i, j]
            if met == "cov": a.plot([0.5, 1], [0.5, 1], color="k", lw=0.7, ls="--", label="ideal")
            for proto, meth, ls in (("WS", "std", "-"), ("LOSO-matched", "std", "-"), ("LOSO-full", "std", "-"), ("LOSO-full", "mon", ":"), ("LOSO-full", "w", "-.")):
                g = A[(A.dataset == ds) & (A.pipeline == "CSP") & (A.protocol == proto)]
                col = f"{meth}_{met}"
                if len(g) == 0 or col not in g or g[col].isna().all(): continue
                xs, mu, lo, hi = [], [], [], []
                for alp, h in g.groupby("alpha"):
                    m_, l_, u_ = ci_mean(h[col].values, 400); xs.append(1 - alp); mu.append(m_); lo.append(l_); hi.append(u_)
                o = np.argsort(xs); xs, mu, lo, hi = (np.array(v)[o] for v in (xs, mu, lo, hi))
                lab = PROTO_LAB[proto] + ("" if meth == "std" else f" [{'Mondrian' if meth == 'mon' else 'Cov-W'}]")
                a.plot(xs, mu, ls=ls, color=PROTO_COL[proto], lw=1.2, label=lab, marker="o" if ls == "-" else None, ms=2.5)
                if meth == "std": a.fill_between(xs, lo, hi, color=PROTO_COL[proto], alpha=0.15, lw=0)
            a.set_xlabel("Nominal coverage 1 - α"); 
            if j == 0: a.set_ylabel("Empirical coverage" if met == "cov" else "Mean set size")
            if i == 0 and j == 0: a.legend(loc="upper left", fontsize=5.8)
            if met == "cov": a.set_xlim(0.48, 1.0); a.set_ylim(0.45, 1.02)
    save_fig(fig, name, C.fdir)


# ---------------------------------------------------------------------- Fig 6 class-conditional coverage
def fig_class_cond(C, name="fig06_class_conditional_coverage"):
    fig, ax = grid_fig(1, C.datasets, row_h=2.7)
    for j, ds in enumerate(C.datasets):
        a = ax[0, j]; d = sel(C.main, ds, "CSP", "LOSO-full")
        if len(d) == 0: continue
        a.scatter(d.std_cov0, d.std_cov1, s=14, color=COL["green"], label="Standard CP", zorder=3, lw=0)
        a.scatter(d.mon_cov0, d.mon_cov1, s=16, marker="^", color=COL["orange"], label="Mondrian CP", zorder=3, lw=0)
        for r in d.itertuples(): a.plot([r.std_cov0, r.mon_cov0], [r.std_cov1, r.mon_cov1], color=COL["grey"], lw=0.4, zorder=1)
        a.axvline(1 - CFG.ALPHA, color=COL["red"], ls="--", lw=0.8); a.axhline(1 - CFG.ALPHA, color=COL["red"], ls="--", lw=0.8)
        a.plot([0, 1.02], [0, 1.02], color="k", lw=0.5, ls=":"); a.set_xlim(0.3, 1.02); a.set_ylim(0.3, 1.02); a.set_aspect("equal")
        a.set_xlabel("Coverage on class 0"); 
        if j == 0: a.set_ylabel("Coverage on class 1"); a.legend(loc="lower left")
        a.text(0.97, 0.05, f"gap std {100 * d.std_gap.mean():.1f}%\ngap Mondrian {100 * d.mon_gap.mean():.1f}%", transform=a.transAxes, ha="right", fontsize=6.5)
    save_fig(fig, name, C.fdir)


# ---------------------------------------------------------------------- Fig 7 covariance-weighting diagnostics
def fig_weighting(C, name="fig07_covariance_weighting"):
    fig, ax = grid_fig(3, C.datasets, row_h=2.1)
    for j, ds in enumerate(C.datasets):
        D = C.R[ds]["D"]; o = np.argsort(D.mean(1)); a = ax[0, j]
        im = a.imshow(D[np.ix_(o, o)], cmap="viridis_r", aspect="equal"); a.grid(False)
        a.set_xlabel("Subjects (sorted by mean distance)"); a.set_xticks([]); a.set_yticks([])
        if j == 0: a.set_ylabel("Subjects")
        cb = fig.colorbar(im, ax=a, fraction=0.046, pad=0.03); cb.ax.tick_params(labelsize=6); cb.set_label("Riemannian dist.", fontsize=6)
        g = C.gam[(C.gam.dataset == ds) & (C.gam.pipeline == "CSP")]
        a = ax[1, j]
        if len(g):
            xs, mu, lo, hi = [], [], [], []
            for gg, h in g.groupby("gamma"):
                m_, l_, u_ = ci_mean((h["cov"] - (1 - CFG.ALPHA)).abs().values, 400); xs.append(gg); mu.append(m_); lo.append(l_); hi.append(u_)
            a.errorbar(xs, mu, yerr=[np.array(mu) - lo, np.array(hi) - mu], color=COL["purple"], marker="o", ms=3, capsize=2, label="Cov-weighted")
            a.axhline((g.drop_duplicates("subject").std_cov - (1 - CFG.ALPHA)).abs().mean(), color=COL["green"], ls="--", label="Standard")
            a.axhline((g.drop_duplicates("subject").mon_cov - (1 - CFG.ALPHA)).abs().mean(), color=COL["orange"], ls=":", label="Mondrian")
            a.set_xscale("log", base=2); a.set_xlabel("γ₀ (bandwidth multiplier)")
            if j == 0: a.set_ylabel("|coverage − 0.90|"); a.legend(fontsize=6)
            a = ax[2, j]
            a.plot(sorted(g.gamma.unique()), [g[g.gamma == gg].ess_frac.mean() for gg in sorted(g.gamma.unique())], color=COL["purple"], marker="o", ms=3)
            a.set_xscale("log", base=2); a.set_ylim(0, 1.02); a.set_xlabel("γ₀")
            if j == 0: a.set_ylabel("Effective share of\nsource subjects")
    save_fig(fig, name, C.fdir)


# ---------------------------------------------------------------------- Fig 8 few-shot recovery (paper Fig. 1)
FS_STRAT = [("random", "Random few-shot (target)", COL["blue"]), ("src_ctrl_random", "Source subsample control", COL["grey"]), ("chrono", "Chronological few-shot", COL["orange"])]


def fig_fewshot(C, pipe="CSP", name="fig08_fewshot_recovery"):
    fig, ax = grid_fig(2, C.datasets, row_h=2.5)
    ns = CFG.FEWSHOT_N
    for j, ds in enumerate(C.datasets):
        for i, met in enumerate(("cov", "size")):
            a = ax[i, j]
            for k, (st, lab, col) in enumerate(FS_STRAT):
                data, pos = [], []
                for q, n in enumerate(ns):
                    g = C.fs[(C.fs.dataset == ds) & (C.fs.pipeline == pipe) & (C.fs.strategy == st) & (C.fs.n == n)]
                    if len(g): data.append(g[met].values); pos.append(q * 4 + k)
                draw_box(a, data, pos, col, width=0.8, dots=False)
            a.set_xticks([q * 4 + 1 for q in range(len(ns))]); a.set_xticklabels([str(n) for n in ns])
            if met == "cov":
                a.axhline(1 - CFG.ALPHA, color=COL["red"], ls="--", lw=0.9); a.set_ylim(0.45, 1.03)
                z = sel(C.main, ds, pipe, "LOSO-full")
                if len(z): a.axhline(z.std_cov.mean(), color=COL["green"], ls=":", lw=1.1)
            else:
                z = sel(C.main, ds, pipe, "LOSO-full")
                if len(z): a.axhline(z.std_size.mean(), color=COL["green"], ls=":", lw=1.1)
                a.set_xlabel("Number of labelled calibration trials n")
            if j == 0: a.set_ylabel("Empirical coverage" if met == "cov" else "Mean set size")
    h = [Line2D([0], [0], color=c, lw=6, alpha=0.6) for _, _, c in FS_STRAT] + [Line2D([0], [0], color=COL["green"], ls=":"), Line2D([0], [0], color=COL["red"], ls="--")]
    fig.legend(h, [l for _, l, _ in FS_STRAT] + ["zero-shot LOSO (mean)", "nominal 90 %"], loc="lower center", ncol=5, bbox_to_anchor=(0.5, -0.07), fontsize=6.5)
    save_fig(fig, name, C.fdir)


def fig_fewshot_rates(C, pipe="CSP", name="fig08b_fewshot_validity_rates"):
    fig, ax = grid_fig(2, C.datasets, row_h=2.0)
    for j, ds in enumerate(C.datasets):
        for st, lab, col in FS_STRAT:
            xs, r1, r2 = [], [], []
            for n in CFG.FEWSHOT_N:
                g = C.fs[(C.fs.dataset == ds) & (C.fs.pipeline == pipe) & (C.fs.strategy == st) & (C.fs.n == n)]
                gs = C.fs_s[(C.fs_s.dataset == ds) & (C.fs_s.pipeline == pipe) & (C.fs_s.strategy == st) & (C.fs_s.n == n)]
                if len(g): xs.append(n); r1.append(100 * g.covok.mean()); r2.append(100 * under_cov_rate(gs["cov"]))
            ax[0, j].plot(xs, r1, marker="o", ms=3, color=col, label=lab); ax[1, j].plot(xs, r2, marker="o", ms=3, color=col)
        ax[0, j].set_ylim(-3, 103); ax[1, j].set_ylim(-3, 103)
        for i in (0, 1): ax[i, j].set_xscale("log", base=2); ax[i, j].set_xticks(CFG.FEWSHOT_N); ax[i, j].set_xticklabels(CFG.FEWSHOT_N)
        ax[1, j].set_xlabel("n labelled trials")
        if j == 0:
            ax[0, j].set_ylabel("Runs with coverage ≥ 1-α (%)"); ax[1, j].set_ylabel("Subjects with coverage\n< 1-α-0.05 (%)"); ax[0, j].legend(fontsize=5.8)
    save_fig(fig, name, C.fdir)


# ---------------------------------------------------------------------- Fig 9 temporal drift
def fig_drift(C, name="fig09_temporal_drift"):
    fig, ax = grid_fig(3, C.datasets, row_h=2.0)
    for j, ds in enumerate(C.datasets):
        g = C.drift[(C.drift.dataset == ds) & (C.drift.pipeline == "CSP")]
        for i, (met, lab) in enumerate((("acc", "Accuracy"), ("cov", "Coverage (zero-shot CP)"))):
            a = ax[i, j]
            if len(g):
                xs, mu, lo, hi = [], [], [], []
                for b, h in g.groupby("block"):
                    m_, l_, u_ = ci_mean(h[met].values, 500); xs.append(b + 1); mu.append(m_); lo.append(l_); hi.append(u_)
                a.errorbar(xs, mu, yerr=[np.array(mu) - lo, np.array(hi) - mu], color=COL["green"], marker="o", ms=3.5, capsize=2)
                if met == "cov": a.axhline(1 - CFG.ALPHA, color=COL["red"], ls="--", lw=0.9)
                a.set_xticks(xs)
            if j == 0: a.set_ylabel(lab)
            a.set_xlabel("Chronological block of the target session" if i == 1 else "")
        a = ax[2, j]; xs, mu, lo, hi = [], [], [], []
        for n in CFG.FEWSHOT_N:
            if n < 10: continue
            gs = C.fs_s[(C.fs_s.dataset == ds) & (C.fs_s.pipeline == "CSP") & (C.fs_s.n == n)]
            r = gs[gs.strategy == "random"].set_index("subject")["cov"]; c = gs[gs.strategy == "chrono"].set_index("subject")["cov"]
            idx = r.index.intersection(c.index)
            if len(idx) < 3: continue
            m_, l_, u_ = ci_mean((c.loc[idx] - r.loc[idx]).values, 500); xs.append(n); mu.append(m_); lo.append(l_); hi.append(u_)
        if xs:
            a.errorbar(xs, mu, yerr=[np.array(mu) - lo, np.array(hi) - mu], color=COL["orange"], marker="o", ms=3.5, capsize=2)
            a.axhline(0, color="k", lw=0.7); a.set_xscale("log", base=2); a.set_xticks(xs); a.set_xticklabels(xs)
        a.set_xlabel("n labelled trials")
        if j == 0: a.set_ylabel("Coverage: chrono − random")
    save_fig(fig, name, C.fdir)


# ---------------------------------------------------------------------- Fig 10 risk-coverage (paper Fig. 2)
def fig_risk_coverage(C, name="fig10_risk_coverage"):
    fig, ax = grid_fig(1, C.datasets, row_h=2.9)
    grid = np.linspace(0.05, 1.0, 96)
    for j, ds in enumerate(C.datasets):
        a = ax[0, j]
        for proto, ls in (("LOSO-full", "-"), ("WS", "--")):
            M = rc_matrix(C.R[ds], "CSP", proto, grid)
            if M is None: continue
            mu = M.mean(0); lo, hi = np.percentile(M, [10, 90], axis=0)
            a.plot(grid, mu * 100, ls=ls, color=PROTO_COL[proto], lw=1.5, label=f"{PROTO_LAB[proto]} (AURC {100 * sel(C.main, ds, 'CSP', proto).aurc.mean():.1f}%)")
            if proto == "LOSO-full": a.fill_between(grid, lo * 100, hi * 100, color=PROTO_COL[proto], alpha=0.15, lw=0)
        d = sel(C.main, ds, "CSP", "LOSO-full")
        if len(d):
            a.axhline(d.err.mean() * 100, color=COL["grey"], ls=":", lw=0.9, label="No abstention")
            ora = []
            for s, v in C.R[ds]["pooled"].get(("CSP", "LOSO-full"), {}).items():
                n = len(v["y"]); k = np.arange(1, n + 1); ne = np.sum((v["outs"]["raw"] >= 0.5).astype(int) != v["y"])
                r = np.maximum(0, k - (n - ne)) / k; ora.append(r[np.clip(np.ceil(grid * n).astype(int) - 1, 0, n - 1)])
            if ora: a.plot(grid, np.mean(ora, 0) * 100, color="k", lw=0.8, ls="-.", label="Oracle ranking")
            for meth, lab, mk, col in (("std", "CP Standard", "o", COL["green"]), ("mon", "CP Mondrian", "^", COL["orange"]), ("w", "CP Cov-W", "s", COL["purple"]), ("thr", f"Conf ≥ {CFG.THR_BASELINE:.2f}", "D", COL["red"])):
                if f"{meth}_phi" in d and d[f"{meth}_phi"].notna().any():
                    a.errorbar(d[f"{meth}_phi"].mean(), np.nanmean(d[f"{meth}_selrisk"]) * 100, xerr=d[f"{meth}_phi"].std() / np.sqrt(len(d)),
                               yerr=np.nanstd(d[f"{meth}_selrisk"]) * 100 / np.sqrt(len(d)), fmt=mk, color=col, ms=6, capsize=2, label=lab, zorder=6, mec="k", mew=0.5)
            g = C.alp[(C.alp.dataset == ds) & (C.alp.pipeline == "CSP") & (C.alp.protocol == "LOSO-full")]
            if len(g):
                pa = g.groupby("alpha")[["std_phi", "std_selrisk"]].mean().sort_index()
                a.plot(pa.std_phi, pa.std_selrisk * 100, color=COL["green"], lw=0.6, marker=".", ms=3, alpha=0.8, zorder=4)
        a.set_xlabel("Coverage (decisive fraction)"); a.set_xlim(0, 1.02)
        if j == 0: a.set_ylabel("Selective risk (%)")
        a.legend(loc="upper left", fontsize=5.4, frameon=True, framealpha=0.85, edgecolor="none")
    save_fig(fig, name, C.fdir)


# ---------------------------------------------------------------------- Fig 11 selective: subject level (paper Fig. 3)
def fig_selective_subjects(C, name="fig11_selective_subject_level"):
    D = len(C.datasets); fig, axes = plt.subplots(D, 3, figsize=(7.16, 2.2 * D + 0.2), squeeze=False)
    for i, ds in enumerate(C.datasets):
        d = sel(C.main, ds, "CSP", "LOSO-full"); st = C.sel_tab[(C.sel_tab.dataset == ds) & (C.sel_tab.pipeline == "CSP")] if len(C.sel_tab) else pd.DataFrame()
        a = axes[i, 0]
        if len(d):
            for r in d.itertuples():
                up = (r.std_selrisk is not None) and np.isfinite(r.std_selrisk) and (r.std_selrisk > r.err)
                a.plot([0, 1], [r.err * 100, r.std_selrisk * 100 if np.isfinite(r.std_selrisk) else np.nan], color=COL["red"] if up else COL["green"], lw=0.8, alpha=0.7, marker="o", ms=2.5)
            a.set_xticks([0, 1]); a.set_xticklabels(["No abstention\n(error)", "CP singleton\n(selective risk)"]); a.set_xlim(-0.3, 1.3)
            a.set_ylabel(f"{DISP[ds]}\nrisk (%)")
        if i == 0: a.set_title("Risk reduction per subject")
        a = axes[i, 1]
        if len(st):
            a.scatter(st.ws_acc * 100, st.abstain * 100, s=14, color=COL["blue"], lw=0); a.axvline(CFG.LOW_PERF_THRESH * 100, color=COL["red"], ls="--", lw=0.8)
            a.text(0.03, 0.95, spearman_txt(st.ws_acc, st.abstain), transform=a.transAxes, va="top", fontsize=6.5)
            a.set_xlabel("Within-subject accuracy (%)"); a.set_ylabel("Abstention rate (%)")
        if i == 0: a.set_title("Who gets abstained on?")
        a = axes[i, 2]
        if len(st) and st.ws_acc.notna().any():
            lo_m, hi_m = st.ws_acc < CFG.LOW_PERF_THRESH, st.ws_acc >= CFG.LOW_PERF_THRESH
            cols = [("abstain", "Abstain"), ("selrisk", "Sel. risk"), ("err_rejected", "Errors\nrejected"), ("corr_retained", "Correct\nretained")]
            for k, (c, lab) in enumerate(cols):
                for q, (m_, col, gl) in enumerate(((lo_m, COL["red"], "low"), (hi_m, COL["blue"], "high"))):
                    if m_.sum() == 0: continue
                    mu, l_, u_ = ci_mean(st.loc[m_, c].values * 100, 400); x = k + (q - 0.5) * 0.38
                    a.bar(x, mu, width=0.36, color=col, alpha=0.85, label=f"{gl} (n={int(m_.sum())})" if k == 0 else None)
                    if np.isfinite(l_): a.errorbar([x], [mu], yerr=[[mu - l_], [u_ - mu]], color="k", capsize=1.5, lw=0.7)
            a.set_xticks(range(4)); a.set_xticklabels([c[1] for c in cols], fontsize=6); a.set_ylabel("%"); a.legend(fontsize=6)
        if i == 0: a.set_title("Low vs. high performers")
    fig.tight_layout()
    save_fig(fig, name, C.fdir)


# ---------------------------------------------------------------------- Fig 12 forest plot
def fig_forest(C, name="fig12_forest_coverage"):
    items = [("WS", "CSP", "WS", "std"), ("LOSO matched", "CSP", "LOSO-matched", "std"), ("LOSO std", "CSP", "LOSO-full", "std"),
             ("LOSO Mondrian", "CSP", "LOSO-full", "mon"), ("LOSO Cov-W", "CSP", "LOSO-full", "w"), ("EA + std", "EA-CSP", "LOSO-full", "std"),
             ("TS + std", "TS", "LOSO-full", "std"), ("TS Mondrian", "TS", "LOSO-full", "mon")]
    fig, a = plt.subplots(figsize=(4.6, 0.19 * len(items) * len(C.datasets) + 1.3)); y = 0; ytk, ylab = [], []
    for ds in C.datasets:
        for lab, pipe, proto, meth in items:
            d = sel(C.main, ds, pipe, proto)
            if len(d) == 0 or f"{meth}_cov" not in d or d[f"{meth}_cov"].isna().all(): continue
            mu, lo, hi = ci_mean(d[f"{meth}_cov"].values, 1500)
            col = COL["blue"] if proto == "WS" else COL["green"]
            a.errorbar([mu], [y], xerr=[[mu - lo], [hi - mu]], fmt="o", color=col, ms=4, capsize=2)
            a.scatter(d[f"{meth}_cov"].values, y + np.random.default_rng(int(y * 10)).uniform(-0.25, 0.25, len(d)), s=3, color=COL["grey"], alpha=0.5, lw=0, zorder=1)
            ytk.append(y); ylab.append(lab); y += 1
        a.text(0.405, y - len(items) / 2 - 0.5, DISP[ds], rotation=90, va="center", fontweight="bold", fontsize=7.5)
        a.axhline(y - 0.5, color="k", lw=0.5); y += 0.6
    a.axvline(1 - CFG.ALPHA, color=COL["red"], ls="--", lw=0.9)
    a.set_yticks(ytk); a.set_yticklabels(ylab); a.invert_yaxis(); a.set_xlabel("Mean empirical coverage (95 % bootstrap CI; grey dots = subjects)"); a.set_xlim(0.4, 1.02)
    a.grid(axis="y", alpha=0)
    save_fig(fig, name, C.fdir)


# ---------------------------------------------------------------------- Fig 13 per-subject caterpillar
def fig_caterpillar(C, name="fig13_per_subject_coverage"):
    fig, ax = grid_fig(1, C.datasets, row_h=2.9)
    for j, ds in enumerate(C.datasets):
        a = ax[0, j]; d = sel(C.main, ds, "CSP", "LOSO-full"); w = sel(C.main, ds, "CSP", "WS")
        if len(d) == 0: continue
        o = np.argsort(d.std_cov.values); x = np.arange(len(d))
        for k, i in enumerate(o):
            lo, hi = wilson(d.std_cov.values[i] * d.n_test.values[i], d.n_test.values[i]); a.plot([k, k], [lo, hi], color=COL["grey"], lw=0.8)
        a.scatter(x, d.std_cov.values[o], s=11, color=COL["green"], zorder=3, label="LOSO std", lw=0)
        if len(w) == len(d): a.scatter(x, w.std_cov.values[o], s=11, facecolors="none", edgecolors=COL["blue"], zorder=4, label="Within-subject", lw=0.9)
        a.axhline(1 - CFG.ALPHA, color=COL["red"], ls="--", lw=0.9); a.axhspan(0.3, 1 - CFG.ALPHA - CFG.UNDER_COV_MARGIN, color=COL["red"], alpha=0.06)
        a.set_ylim(0.4, 1.03); a.set_xlabel("Subjects (sorted by LOSO coverage)")
        if j == 0: a.set_ylabel("Coverage (Wilson 95 % CI over trials)"); a.legend(loc="lower right", fontsize=6)
    save_fig(fig, name, C.fdir)


# ---------------------------------------------------------------------- Fig 14 coverage / size / ECE vs accuracy
def fig_acc_relations(C, name="fig14_reliability_vs_accuracy"):
    mets = [("std_cov", "Coverage"), ("std_size", "Set size"), ("raw_ece", "ECE")]
    fig, ax = grid_fig(3, C.datasets, row_h=2.0)
    for j, ds in enumerate(C.datasets):
        d = sel(C.main, ds, "CSP", "LOSO-full")
        for i, (m, lab) in enumerate(mets):
            a = ax[i, j]
            if len(d) == 0: continue
            a.scatter(d.acc * 100, d[m], s=12, color=COL["green"], lw=0)
            if len(d) > 3 and np.ptp(d.acc.values) > 0:
                k = np.polyfit(d.acc * 100, d[m], 1); xx = np.linspace(d.acc.min() * 100, d.acc.max() * 100, 20); a.plot(xx, np.polyval(k, xx), color="k", lw=0.8)
            if m == "std_cov": a.axhline(1 - CFG.ALPHA, color=COL["red"], ls="--", lw=0.8)
            a.text(0.03, 0.95, spearman_txt(d.acc, d[m]), transform=a.transAxes, va="top", fontsize=6.5)
            if j == 0: a.set_ylabel(lab)
            if i == 2: a.set_xlabel("LOSO accuracy (%)")
    save_fig(fig, name, C.fdir)


def make_all_figures(C):
    set_style()
    for fn in (fig_overview, fig_paired_slopes, fig_methods, fig_reliability, fig_calibration_bars, fig_validity, fig_class_cond,
               fig_weighting, fig_fewshot, fig_fewshot_rates, fig_drift, fig_risk_coverage, fig_selective_subjects, fig_forest,
               fig_caterpillar, fig_acc_relations):
        with REP.stage(f"figure {fn.__name__}"):
            fn(C)


# =====================================================================================
# 11. SELF-TESTS, SANITY CHECKS, KEY FINDINGS, FEEDBACK REPORT
# =====================================================================================
def self_tests():
    rng = np.random.default_rng(0)
    s = rng.random(9); REP.check("conformal_q: n=9, alpha=.1 -> max score", conformal_q(s, 0.1) == s.max())
    REP.check("conformal_q: n=5 -> +inf (vacuous)", np.isinf(conformal_q(rng.random(5), 0.1)))
    s = rng.random(10); REP.check("conformal_q: n=10 -> max", conformal_q(s, 0.1) == s.max())
    s = rng.random(40); REP.check("conformal_q: n=40 -> 37th smallest score", conformal_q(s, 0.1) == np.sort(s)[36])
    s = rng.random(20); REP.check("conformal_q: n=20 -> 19th smallest score", conformal_q(s, 0.1) == np.sort(s)[18])
    s = rng.random(200)
    REP.check("weighted quantile with equal weights == split CP", abs(weighted_conformal_q(s, np.ones(200), 1.0, 0.1) - conformal_q(s, 0.1)) < 1e-12)
    A = np.eye(4) * 3; REP.check("riemann_mean of identical SPD matrices", np.allclose(riemann_mean(np.stack([A, A, A])), A))
    X = rng.normal(size=(30, 5, 50)); Cv = trace_normalize(X @ X.transpose(0, 2, 1) / 50, 1e-3); M = riemann_mean(Cv)
    REP.check("tangent vectors have ~zero mean at the Riemannian mean", np.abs(tangent_features(Cv, powm_spd(M, -0.5)).mean(0)).max() < 1e-4)
    REP.check("riemann_dist(A,A)=0 and symmetric", riemann_dist(Cv[0], Cv[0]) < 1e-6 and abs(riemann_dist(Cv[0], Cv[1]) - riemann_dist(Cv[1], Cv[0])) < 1e-8)
    p = rng.random(4000); conf = np.maximum(p, 1 - p)
    for q in (0.3, 0.7):
        S = make_sets(p, q, q); tau_ok = (S.sum(1) == 1) == ((conf >= 1 - q) if q < 0.5 else (conf > q))
        REP.check(f"singleton set <=> confidence threshold (q={q})", tau_ok.all())
    y = rng.integers(0, 2, 500); pp = np.clip(0.5 + 0.4 * (2 * y - 1) * rng.random(500), 0.01, 0.99)
    REP.check("ECE/Brier/logloss are finite and in range", 0 <= ece_score(y, pp) <= 1 and 0 <= brier_score(y, pp) <= 1 and log_loss_score(y, pp) > 0)
    # CSP on a toy problem: filters should separate classes
    C0 = np.diag([1, 5, 2, 2.0, 3, 1]); C1 = np.diag([5, 1, 2, 2.0, 3, 1]); W = csp_filters(C0 / np.trace(C0), C1 / np.trace(C1), 1)
    REP.check("CSP returns 2 filters for n_pairs=1", W.shape == (6, 2))


def sanity_checks(C):
    alpha = CFG.ALPHA
    for ds in C.datasets:
        w = sel(C.main, ds, "CSP", "WS"); l = sel(C.main, ds, "CSP", "LOSO-full")
        if len(w): REP.check(f"{ds}: within-subject mean coverage >= {1 - alpha - 0.04:.2f} (exchangeable regime)", w.std_cov.mean() >= 1 - alpha - 0.04, f"{w.std_cov.mean():.3f}")
        if len(l):
            REP.check(f"{ds}: LOSO mean accuracy > 0.5", l.acc.mean() > 0.5, f"{l.acc.mean():.3f}")
            REP.check(f"{ds}: no NaN in LOSO key metrics", not l[["acc", "raw_ece", "std_cov", "std_size"]].isna().any().any())
        g = C.fs[(C.fs.dataset == ds) & (C.fs.pipeline == "CSP") & (C.fs.strategy == "random") & (C.fs.n == 5)]
        if len(g): REP.check(f"{ds}: n=5 gives vacuous sets (cov=1, size=2)", bool((g["cov"] == 1).all() and (g["size"] == 2).all()))
        pl = C.R[ds]["pooled"].get(("CSP", "LOSO-full"), {})
        if len(l) and pl:
            bad = []
            for r in l.itertuples():
                v = pl[r.subject]; q = r.q_std
                if not np.isfinite(q): continue
                conf = np.maximum(v["outs"]["raw"], 1 - v["outs"]["raw"]); single = v["outs"]["set_std"].sum(1) == 1
                bad.append(np.mean(single != ((conf >= 1 - q) if q < 0.5 else (conf > q))))
            if bad: REP.check(f"{ds}: LOSO singleton rule == confidence threshold on real predictions", max(bad) < 0.01, f"max mismatch {max(bad):.4f}")


def fmt_p(p):
    return "n/a" if p is None or not np.isfinite(p) else ("<0.001" if p < 0.001 else f"{p:.3f}")


def key_findings(C, stats):
    alpha = CFG.ALPHA; nom = 1 - alpha; J = {}; md = []

    def pget(ds, fam, comp, met):
        if stats is None or len(stats) == 0: return None
        g = stats[(stats.dataset == ds) & stats.family.str.startswith(fam) & (stats.comparison == comp) & (stats.metric == met)]
        return float(g.p_holm.iloc[0]) if len(g) else None

    md += ["# Auto-generated key findings (numbers for the paper's \\todo{} blocks)", "",
           f"Nominal level 1-α = {nom:.2f}.  All values are subject-level means (± SD unless stated). p-values are Holm-adjusted two-sided Wilcoxon signed-rank tests across subjects, per dataset, within small pre-defined families (see stats_all_tests.csv, column `family`).",
           "These are *descriptions of the numbers*, not interpretations: check them against the figures before writing the Discussion.", ""]
    for ds in C.datasets:
        w, lm, lf = (sel(C.main, ds, "CSP", p) for p in ("WS", "LOSO-matched", "LOSO-full"))
        if len(lf) == 0: continue
        j = J[ds] = dict(N=int(len(lf)))
        md += [f"## {DISP[ds]}  (N = {len(lf)} subjects)", ""]
        # ---- A. matched baseline
        if len(w):
            for k, d in (("ws", w), ("matched", lm), ("full", lf)):
                j[f"acc_{k}"], j[f"ece_{k}"], j[f"cov_{k}"], j[f"size_{k}"] = float(d.acc.mean()), float(d.raw_ece.mean()), float(d.std_cov.mean()), float(d.std_size.mean())
                j[f"undercov_{k}"] = under_cov_rate(d.std_cov)
            md += ["**A. Matched within-subject vs LOSO**",
                   f"- Accuracy {100 * j['acc_ws']:.1f}% (WS) → {100 * j['acc_full']:.1f}% (LOSO); ECE {j['ece_ws']:.3f} → {j['ece_full']:.3f} (p_acc={fmt_p(pget(ds, 'F1', 'WS vs LOSO-full', 'acc'))}, p_ECE={fmt_p(pget(ds, 'F1', 'WS vs LOSO-full', 'raw_ece'))}).",
                   f"- Coverage at α={alpha}: WS {100 * j['cov_ws']:.1f}%, LOSO size-matched {100 * j['cov_matched']:.1f}%, LOSO full {100 * j['cov_full']:.1f}% "
                   f"(p WS vs matched = {fmt_p(pget(ds, 'F1', 'WS vs LOSO-matched', 'std_cov'))}).",
                   f"- Average set size: {j['size_ws']:.2f} (WS) vs {j['size_matched']:.2f} (matched) vs {j['size_full']:.2f} (full). "
                   f"Under-coverage rate (<{100 * (nom - CFG.UNDER_COV_MARGIN):.0f}%): WS {100 * j['undercov_ws']:.0f}%, matched {100 * j['undercov_matched']:.0f}%, full {100 * j['undercov_full']:.0f}% of subjects.", ""]
        # ---- B. calibration + zero-shot CP
        j["cal"] = {c: dict(ece=float(lf[f"{c}_ece"].mean()), brier=float(lf[f"{c}_brier"].mean()), ll=float(lf[f"{c}_ll"].mean())) for c in ("raw", "platt", "iso")}
        md += ["**B. Probability calibration (LOSO, CSP)**",
               "- " + "; ".join(f"{lab}: ECE {j['cal'][c]['ece']:.3f}, Brier {j['cal'][c]['brier']:.3f}, LL {j['cal'][c]['ll']:.3f}" for c, lab in (("raw", "Raw"), ("platt", "Platt"), ("iso", "Isotonic"))) + ".",
               f"- Platt vs raw ECE p={fmt_p(pget(ds, 'F2 LOSO-full', 'Platt vs raw', 'ece'))}; Isotonic vs raw ECE p={fmt_p(pget(ds, 'F2 LOSO-full', 'Isotonic vs raw', 'ece'))}.", "",
               "**C. Zero-shot conformal variants (LOSO-full)**"]
        j["zs"] = {}
        for lab, pipe, meth in (("Standard", "CSP", "std"), ("Mondrian", "CSP", "mon"), ("Cov-weighted", "CSP", "w"), ("EA+Standard", "EA-CSP", "std"), ("TS+Standard", "TS", "std")):
            d = sel(C.main, ds, pipe, "LOSO-full")
            if len(d) and f"{meth}_cov" in d and d[f"{meth}_cov"].notna().any():
                j["zs"][lab] = dict(cov=float(d[f"{meth}_cov"].mean()), gap=float(d[f"{meth}_gap"].mean()), size=float(d[f"{meth}_size"].mean()), undercov=under_cov_rate(d[f"{meth}_cov"]))
                z = j["zs"][lab]; md.append(f"- {lab}: coverage {100 * z['cov']:.1f}%, class gap {100 * z['gap']:.1f}%, set size {z['size']:.2f}, under-coverage {100 * z['undercov']:.0f}% of subjects.")
        md += [f"- |coverage−{nom:.2f}| vs Standard: Mondrian p={fmt_p(pget(ds, 'F3', 'Mondrian vs Standard', 'dev'))}, Cov-weighted p={fmt_p(pget(ds, 'F3', 'Cov-weighted vs Standard', 'dev'))}, EA p={fmt_p(pget(ds, 'F3', 'EA+Standard vs CSP+Standard', 'dev'))}; "
               f"class-gap: Mondrian p={fmt_p(pget(ds, 'F3', 'Mondrian vs Standard', 'gap'))}.", ""]
        # ---- D. few-shot
        md += ["**D. Few-shot recovery (CSP)**"]; j["fs"] = {}
        for st in ("random", "chrono", "src_ctrl_random"):
            parts = []
            for n in CFG.FEWSHOT_N:
                g = C.fs_s[(C.fs_s.dataset == ds) & (C.fs_s.pipeline == "CSP") & (C.fs_s.strategy == st) & (C.fs_s.n == n)]
                if len(g):
                    j["fs"][f"{st}_{n}"] = dict(cov=float(g["cov"].mean()), size=float(g["size"].mean()), undercov=under_cov_rate(g["cov"]))
                    parts.append(f"n={n}: {100 * g['cov'].mean():.1f}% (size {g['size'].mean():.2f})")
            md.append(f"- {st}: " + "; ".join(parts))
        nm = pd.read_csv(os.path.join(C.tdir, "table7_min_n.csv")) if os.path.exists(os.path.join(C.tdir, "table7_min_n.csv")) else pd.DataFrame()
        if len(nm):
            r = nm[(nm.dataset == ds) & (nm.pipeline == "CSP")]
            for q in r.itertuples():
                j[f"n_min_{q.strategy}"] = dict(mean_cov=None if pd.isna(q.n_min_mean_cov) else int(q.n_min_mean_cov), undercov_le10=None if pd.isna(q.n_min_undercov_le10pct) else int(q.n_min_undercov_le10pct))
                nn = lambda v: "not reached within the tested budgets" if pd.isna(v) else str(int(v))
                md.append(f"- minimum n (≥10) with mean coverage ≥ {nom:.2f} [{q.strategy}]: {nn(q.n_min_mean_cov)}; with ≤10% under-covered subjects: {nn(q.n_min_undercov_le10pct)}")
        for n in (20, 40):
            md.append(f"- chrono − random coverage at n={n}: p={fmt_p(pget(ds, 'F4 few-shot [CSP]', f'chrono vs random (n={n})', 'cov'))}; random vs source-control |dev| p={fmt_p(pget(ds, 'F4 few-shot [CSP]', f'random vs source-control (n={n})', 'dev'))}")
        md.append("")
        # ---- E. selective
        j["sel"] = dict(err=float(lf.err.mean()), std_phi=float(lf.std_phi.mean()), std_selrisk=float(np.nanmean(lf.std_selrisk)), thr_phi=float(lf.thr_phi.mean()),
                        thr_selrisk=float(np.nanmean(lf.thr_selrisk)), aurc=float(lf.aurc.mean()), aurc_oracle=float(lf.aurc_oracle.mean()))
        s_ = j["sel"]; rel = 100 * (s_["err"] - s_["std_selrisk"]) / s_["err"] if s_["err"] > 0 else np.nan; j["sel"]["rel_risk_reduction_pct"] = float(rel)
        md += ["**E. Selective classification (LOSO, CSP)**",
               f"- Error without abstention {100 * s_['err']:.1f}% → selective risk {100 * s_['std_selrisk']:.1f}% (relative reduction {rel:.0f}%) at decisive rate {100 * s_['std_phi']:.1f}% (p={fmt_p(pget(ds, 'F5 (LOSO-full)', 'CP-std selective risk vs error (no abstention)', 'risk'))}).",
               f"- Plain confidence threshold (max p ≥ {CFG.THR_BASELINE:.2f}): decisive {100 * s_['thr_phi']:.1f}%, risk {100 * s_['thr_selrisk']:.1f}%. AURC {100 * s_['aurc']:.1f}% (oracle {100 * s_['aurc_oracle']:.1f}%).", ""]
        st = C.sel_tab[(C.sel_tab.dataset == ds)] if len(C.sel_tab) else pd.DataFrame()
        if len(st) and st.ws_acc.notna().any():
            from scipy.stats import spearmanr
            r_ = spearmanr(st.ws_acc, st.abstain); j["illiteracy"] = dict(rho=float(r_.statistic), p=float(r_.pvalue), n_low=int((st.ws_acc < CFG.LOW_PERF_THRESH).sum()))
            md += [f"- Spearman(WS accuracy, abstention rate) = {r_.statistic:.2f} (p={fmt_p(r_.pvalue)}); {j['illiteracy']['n_low']} subject(s) below {100 * CFG.LOW_PERF_THRESH:.0f}% WS accuracy.", ""]
    # ---- abstract helper sentence
    md += ["## Draft sentence for the Abstract (edit freely)", ""]
    parts = []
    for ds in C.datasets:
        j = J.get(ds)
        if j and "cov_ws" in j:
            parts.append(f"on {DISP[ds]} the empirical coverage fell from {100 * j['cov_ws']:.1f}% (within-subject) to {100 * j['cov_matched']:.1f}% (size-matched LOSO) at a nominal {100 * nom:.0f}%, "
                         f"with {100 * j['undercov_full']:.0f}% of held-out subjects under-covered")
    md.append("; ".join(parts) + ".")
    with open(os.path.join(C.pdir, "key_findings.md"), "w", encoding="utf-8") as f: f.write("\n".join(md))
    with open(os.path.join(C.pdir, "paper_numbers.json"), "w", encoding="utf-8") as f: json.dump(J, f, indent=2, default=lambda o: None if (isinstance(o, float) and not np.isfinite(o)) else (float(o) if isinstance(o, np.floating) else str(o)))
    REP.files += ["paper/key_findings.md", "paper/paper_numbers.json"]
    REP.section("Key findings (auto)", "\n".join(md))
    return J


def versions_text():
    out = [f"python {sys.version.split()[0]} on {platform.platform()}"]
    for m in ("numpy", "scipy", "sklearn", "pandas", "matplotlib", "mne", "moabb"):
        try:
            mod = __import__(m); out.append(f"{m} {getattr(mod, '__version__', '?')}")
        except Exception:
            out.append(f"{m} NOT INSTALLED")
    return ", ".join(out)


def write_feedback(out_dir, fatal=None):
    L = ["# FEEDBACK REPORT  (send this whole file back)", "",
         f"- generated: {datetime.datetime.now().isoformat(timespec='seconds')}   total runtime: {(time.time() - REP.t0) / 60:.1f} min",
         f"- mode: **{CFG.MODE}**   datasets: {CFG.DATASETS}", f"- environment: {versions_text()}",
         f"- colab: {in_colab()}   cpu count: {os.cpu_count()}", ""]
    if fatal: L += ["## FATAL ERROR", "```", fatal, "```", ""]
    L += ["## 1. Stage summary", "| stage | status | seconds |", "|---|---|---|"] + [f"| {s['name']} | {s['status']} | {s['secs']:.1f} |" for s in REP.stages]
    n_fail = sum(1 for s in REP.stages if s["status"] != "OK")
    L += ["", f"**{n_fail} failed stage(s), {len(REP.errors)} error(s), {len(REP.warnings)} warning(s)**", ""]
    L += ["## 2. Automatic checks", "| check | result | detail |", "|---|---|---|"] + [f"| {n} | {'PASS' if ok else '**FAIL**'} | {d} |" for n, ok, d in REP.checks]
    L += ["", "## 3. Errors (with tracebacks)"]
    for st, msg, tb in REP.errors: L += [f"### {st}", f"`{msg}`", "```", tb.strip()[-3500:], "```"]
    if not REP.errors: L.append("none")
    L += ["", "## 4. Warnings"] + ([f"- {w}" for w in REP.warnings[:80]] or ["none"])
    L += ["", "## 5. Data summaries and results"]
    for k, v in REP.sections.items(): L += [f"### {k}", "```", v.strip()[:6000], "```"]
    L += ["", "## 6. Configuration", "```", json.dumps(vars(CFG), indent=1, default=str), "```"]
    files = sorted(set(REP.files))
    L += ["", f"## 7. Output files ({len(files)})", ", ".join(files)[:4000], "", "## 8. Last 60 log lines", "```"] + REP.lines[-60:] + ["```"]
    path = os.path.join(out_dir, "FEEDBACK_send_me.md")
    with open(path, "w", encoding="utf-8") as f: f.write("\n".join(L))
    return path


def make_zip(out_dir):
    zp = os.path.join(out_dir, "results_bundle.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for root, _, fs in os.walk(out_dir):
            if os.path.basename(root) == "cache" or "cache" in root.split(os.sep)[len(out_dir.split(os.sep)):]: continue
            for f in fs:
                if f == "results_bundle.zip": continue
                full = os.path.join(root, f); z.write(full, os.path.relpath(full, out_dir))
    return zp


# =====================================================================================
# 12. MAIN
# =====================================================================================
def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default=None); ap.add_argument("--out", default=None); ap.add_argument("--no-drive", action="store_true")
    ap.add_argument("--force", action="store_true"); ap.add_argument("--datasets", default=None)
    args, _ = ap.parse_known_args(argv)
    apply_mode(args.mode or CFG.MODE)
    if args.datasets: CFG.DATASETS = args.datasets.split(",")
    if args.force: CFG.FORCE_RECOMPUTE = True
    if args.no_drive or CFG.MODE == "smoke": CFG.USE_DRIVE = False
    warnings.filterwarnings("ignore"); os.environ["PYTHONWARNINGS"] = "ignore"
    root = os.getcwd()
    if in_colab():
        root = "/content"
        if CFG.USE_DRIVE:
            if os.path.isdir("/content/drive/MyDrive"):
                root = "/content/drive/MyDrive"                      # already mounted in a notebook cell
            else:
                try:
                    from google.colab import drive; drive.mount("/content/drive"); root = "/content/drive/MyDrive"
                except Exception as e:
                    print(f"Drive not mounted ({type(e).__name__}); outputs go to /content (lost if the runtime resets). "
                          f"Tip: run  from google.colab import drive; drive.mount('/content/drive')  in a cell first.")
    out_dir = args.out or (CFG.OUT_DIR if os.path.isabs(CFG.OUT_DIR) else os.path.join(root, CFG.OUT_DIR + ("_smoke" if CFG.MODE == "smoke" else "")))
    dirs = {k: os.path.join(out_dir, k) for k in ("figures", "tables", "data", "paper", "cache", "logs")}
    for d in dirs.values(): os.makedirs(d, exist_ok=True)
    REP.open(os.path.join(dirs["logs"], "run.log")); REP.log(f"OUTPUT DIRECTORY: {out_dir}")
    fatal = None
    try:
        with REP.stage("install / import packages"):
            ensure_packages(need_moabb=CFG.MODE != "smoke")
            try:
                import mne, logging; mne.set_log_level("ERROR"); logging.getLogger("moabb").setLevel(logging.ERROR)
            except Exception: pass
        REP.log(versions_text())
        with REP.stage("self tests"): self_tests()
        R = OrderedDict()
        for name in CFG.DATASETS:
            with REP.stage(f"DATASET {name}"):
                R[name] = process_dataset(name, dirs["cache"])
        if not R: raise RuntimeError("no dataset could be processed - see errors above")
        datasets = list(R.keys())
        with REP.stage("collect results + statistics"):
            main_df, gam, alp, fs, fs_s, drift = collect_results(R)
            stats = run_statistics(main_df, fs_s, datasets)
            sel_tab = selective_subject_table(R, main_df, datasets)
            main_df.to_csv(os.path.join(dirs["data"], "per_subject_results.csv"), index=False)
            gam.to_csv(os.path.join(dirs["data"], "gamma_sweep.csv"), index=False); alp.to_csv(os.path.join(dirs["data"], "alpha_sweep.csv"), index=False)
            fs.to_csv(os.path.join(dirs["data"], "fewshot_per_run.csv"), index=False); fs_s.to_csv(os.path.join(dirs["data"], "fewshot_per_subject.csv"), index=False)
            drift.to_csv(os.path.join(dirs["data"], "temporal_drift.csv"), index=False); sel_tab.to_csv(os.path.join(dirs["data"], "selective_per_subject.csv"), index=False)
            pd.concat([r["info"].assign(dataset=k) for k, r in R.items()]).to_csv(os.path.join(dirs["data"], "subject_info.csv"), index=False)
            REP.files += [f"data/{f}" for f in os.listdir(dirs["data"])]
        C = SimpleNamespace(R=R, main=main_df, gam=gam, alp=alp, fs=fs, fs_s=fs_s, drift=drift, stats=stats, sel_tab=sel_tab,
                            datasets=datasets, fdir=dirs["figures"], tdir=dirs["tables"], pdir=dirs["paper"])
        with REP.stage("tables"):
            build_tables(main_df, fs, fs_s, gam, stats, sel_tab, datasets, dirs["tables"])
            for tn in ("table1_matched_baseline", "table2a_probability_calibration", "table2b_zero_shot_cp", "table4_selective_classification", "table5_bci_illiteracy", "table7_min_n"):
                pth = os.path.join(dirs["tables"], tn + ".csv")
                if os.path.exists(pth): REP.section(f"{tn}", pd.read_csv(pth).to_string(index=False, max_colwidth=40))
            if stats is not None and len(stats):
                REP.section("Significant Holm-adjusted tests (first 40)", stats[stats.significant].head(40)[["dataset", "family", "comparison", "metric", "diff", "p_holm"]].to_string(index=False))
        with REP.stage("sanity checks"): sanity_checks(C)
        with REP.stage("key findings"): key_findings(C, stats)
        make_all_figures(C)
        REP.section("Main numbers (LOSO-full, CSP) per dataset", "\n".join(
            f"{ds}: " + ", ".join(f"{c}={sel(main_df, ds, 'CSP', 'LOSO-full')[c].mean():.3f}" for c in ("acc", "raw_ece", "std_cov", "mon_cov", "w_cov", "std_size", "std_phi", "std_selrisk") if c in main_df)
            for ds in datasets))
    except Exception as e:
        fatal = "".join(traceback.format_exception(type(e), e, e.__traceback__)); REP.error("FATAL", e)
    finally:
        try:
            fb = write_feedback(out_dir, fatal); zp = make_zip(out_dir)
            REP.log(f"FEEDBACK FILE : {fb}"); REP.log(f"RESULT BUNDLE : {zp}")
            if in_colab():
                try:
                    from google.colab import files; files.download(fb)
                except Exception: pass
        except Exception as e2:
            print("could not write feedback:", e2)
    return out_dir


if __name__ == "__main__":
    main()
