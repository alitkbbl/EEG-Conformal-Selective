#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
make_for_journal.py  -  builds the journal-focused deliverables from the SAVED results of the full run.
No models are re-fitted, MOABB is not needed.  Reads  <...>/bci_cp_results/{data,tables,figures,paper,cache}
and writes a NEW folder  <...>/for_journal/{figures,tables,supplementary}  +  for_journal.zip

Colab (one cell):
    from google.colab import drive; drive.mount('/content/drive')
    %run make_for_journal.py            # or:  !python make_for_journal.py
Options:  --src PATH_TO_bci_cp_results   --out PATH_TO_for_journal   --no-download
"""
import os, sys, glob, json, math, pickle, shutil, zipfile, argparse, warnings, datetime, traceback
import numpy as np
import pandas as pd
import matplotlib
try:
    get_ipython(); IN_NB = True            # noqa
except NameError:
    IN_NB = False; matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ------------------------------------------------------------------ settings
ALPHA, MARGIN = 0.10, 0.05                 # must match the full run (nominal 90 %, under-coverage < 85 %)
NOM, UC_THR = 1 - ALPHA, 1 - ALPHA - MARGIN
N_MAIN = [10, 20, 40, 80]                  # n = 5 is degenerate at alpha = 0.10 (k = 6 > 5) -> supplementary only
N_BOOT, DPI = 5000, 300
ORDER = ["BNCI2014_002", "BNCI2014_001", "Cho2017"]
DISP = {"BNCI2014_002": "BNCI2014-002", "BNCI2014_001": "BNCI2014-001", "Cho2017": "Cho2017"}
COL = dict(blue="#0072B2", orange="#E69F00", green="#009E73", red="#D55E00", purple="#CC79A7", sky="#56B4E9", grey="#8c8c8c", black="#222222")
DS_COL = [COL["blue"], COL["orange"], COL["green"], COL["purple"], COL["sky"]]
warnings.filterwarnings("ignore")
LOG, BUILT = [], []
CHRONO_BAD = set()          # datasets whose stored trial order is NOT chronological (detected automatically, see detect_chrono_invalid)
CHRONO_KINDS = ("chrono", "src_ctrl_chrono")


def log(msg, lvl="INFO"):
    line = f"[{lvl}] {msg}"; LOG.append(line); print(line, flush=True)


# ------------------------------------------------------------------ small stats helpers
def boot_ci(x, B=N_BOOT, seed=0):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    if len(x) < 2: return np.nan, np.nan
    v = x[np.random.default_rng(seed).integers(0, len(x), (B, len(x)))].mean(1)
    lo, hi = np.percentile(v, [2.5, 97.5]); return float(lo), float(hi)


def mean_ci(x, B=2000):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return (np.nan, np.nan, np.nan) if len(x) == 0 else (float(x.mean()), *boot_ci(x, B))


def wilcoxon_p(d):
    from scipy.stats import wilcoxon
    d = np.asarray(d, float); d = d[np.isfinite(d)]
    if len(d) < 5 or np.allclose(d, 0): return np.nan
    try: return float(wilcoxon(d, zero_method="wilcox", alternative="two-sided").pvalue)
    except Exception: return np.nan


def holm(p):
    p = np.asarray(p, float); adj = np.full(len(p), np.nan); ok = np.flatnonzero(np.isfinite(p)); run = 0.0
    for r, i in enumerate(ok[np.argsort(p[ok])]):
        run = max(run, (len(ok) - r) * p[i]); adj[i] = min(1.0, run)
    return adj


def under(cov):
    cov = np.asarray(cov, float); cov = cov[np.isfinite(cov)]
    return float(np.mean(cov < UC_THR)) if len(cov) else np.nan


def per_run_uc(fsr, ds, pipe, st, n):
    """% of SINGLE runs (subject x seed; chronological protocols have one run per subject) with coverage < 85 %,
    95 % cluster-bootstrap CI over subjects, number of runs.  Fair comparison between multi-seed and single-run protocols."""
    g = fsr[(fsr.dataset == ds) & (fsr.pipeline == pipe) & (fsr.strategy == st) & (fsr.n == n)]
    if len(g) == 0: return np.nan, np.nan, np.nan, 0
    u = (g["cov"] < UC_THR).astype(float)
    per_sub = u.groupby(g["subject"]).mean().values * 100
    _, lo, hi = mean_ci(per_sub, 1500)
    return float(100 * u.mean()), lo, hi, int(len(g))


def ms(x, scale=1.0, nd=1):
    x = np.asarray(x, float) * scale; x = x[np.isfinite(x)]
    return "--" if len(x) == 0 else f"{x.mean():.{nd}f} ± {(x.std(ddof=1) if len(x) > 1 else 0):.{nd}f}"


def fp(p):
    return "n/a" if p is None or not np.isfinite(p) else ("<0.001" if p < 0.001 else f"{p:.3f}")


def pct(x, nd=1):
    return "n/a" if x is None or not np.isfinite(x) else f"{100 * x:.{nd}f}%"


def chg(a, b, fmt, tol=0.5):
    """direction-aware phrase for a -> b (percentage points); never says 'from x to x'."""
    return f"remained at {fmt(b)}" if abs(b - a) < tol else f"{'rose' if b > a else 'fell'} from {fmt(a)} to {fmt(b)}"


def sel(main, ds, pipe, proto):
    d = main[(main.dataset == ds) & (main.pipeline == pipe) & (main.protocol == proto)]
    return d.sort_values("subject").reset_index(drop=True)


def vec(main, ds, pipe, proto, col):
    d = sel(main, ds, pipe, proto)
    return pd.Series(d[col].values, index=d.subject.values) if len(d) and col in d else pd.Series(dtype=float)


# ------------------------------------------------------------------ latex helpers
def tex_esc(s):
    s = str(s).replace("±", r"$\pm$")
    for a, b in (("&", r"\&"), ("%", r"\%"), ("_", r"\_"), ("#", r"\#")): s = s.replace(a, b)
    s = s.replace("max p ≥ 0.90", r"$\max_y \hat{p}_y \ge 0.90$")          # after escaping, so the underscore survives
    for a, b in (("≥", r"$\ge$"), ("≤", r"$\le$"), ("→", r"$\to$"), ("−", "-"), ("α", r"$\alpha$"), ("Δ", r"$\Delta$")): s = s.replace(a, b)
    return s.replace("|Cov-0.90|", r"$|\mathrm{Cov}-0.90|$")


def tex_table(path, header_rows, body, colfmt, caption, label, wide=False, small=r"\small", tabcolsep="3.5pt"):
    env = "table*" if wide else "table"
    L = [f"\\begin{{{env}}}[t]", r"\centering", f"\\caption{{{caption}}}", f"\\label{{{label}}}", small, f"\\setlength{{\\tabcolsep}}{{{tabcolsep}}}",
         f"\\begin{{tabular}}{{{colfmt}}}", r"\toprule"] + header_rows + [r"\midrule"] + body + [r"\bottomrule", r"\end{tabular}", f"\\end{{{env}}}"]
    with open(path, "w", encoding="utf-8") as f: f.write("\n".join(L))


# ------------------------------------------------------------------ figure style
def set_style():
    plt.rcParams.update({"font.size": 8, "axes.titlesize": 9, "axes.labelsize": 8, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5,
                         "legend.fontsize": 7, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.25,
                         "grid.linewidth": 0.5, "figure.dpi": 110, "savefig.dpi": DPI, "savefig.bbox": "tight", "pdf.fonttype": 42,
                         "ps.fonttype": 42, "axes.axisbelow": True, "legend.frameon": False, "axes.titleweight": "bold"})


def save_fig(fig, name, fdir):
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(fdir, f"{name}.{ext}")); BUILT.append(f"figures/{name}.{ext}")
    if IN_NB: plt.show()
    plt.close(fig)


def draw_box(ax, data, pos, color, width=0.62, dots=True):
    for d, p in zip(data, pos):
        d = np.asarray(d, float); d = d[np.isfinite(d)]
        if len(d) == 0: continue
        bp = ax.boxplot([d], positions=[p], widths=width, patch_artist=True, showfliers=False, medianprops=dict(color="k", lw=1),
                        whiskerprops=dict(lw=.7), capprops=dict(lw=.7), boxprops=dict(lw=.7))
        bp["boxes"][0].set_facecolor(color); bp["boxes"][0].set_alpha(.55)
        if dots and len(d) <= 80: ax.scatter(p + np.random.default_rng(int(p * 97)).uniform(-width / 3, width / 3, len(d)), d, s=5, color=color, alpha=.75, lw=0, zorder=3)
        ax.scatter([p], [d.mean()], marker="D", s=13, color="k", zorder=5)


def dcols(datasets, row_h=2.2, nrows=1, w=None):
    D = len(datasets)
    fig, ax = plt.subplots(nrows, D, figsize=(w or max(3.6, 2.4 * D + .35), row_h * nrows + .3), squeeze=False, constrained_layout=True)
    for j, ds in enumerate(datasets): ax[0, j].set_title(DISP.get(ds, ds))
    return fig, ax


def letter(ax, s):
    ax.text(-0.02, 1.03, s, transform=ax.transAxes, fontsize=9, fontweight="bold", va="bottom", ha="right")


def detect_chrono_invalid(src, datasets, thr=0.2):
    """A dataset is flagged when, for > thr of its subjects, the first min(N_MAIN)=10 stored trials contain a single class
    (chance level for well-shuffled data is ~0.2 %); trials are then stored grouped by class and 'first-n' / 'time block' analyses are meaningless."""
    bad, n = set(), min(N_MAIN)
    for ds in datasets:
        fs = sorted(glob.glob(os.path.join(src, "cache", f"{ds}_covs_*.npz")), key=os.path.getmtime)
        if not fs:
            log(f"{ds}: covariance cache not found -> cannot verify chronological order of trials", "WARN"); continue
        z = np.load(fs[-1]); y, sj = z["y"], z["subj"]
        single = np.mean([len(set(y[sj == k][:n])) == 1 for k in np.unique(sj)])
        log(f"{ds}: share of subjects whose first {n} trials are single-class = {100 * single:.0f} %")
        if single > thr: bad.add(ds)
    return bad


# ====================================================================== FIGURES
def fig1_ws_vs_loso(main, datasets, fdir):
    maxr = max([100 * under(sel(main, ds, "CSP", p).std_cov) for ds in datasets for p in ("WS", "LOSO-matched", "LOSO-full") if len(sel(main, ds, "CSP", p))] + [0])
    top = max(35.0, 1.15 * maxr)                      # same vertical range (0-35 %) in all columns
    fig, ax = dcols(datasets, 2.25, 2)
    for j, ds in enumerate(datasets):
        w, m, f = (sel(main, ds, "CSP", p) for p in ("WS", "LOSO-matched", "LOSO-full"))
        if len(w) == 0 or len(m) == 0: continue
        a = ax[0, j]; idx = np.intersect1d(w.subject.values, m.subject.values)
        cw, cm = w.set_index("subject").loc[idx, "std_cov"].values, m.set_index("subject").loc[idx, "std_cov"].values
        for x0, x1 in zip(cw, cm): a.plot([0, 1], [x0, x1], color=COL["red"] if x1 < UC_THR else COL["grey"], lw=.8, alpha=.75, zorder=1)
        for k, (v, c) in enumerate(((cw, COL["blue"]), (cm, COL["orange"]))):
            a.scatter(np.full(len(v), k), v, s=8, color=c, zorder=3, lw=0)
            mu, lo, hi = mean_ci(v); a.errorbar([k], [mu], yerr=[[mu - lo], [hi - mu]], fmt="D", color="k", ms=4, capsize=2, lw=1, zorder=5)
        a.axhline(NOM, color=COL["red"], ls="--", lw=.9); a.axhspan(0.3, UC_THR, color=COL["red"], alpha=.06)
        a.set_ylim(0.4, 1.03); a.set_xlim(-.4, 1.4); a.set_xticks([0, 1]); a.set_xticklabels(["Within-\nsubject", "LOSO\n(size-matched)"])
        a.text(0.5, 0.05, f"SD  {np.std(cw, ddof=1):.3f} → {np.std(cm, ddof=1):.3f}", transform=a.transAxes, ha="center", fontsize=6.5)
        if j == 0: a.set_ylabel("Empirical coverage"); letter(a, "a")
        b = ax[1, j]; bars = [("WS", w, COL["blue"]), ("LOSO matched", m, COL["orange"]), ("LOSO full", f, COL["green"])]
        for k, (lab, d, c) in enumerate(bars):
            if len(d) == 0: continue
            r = under(d.std_cov); b.bar(k, 100 * r, color=c, alpha=.85, width=.7)
            b.text(k, 100 * r + 1.5, f"{int(round(r * len(d)))}/{len(d)}", ha="center", fontsize=6.5)
        b.set_xticks(range(3)); b.set_xticklabels(["WS", "LOSO\nmatched", "LOSO\nfull"]); b.set_ylim(0, top)
        if j == 0: b.set_ylabel(f"Subjects with coverage\n< {100 * UC_THR:.0f} % (%)"); letter(b, "b")
    save_fig(fig, "fig1_ws_vs_loso", fdir)


METHODS = [("Standard", "CSP", "std", COL["green"]), ("Cov-weighted", "CSP", "w", COL["purple"]), ("Mondrian", "CSP", "mon", COL["orange"]),
           ("EA + Std", "EA-CSP", "std", COL["sky"]), ("TS + Std", "TS", "std", COL["red"])]


def fig2_zeroshot(main, datasets, fdir):
    gm, um = [0.0], [0.0]
    for ds in datasets:
        for _, pipe, meth, _ in METHODS:
            d = sel(main, ds, pipe, "LOSO-full")
            if len(d) and f"{meth}_gap" in d and d[f"{meth}_gap"].notna().any(): gm.append(float(d[f"{meth}_gap"].max())); um.append(100 * under(d[f"{meth}_cov"]))
    gtop, utop = max(0.95, 1.03 * max(gm)), max(35.0, 1.15 * max(um))     # rows b: 0-0.95, c: 0-35 % in every column
    fig, ax = dcols(datasets, 2.05, 3)
    for j, ds in enumerate(datasets):
        for i, (m, lab) in enumerate((("cov", "Empirical coverage"), ("gap", "Class-conditional\ncoverage gap"), ("uc", f"Subjects with coverage\n< {100 * UC_THR:.0f} % (%)"))):
            a = ax[i, j]; ticks, labs = [], []
            for k, (nm, pipe, meth, col) in enumerate(METHODS):
                d = sel(main, ds, pipe, "LOSO-full")
                if len(d) == 0 or f"{meth}_cov" not in d or d[f"{meth}_cov"].isna().all(): continue
                if m == "uc":
                    r = under(d[f"{meth}_cov"]); a.bar(k, 100 * r, color=col, alpha=.85, width=.7); a.text(k, 100 * r + 1.5, f"{100 * r:.0f}", ha="center", fontsize=6.5)
                else: draw_box(a, [d[f"{meth}_{m}"].values], [k], col)
                ticks.append(k); labs.append(nm)
            if m == "cov": a.axhline(NOM, color=COL["red"], ls="--", lw=.9); a.set_ylim(0.4, 1.03)
            if m == "uc": a.set_ylim(0, utop)
            if m == "gap": a.set_ylim(0, gtop)
            a.set_xticks(ticks); a.set_xticklabels(labs if i == 2 else [""] * len(ticks), rotation=40, ha="right")
            if j == 0: a.set_ylabel(lab); letter(a, "abc"[i])
    save_fig(fig, "fig2_zeroshot_comparison", fdir)


FS = [("random", "Random few-shot", COL["blue"], "-", "o"), ("chrono", "Chronological few-shot", COL["orange"], "-", "s"),
      ("src_ctrl_random", "Source control (random test)", COL["grey"], "--", "^"), ("src_ctrl_chrono", "Source control (chrono test)", "#b9b9b9", ":", "v")]


def fig3_fewshot(main, fss, fsr, datasets, fdir):
    fig, ax = dcols(datasets, 2.0, 3); vmax = [0.0]
    for j, ds in enumerate(datasets):
        if ds in CHRONO_BAD:
            ax[0, j].text(0.5, 0.07, "chronological protocols n/a:\ntrials stored class-sorted", transform=ax[0, j].transAxes, ha="center", fontsize=6.3, color=COL["red"])
        for st, lab, col, ls, mk in FS:
            if ds in CHRONO_BAD and st in CHRONO_KINDS: continue
            xs, mu, lo, hi, ur, rl, rh, us = [], [], [], [], [], [], [], []
            for q, n in enumerate(N_MAIN):
                g = fss[(fss.dataset == ds) & (fss.pipeline == "CSP") & (fss.strategy == st) & (fss.n == n)]
                if len(g) == 0: continue
                m_, l_, h_ = mean_ci(g["cov"].values); r_, a_, b_, _ = per_run_uc(fsr, ds, "CSP", st, n)
                xs.append(q); mu.append(m_); lo.append(l_); hi.append(h_); ur.append(r_); rl.append(a_); rh.append(b_); us.append(100 * under(g["cov"].values))
            if not xs: continue
            xo = np.array(xs) + (list(zip(*FS))[0].index(st) - 1.5) * 0.06; ur, rl, rh = np.array(ur), np.array(rl), np.array(rh)
            ax[0, j].errorbar(xo, mu, yerr=[np.array(mu) - lo, np.array(hi) - mu], color=col, ls=ls, marker=mk, ms=3.5, capsize=1.5, lw=1.1)
            ax[1, j].errorbar(xo, ur, yerr=[np.clip(ur - rl, 0, None), np.clip(rh - ur, 0, None)], color=col, ls=ls, marker=mk, ms=3.5, capsize=1.5, lw=1.1)
            ax[2, j].plot(xo, us, color=col, ls=ls, marker=mk, ms=3.5, lw=1.1)
            vmax.append(float(np.nanmax(rh))); vmax.append(float(np.max(us)))
        z = sel(main, ds, "CSP", "LOSO-full")
        if len(z):
            ax[0, j].axhline(z.std_cov.mean(), color=COL["green"], ls=":", lw=1.2)
            for i in (1, 2): ax[i, j].axhline(100 * under(z.std_cov), color=COL["green"], ls=":", lw=1.2)
        ax[0, j].axhline(NOM, color=COL["red"], ls="--", lw=.9); ax[0, j].set_ylim(0.6, 1.03)
        for i in (0, 1, 2): ax[i, j].set_xticks(range(len(N_MAIN))); ax[i, j].set_xticklabels(N_MAIN if i == 2 else [""] * len(N_MAIN))
        ax[2, j].set_xlabel("Number of labelled calibration trials n")
        if j == 0:
            ax[0, j].set_ylabel("Mean coverage (95 % CI over subjects)"); letter(ax[0, j], "a")
            ax[1, j].set_ylabel(f"Single runs with\ncoverage < {100 * UC_THR:.0f} % (%)"); letter(ax[1, j], "b")
            ax[2, j].set_ylabel(f"Subjects with seed-mean\ncoverage < {100 * UC_THR:.0f} % (%)"); letter(ax[2, j], "c")
    top = max(35.0, 1.12 * max(vmax))
    for j in range(len(datasets)):
        for i in (1, 2): ax[i, j].set_ylim(-1.5, top)                 # panels b and c share one scale
    from matplotlib.lines import Line2D
    h = [Line2D([0], [0], color=c, ls=ls, marker=mk, ms=3.5, lw=1.1) for _, _, c, ls, mk in FS]; l = [lab for _, lab, _, _, _ in FS]
    h += [Line2D([0], [0], color=COL["green"], ls=":"), Line2D([0], [0], color=COL["red"], ls="--")]; l += ["Zero-shot LOSO (full cal.)", "Nominal 90 %"]
    fig.legend(h, l, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.07), fontsize=6.5)
    save_fig(fig, "fig3_fewshot_recovery", fdir)


def fig4_drift(drift, datasets, fdir):
    datasets = [d for d in datasets if d not in CHRONO_BAD]
    if not datasets: log("fig4 skipped: no dataset with a valid chronological order", "WARN"); return
    fig, ax = dcols(datasets, 2.1, 2)
    for j, ds in enumerate(datasets):
        g = drift[(drift.dataset == ds) & (drift.pipeline == "CSP")]
        if len(g) == 0: continue
        for i, (met, lab) in enumerate((("acc", "Accuracy"), ("cov", "Coverage (zero-shot Standard CP)"))):
            a = ax[i, j]; P = g.pivot_table(index="subject", columns="block", values=met); blocks = np.array(P.columns) + 1
            for r in P.values: a.plot(blocks, r, color=COL["grey"], lw=.5, alpha=.4, zorder=1)
            mu = np.array([mean_ci(P[c].values, 800) for c in P.columns])
            a.errorbar(blocks, mu[:, 0], yerr=[mu[:, 0] - mu[:, 1], mu[:, 2] - mu[:, 0]], color=COL["green"] if met == "cov" else COL["blue"], marker="o", ms=3.5, capsize=2, lw=1.4, zorder=4)
            if met == "cov": a.axhline(NOM, color=COL["red"], ls="--", lw=.9)
            d = P.iloc[:, -1].values - P.iloc[:, 0].values; p = wilcoxon_p(d)
            a.text(0.97, 0.04, f"last − first: {100 * np.nanmean(d):+.1f} pp (p={fp(p)})", transform=a.transAxes, ha="right", fontsize=6.3)
            a.set_xticks(blocks); a.set_xlabel("Chronological block of the target session" if i == 1 else "")
            if met == "cov": a.set_ylim(0.4, 1.03)
            if j == 0: a.set_ylabel(lab); letter(a, "ab"[i])
    save_fig(fig, "fig4_temporal_drift", fdir)


class Target: pass


class _U(pickle.Unpickler):
    def find_class(self, module, name):
        return Target if name == "Target" else super().find_class(module, name)


def load_targets(src, ds):
    fs = sorted(glob.glob(os.path.join(src, "cache", f"loso_{ds}_CSP_*.pkl")), key=os.path.getmtime)
    if not fs: return None
    with open(fs[-1], "rb") as f: return _U(f).load()


def rc_curve(targets, grid):
    out = []
    for t in targets:
        y, p = np.asarray(t.y_test), np.asarray(t.p_test); conf = np.maximum(p, 1 - p); err = ((p >= .5).astype(int) != y).astype(float)
        o = np.argsort(-conf, kind="stable"); risk = np.cumsum(err[o]) / np.arange(1, len(y) + 1)
        out.append(risk[np.clip(np.ceil(grid * len(y)).astype(int) - 1, 0, len(y) - 1)])
    return np.array(out)


def fig5_selective(main, alp, datasets, src, fdir):
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.16, 3.2), constrained_layout=True, gridspec_kw=dict(width_ratios=[1, 1.15]))
    grid = np.linspace(0.05, 1.0, 96); handles = []
    for k, ds in enumerate(datasets):
        col = DS_COL[k % len(DS_COL)]; d = sel(main, ds, "CSP", "LOSO-full")
        if len(d) == 0: continue
        tg = load_targets(src, ds)
        if tg is not None:
            M = rc_curve(tg, grid); a.plot(grid, 100 * M.mean(0), color=col, lw=1.5); a.fill_between(grid, *(100 * np.percentile(M, [25, 75], axis=0)), color=col, alpha=.10, lw=0)
        else:
            log(f"{ds}: LOSO cache (cache/loso_{ds}_CSP_*.pkl) not found -> RC curve approximated by the CP alpha-sweep path", "WARN")
            g = alp[(alp.dataset == ds) & (alp.pipeline == "CSP") & (alp.protocol == "LOSO-full")].groupby("alpha")[["std_phi", "std_selrisk"]].mean().sort_index()
            a.plot(g.std_phi, 100 * g.std_selrisk, color=col, lw=1.2, marker=".", ms=3)
        a.scatter(d.std_phi.mean(), 100 * np.nanmean(d.std_selrisk), marker="o", s=42, color=col, edgecolor="k", lw=.6, zorder=6, clip_on=False)
        a.scatter(d.thr_phi.mean(), 100 * np.nanmean(d.thr_selrisk), marker="D", s=40, color=col, edgecolor="k", lw=.6, zorder=6, clip_on=False)
        a.axhline(100 * d.err.mean(), color=col, ls=":", lw=.7, alpha=.7)
        handles.append(plt.Line2D([0], [0], color=col, lw=2, label=DISP.get(ds, ds)))
    handles += [plt.Line2D([0], [0], marker="o", color="w", mfc="w", mec="k", ms=6, label="CP singleton (α=0.10)"),
                plt.Line2D([0], [0], marker="D", color="w", mfc="w", mec="k", ms=5.5, label=f"Confidence ≥ {0.9:.2f}"),
                plt.Line2D([0], [0], color="k", ls=":", lw=.8, label="No abstention (error)")]
    a.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3, fontsize=6)
    a.set_xlabel("Coverage (fraction of trials answered)"); a.set_ylabel("Selective risk (%)"); a.set_xlim(-0.04, 1.02); a.set_ylim(0, 55); letter(a, "a")
    # panel b: decisive rate and selective risk
    x = 0; ticks, labs = [], []
    groups = [("Decisive rate (%)", [("CP singleton", "std_phi", COL["green"], 100), ("Conf. threshold", "thr_phi", COL["red"], 100)]),
              ("Selective risk (%)", [("No abstention", "err", COL["grey"], 100), ("CP singleton", "std_selrisk", COL["green"], 100), ("Conf. threshold", "thr_selrisk", COL["red"], 100)])]
    used = {}
    for gi, (gname, bars) in enumerate(groups):
        x0 = x
        for ds in datasets:
            d = sel(main, ds, "CSP", "LOSO-full")
            if len(d) == 0: continue
            for q, (lab, c, col, sc) in enumerate(bars):
                mu, lo, hi = mean_ci(d[c].values * sc, 1500); xx = x + q * 0.8
                b.bar(xx, mu, width=.74, color=col, alpha=.88, label=lab if lab not in used else None); used[lab] = 1
                b.errorbar([xx], [mu], yerr=[[mu - lo], [hi - mu]], color="k", capsize=1.5, lw=.7)
            ticks.append(x + 0.4 * (len(bars) - 1)); labs.append(DISP.get(ds, ds)); x += len(bars) * 0.8 + 0.6
        b.text((x0 + x - 0.6) / 2 - 0.4, 1.02, gname, transform=b.get_xaxis_transform(), ha="center", fontsize=7.5, fontweight="bold"); x += 1.0
    b.set_xticks(ticks); b.set_xticklabels(labs, rotation=35, ha="right"); b.legend(loc="upper center", ncol=3, fontsize=6, bbox_to_anchor=(0.5, -0.32)); b.set_ylabel("%"); letter(b, "b")
    save_fig(fig, "fig5_selective_risk_coverage", fdir)


# ====================================================================== TABLES
def table1_matched(main, datasets, tdir):
    """Table I of the paper, regenerated from the CSV so that it fits ONE IEEE column (dataset names become group rows)."""
    lab = {"WS": "Within-subject", "LOSO-matched": "LOSO (matched)", "LOSO-full": "LOSO (full)"}
    rows, body = [], []
    for ds in datasets:
        grp = []
        for proto in ("WS", "LOSO-matched", "LOSO-full"):
            d = sel(main, ds, "CSP", proto)
            if len(d) == 0: continue
            grp.append(d)
            rows.append({"Dataset": DISP.get(ds, ds), "Protocol": {"WS": "Within-Subj.", "LOSO-matched": "LOSO (size-matched cal.)", "LOSO-full": "LOSO (full cal.)"}[proto],
                         "Acc. (%)": ms(d.acc, 100), "ECE": ms(d.raw_ece, 1, 3), "Cov. (%)": ms(d.std_cov, 100), "Set Size": ms(d.std_size, 1, 2), "N": len(d)})
        if not grp: continue
        if body: body.append(r"\midrule")
        body.append(r"\multicolumn{5}{l}{\textit{" + tex_esc(DISP.get(ds, ds)) + f" ($N={len(grp[0])}$)" + r"}} \\")
        for r_ in rows[-len(grp):]:
            pk = {"Within-Subj.": "Within-subject", "LOSO (size-matched cal.)": "LOSO (matched)", "LOSO (full cal.)": "LOSO (full)"}[r_["Protocol"]]
            body.append(" & ".join([pk] + [tex_esc(str(r_[c]).replace(" ± ", "±")) for c in ("Acc. (%)", "ECE", "Cov. (%)", "Set Size")]) + r" \\")
    pd.DataFrame(rows).to_csv(os.path.join(tdir, "table1_matched_baseline.csv"), index=False); BUILT.append("tables/table1_matched_baseline.csv")
    hdr = [r"\textbf{Protocol} & \textbf{Acc. (\%)} & \textbf{ECE} & \textbf{Cov. (\%)} & \textbf{Set Size} \\"]
    tex_table(os.path.join(tdir, "table1_matched_baseline.tex"), hdr, body, "lcccc",
              r"Within-Subject vs. Calibration-Size-Matched and Full-Calibration Zero-Shot LOSO Classification, Probability Calibration, and Split Conformal Metrics ($\alpha = 0.10$, Mean $\pm$ SD across Subjects). "
              r"LOSO (matched): calibration set subsampled to the size of the within-subject calibration fold.", "tab:matched_baseline", small=r"\footnotesize", tabcolsep="2pt")
    BUILT.append("tables/table1_matched_baseline.tex")


def table2_unified(main, datasets, tdir):
    M = [("Standard CP", "CSP", "std"), ("Covariance-weighted CP", "CSP", "w"), ("Mondrian CP", "CSP", "mon"), ("EA + Standard CP", "EA-CSP", "std"), ("TS + Standard CP", "TS", "std")]
    rows, tests = [], {}
    for ds in datasets:
        ref = vec(main, ds, "CSP", "LOSO-full", "std_cov"); devr = (ref - NOM).abs(); ps = {}
        for lab, pipe, meth in M[1:]:
            c = vec(main, ds, pipe, "LOSO-full", f"{meth}_cov")
            if len(c): idx = c.index.intersection(devr.index); ps[lab] = wilcoxon_p(((c.loc[idx] - NOM).abs() - devr.loc[idx]).values)
        adj = dict(zip(ps.keys(), holm(list(ps.values())))) if ps else {}
        for lab, pipe, meth in M:
            d = sel(main, ds, pipe, "LOSO-full")
            if len(d) == 0 or f"{meth}_cov" not in d or d[f"{meth}_cov"].isna().all(): continue
            tests[(ds, lab)] = dict(p_raw=ps.get(lab), p_holm=adj.get(lab))
            rows.append({"Dataset": DISP.get(ds, ds), "Method": lab, "Acc. (%)": ms(d.acc, 100), "Cov. (%)": ms(d[f"{meth}_cov"], 100),
                         "|Cov-0.90| (pp)": ms((d[f"{meth}_cov"] - NOM).abs(), 100), "Class gap (%)": ms(d[f"{meth}_gap"], 100),
                         "Set size": ms(d[f"{meth}_size"], 1, 2), "Under-cov. (%)": f"{100 * under(d[f'{meth}_cov']):.0f}",
                         "p vs Standard (Holm)": "--" if lab == "Standard CP" else fp(adj.get(lab)), "N": len(d)})
    df = pd.DataFrame(rows); df.to_csv(os.path.join(tdir, "table2_zeroshot_unified.csv"), index=False); BUILT.append("tables/table2_zeroshot_unified.csv")
    cols = ["Method", "Acc. (%)", "Cov. (%)", "|Cov-0.90| (pp)", "Class gap (%)", "Set size", "Under-cov. (%)", "p vs Standard (Holm)"]
    short = {"Method": "Method", "Acc. (%)": "Acc.", "Cov. (%)": "Cov.", "|Cov-0.90| (pp)": "Dev.", "Class gap (%)": "Gap", "Set size": "Size", "Under-cov. (%)": "Under", "p vs Standard (Holm)": "$p$"}
    hdr = [r"\textbf{Dataset} & " + " & ".join(r"\textbf{" + short[c] + "}" for c in cols) + r" \\"]; body = []
    for i, (ds, g) in enumerate(df.groupby("Dataset", sort=False)):
        for j, (_, r) in enumerate(g.iterrows()):
            first = f"\\multirow{{{len(g)}}}{{*}}{{{tex_esc(ds)}}}" if j == 0 else ""
            body.append(first + " & " + " & ".join(tex_esc(str(r[c]).replace(" ± ", "±")) for c in cols) + r" \\")
        body.append(r"\midrule" if i < df.Dataset.nunique() - 1 else "")
    body = [b_ for b_ in body if b_ != ""]
    tex_table(os.path.join(tdir, "table2_zeroshot_unified.tex"), hdr, body, "ll" + "c" * 7,
              r"Zero-shot conformal prediction under full-calibration LOSO ($\alpha=0.10$; mean$\pm$SD across subjects). Acc.: accuracy (\%); Cov.: empirical coverage (\%); "
              r"Dev.: mean $|\mathrm{Cov}-0.90|$ in percentage points; Gap: class-conditional coverage gap (\%); Size: mean prediction-set size; Under: share (\%) of subjects with coverage $<85\%$; "
              r"$p$: paired Wilcoxon test of the deviation against Standard CP, Holm-adjusted over the four contrasts within each dataset.", "tab:zeroshot_unified", wide=True, small=r"\footnotesize", tabcolsep="2.5pt")
    BUILT.append("tables/table2_zeroshot_unified.tex"); return df, tests


def table3_calibration(main, datasets, tdir):
    rows, body = [], []
    for ds in datasets:
        for proto in ("WS", "LOSO-full"):
            d = sel(main, ds, "CSP", proto)
            if len(d) == 0: continue
            r = {"Dataset": DISP.get(ds, ds), "Protocol": {"WS": "Within-subject", "LOSO-full": "LOSO (full cal.)"}[proto], "N": len(d)}
            for met, nm in (("ece", "ECE"), ("brier", "Brier"), ("ll", "LogLoss")):
                for c, cn in (("raw", "Raw"), ("platt", "Platt"), ("iso", "Isotonic")): r[f"{nm} {cn}"] = ms(d[f"{c}_{met}"], 1, 3); r[f"_{nm} {cn}"] = float(d[f"{c}_{met}"].mean())
            rows.append(r)
    df = pd.DataFrame(rows); df[[c for c in df.columns if not c.startswith("_")]].to_csv(os.path.join(tdir, "table3_calibration_compact.csv"), index=False); BUILT.append("tables/table3_calibration_compact.csv")
    cur = None
    for _, r in df.iterrows():
        cells = []
        for nm in ("ECE", "Brier", "LogLoss"):
            v = [r[f"_{nm} {c}"] for c in ("Raw", "Platt", "Isotonic")]; best = int(np.nanargmin(v))
            cells += [(r"\textbf{" + f"{x:.3f}" + "}") if k == best else f"{x:.3f}" for k, x in enumerate(v)]
        first = f"\\multirow{{2}}{{*}}{{{tex_esc(r['Dataset'])}}}" if r["Dataset"] != cur else ""
        if r["Dataset"] != cur and cur is not None: body.append(r"\midrule")
        cur = r["Dataset"]; body.append(first + " & " + tex_esc(r["Protocol"]) + " & " + " & ".join(cells) + r" \\")
    hdr = [r" & & \multicolumn{3}{c}{ECE} & \multicolumn{3}{c}{Brier} & \multicolumn{3}{c}{Log-loss} \\", r"\cmidrule(lr){3-5}\cmidrule(lr){6-8}\cmidrule(lr){9-11}",
           r"\textbf{Dataset} & \textbf{Protocol} & Raw & Platt & Iso. & Raw & Platt & Iso. & Raw & Platt & Iso. \\"]
    tex_table(os.path.join(tdir, "table3_calibration_compact.tex"), hdr, body, "ll" + "ccc" * 3,
              r"Probability calibration (CSP pipeline; subject-level means; best of each triplet in bold). Calibrators are fitted on the calibration split (WS) or on the pooled cross-fitted source scores (LOSO).",
              "tab:calibration_compact", wide=True)
    BUILT.append("tables/table3_calibration_compact.tex"); return df


def table4_fewshot(fss, fsr, datasets, tdir):
    rows, body = [], []
    S = [("random", "Random"), ("src_ctrl_random", "Src. ctrl."), ("chrono", "Chrono"), ("src_ctrl_chrono", "Src. ctrl. (chrono)")]
    for ds in datasets:
        for n in N_MAIN:
            r = {"Dataset": DISP.get(ds, ds), "n": n}
            for st, nm in S:
                if ds in CHRONO_BAD and st in CHRONO_KINDS: continue
                g = fss[(fss.dataset == ds) & (fss.pipeline == "CSP") & (fss.strategy == st) & (fss.n == n)]
                if len(g) == 0: continue
                lo, hi = boot_ci(g["cov"].values); ur, url, urh, nr = per_run_uc(fsr, ds, "CSP", st, n)
                runs = fsr[(fsr.dataset == ds) & (fsr.pipeline == "CSP") & (fsr.strategy == st) & (fsr.n == n)]
                r.update({f"{nm} Cov (%)": 100 * g["cov"].mean(), f"{nm} Cov CI lo": 100 * lo, f"{nm} Cov CI hi": 100 * hi,
                          f"{nm} Under-cov per-run (%)": ur, f"{nm} Under-cov per-run CI lo": url, f"{nm} Under-cov per-run CI hi": urh, f"{nm} N runs": nr,
                          f"{nm} Under-cov seed-mean subj (%)": 100 * under(g["cov"].values),
                          f"{nm} Runs cov>=0.9 (%)": 100 * runs.covok.mean() if len(runs) else np.nan, f"{nm} Set size": g["size"].mean(),
                          f"{nm} Decisive (%)": 100 * g.phi.mean(), f"{nm} Sel. risk (%)": 100 * np.nanmean(g.selrisk) if g.selrisk.notna().any() else np.nan})
            rows.append(r)
    df = pd.DataFrame(rows); df.to_csv(os.path.join(tdir, "table4_fewshot_compact.csv"), index=False); BUILT.append("tables/table4_fewshot_compact.csv")
    fm = lambda v, d: "n/a" if not np.isfinite(v) else f"{v:.{d}f}"
    cur = None
    for _, r in df.iterrows():
        cells = []
        for _, nm in S: cells += [fm(r.get(f"{nm} Cov (%)", np.nan), 1), fm(r.get(f"{nm} Under-cov per-run (%)", np.nan), 1), fm(r.get(f"{nm} Under-cov seed-mean subj (%)", np.nan), 0)]
        first = f"\\multirow{{{len(N_MAIN)}}}{{*}}{{{tex_esc(r['Dataset'])}}}" if r["Dataset"] != cur else ""
        if r["Dataset"] != cur and cur is not None: body.append(r"\midrule")
        cur = r["Dataset"]; body.append(first + f" & {int(r['n'])} & " + " & ".join(cells) + r" \\")
    hdr = [r" & & " + " & ".join(r"\multicolumn{3}{c}{" + nm + "}" for _, nm in S) + r" \\", r"\cmidrule(lr){3-5}\cmidrule(lr){6-8}\cmidrule(lr){9-11}\cmidrule(lr){12-14}",
           r"\textbf{Dataset} & $n$ & " + " & ".join("Cov. & Run & Subj." for _ in S) + r" \\"]
    cap = (r"Few-shot conformal recalibration (CSP; $n\in\{10,20,40,80\}$; $n=5$ is omitted because $\lceil (n+1)(1-\alpha)\rceil = 6 > n$ gives vacuous prediction sets at $\alpha=0.10$). "
           r"Cov.: mean over subjects of the seed-averaged coverage (\%). Run: share (\%) of individual runs (subject $\times$ seed; one run per subject for the chronological protocols) with coverage $<85\%$. "
           r"Subj.: share (\%) of subjects whose seed-averaged coverage is $<85\%$ (identical to Run for the chronological protocols)."
           + (" n/a: " + ", ".join(sorted(CHRONO_BAD)) + r" stores trials grouped by class, so chronological protocols are not meaningful." if CHRONO_BAD else ""))
    tex_table(os.path.join(tdir, "table4_fewshot_compact.tex"), hdr, body, "lc" + "ccc" * 4, cap, "tab:fewshot_compact", wide=True, small=r"\footnotesize", tabcolsep="2.2pt")
    BUILT.append("tables/table4_fewshot_compact.tex"); return df


def table5_selective(main, datasets, tdir):
    rows = []
    for ds in datasets:
        d = sel(main, ds, "CSP", "LOSO-full")
        if len(d) == 0: continue
        for lab, phi, risk in (("No abstention", np.ones(len(d)), d.err), ("Confidence threshold (max p ≥ 0.90)", d.thr_phi, d.thr_selrisk),
                               ("CP singleton (Standard)", d.std_phi, d.std_selrisk), ("CP singleton (Mondrian)", d.mon_phi, d.mon_selrisk)):
            rows.append({"Dataset": DISP.get(ds, ds), "Rule": lab, "Decisive rate (%)": ms(phi, 100), "Selective risk (%)": ms(risk, 100)})
        rows.append({"Dataset": DISP.get(ds, ds), "Rule": "AURC (oracle)", "Decisive rate (%)": "--", "Selective risk (%)": f"{ms(d.aurc, 100)} ({ms(d.aurc_oracle, 100)})", "_tex": f"{100 * d.aurc.mean():.1f} ({100 * d.aurc_oracle.mean():.1f})"})
    df = pd.DataFrame(rows); df[[c for c in df.columns if not c.startswith("_")]].to_csv(os.path.join(tdir, "table5_selective_compact.csv"), index=False); BUILT.append("tables/table5_selective_compact.csv")
    hdr = [r"\textbf{Rule} & \textbf{Decisive (\%)} & \textbf{Sel. risk (\%)} \\"]; body = []
    for i, (ds, g) in enumerate(df.groupby("Dataset", sort=False)):
        if i > 0: body.append(r"\midrule")
        body.append(r"\multicolumn{3}{l}{\textit{" + tex_esc(ds) + r"}} \\")
        for _, r in g.iterrows():
            risk = r["_tex"] if str(r["Rule"]).startswith("AURC") else r["Selective risk (%)"]
            body.append(" & ".join(tex_esc(str(v).replace(" ± ", "±")) for v in (r["Rule"], r["Decisive rate (%)"], risk)) + r" \\")
    tex_table(os.path.join(tdir, "table5_selective_compact.tex"), hdr, body, "p{1.5in}cc",
              r"Selective classification under LOSO (CSP; mean$\pm$SD across subjects). CP singleton and confidence thresholding rank trials identically and differ only in the operating point. "
              r"AURC row: mean AURC (mean oracle AURC), in \%.", "tab:selective_compact", small=r"\footnotesize", tabcolsep="2.5pt")
    BUILT.append("tables/table5_selective_compact.tex"); return df


# ====================================================================== NUMBERS FOR THE PAPER
def st_row(stats, ds, comp, met, fam=None):
    if stats is None or len(stats) == 0: return None
    g = stats[(stats.dataset == ds) & (stats.comparison == comp) & (stats.metric == met)]
    if fam is not None: g = g[g.family.str.contains(fam, regex=False)]
    return None if len(g) == 0 else g.iloc[0]


def pstr(r):
    return "not in stats file" if r is None else f"p_raw={fp(r.p_raw)}, p_holm={fp(r.p_holm)}"


def write_numbers(main, fss, fsr, drift, stats, info, nmin, t2tests, datasets, path):
    L = ["# Clean numbers for the journal paper (auto-generated from the saved results)", "",
         f"Generated {datetime.datetime.now().isoformat(timespec='minutes')}.  Nominal level 1-α = {NOM:.2f}; under-coverage = subject coverage < {UC_THR:.2f}.  "
         "Values are subject-level means (± SD).  p-values: two-sided paired Wilcoxon across subjects; `p_holm` comes from `stats_all_tests.csv` (Holm within the family named in that file).  "
         "n = 5 is excluded everywhere in this file (degenerate at α = 0.10).  "
         "**Per-run under-coverage** = share of single runs (subject × seed; one run per subject for chronological protocols) with coverage < 0.85, which is the like-for-like comparison across protocols; "
         "'subject-level (seed-mean)' averages coverage over the 30 seeds first and is therefore optimistic for multi-seed protocols.", ""]
    # dataset overview
    L += ["## 0. Subjects analysed", "", "| Dataset | N subjects | trials/subject (median) |", "|---|---|---|"]
    for ds in datasets:
        d = info[info.dataset == ds] if info is not None and "dataset" in info else pd.DataFrame()
        L.append(f"| {DISP.get(ds, ds)} | {len(sel(main, ds, 'CSP', 'LOSO-full'))} | {int(d.n_trials.median()) if len(d) else 'n/a'} |")
    L.append("")
    J = {}; claims = []
    for ds in datasets:
        w, m, f = (sel(main, ds, "CSP", p) for p in ("WS", "LOSO-matched", "LOSO-full"))
        if len(f) == 0: continue
        nm = DISP.get(ds, ds); j = J[ds] = {}
        L += [f"## {nm}", ""]
        # ---------------- A
        if len(w) and len(m):
            j.update(cov_ws=w.std_cov.mean(), cov_m=m.std_cov.mean(), cov_f=f.std_cov.mean(), sd_ws=w.std_cov.std(ddof=1), sd_m=m.std_cov.std(ddof=1),
                     uc_ws=under(w.std_cov), uc_m=under(m.std_cov), uc_f=under(f.std_cov))
            L += ["### A. Within-subject vs LOSO (Table 1 / Fig. 1)",
                  f"- Accuracy: WS {ms(w.acc, 100)} %, LOSO-matched {ms(m.acc, 100)} %, LOSO-full {ms(f.acc, 100)} %  (WS vs LOSO-full: {pstr(st_row(stats, ds, 'WS vs LOSO-full', 'acc', 'F1 WS'))}).",
                  f"- ECE (raw): WS {ms(w.raw_ece, 1, 3)}, LOSO-matched {ms(m.raw_ece, 1, 3)}, LOSO-full {ms(f.raw_ece, 1, 3)}  (WS vs LOSO-full: {pstr(st_row(stats, ds, 'WS vs LOSO-full', 'raw_ece', 'F1 WS'))}).",
                  f"- Coverage: WS {ms(w.std_cov, 100)} %, LOSO-matched {ms(m.std_cov, 100)} %, LOSO-full {ms(f.std_cov, 100)} %.  SD across subjects: {100 * j['sd_ws']:.1f} → {100 * j['sd_m']:.1f} pp (WS → matched).",
                  f"- Coverage difference WS vs matched: {pstr(st_row(stats, ds, 'WS vs LOSO-matched', 'std_cov', 'F1 WS'))};  |Cov−0.90|: {pstr(st_row(stats, ds, 'WS vs LOSO-matched', 'std_dev', 'F1 WS'))}.",
                  f"- Under-coverage rate (<{100 * UC_THR:.0f} %): WS {100 * j['uc_ws']:.0f} % ({int(round(j['uc_ws'] * len(w)))}/{len(w)}), matched {100 * j['uc_m']:.0f} % ({int(round(j['uc_m'] * len(m)))}/{len(m)}), full {100 * j['uc_f']:.0f} % ({int(round(j['uc_f'] * len(f)))}/{len(f)}).",
                  f"- Set size: WS {ms(w.std_size, 1, 2)}, matched {ms(m.std_size, 1, 2)}, full {ms(f.std_size, 1, 2)}.", ""]
            ok1 = abs(j["cov_m"] - NOM) <= 0.03; ok2 = (j["uc_m"] - j["uc_ws"]) >= 0.10
            claims.append((nm, "mean coverage stays within ±3 pp of 90 % under size-matched LOSO", ok1, f"{100 * j['cov_m']:.1f} %"))
            claims.append((nm, "under-coverage rate jumps by ≥10 pp from WS to size-matched LOSO", ok2, f"{100 * j['uc_ws']:.0f} % → {100 * j['uc_m']:.0f} %"))
            claims.append((nm, "size-matched LOSO under-coverage rate lies in 20–29 %", 0.20 <= j["uc_m"] <= 0.29, f"{100 * j['uc_m']:.0f} %"))
        # ---------------- B
        L += ["### B. Probability calibration, LOSO-full (Table 3)"]
        for c, lab in (("raw", "Raw"), ("platt", "Platt"), ("iso", "Isotonic")):
            L.append(f"- {lab}: ECE {ms(f[f'{c}_ece'], 1, 3)}, Brier {ms(f[f'{c}_brier'], 1, 3)}, LogLoss {ms(f[f'{c}_ll'], 1, 3)}")
        for comp in ("Platt vs raw", "Isotonic vs raw", "Isotonic vs Platt"):
            L.append(f"- {comp} (ECE): {pstr(st_row(stats, ds, comp, 'ece', 'LOSO-full'))}")
        L.append("")
        # ---------------- C
        L += ["### C. Zero-shot CP variants, LOSO-full (Table 2 / Fig. 2)"]
        for lab, pipe, meth in (("Standard", "CSP", "std"), ("Cov-weighted", "CSP", "w"), ("Mondrian", "CSP", "mon"), ("EA + Standard", "EA-CSP", "std"), ("TS + Standard", "TS", "std")):
            d = sel(main, ds, pipe, "LOSO-full")
            if len(d) and f"{meth}_cov" in d and d[f"{meth}_cov"].notna().any():
                t = t2tests.get((ds, {"Standard": "Standard CP", "Cov-weighted": "Covariance-weighted CP", "Mondrian": "Mondrian CP", "EA + Standard": "EA + Standard CP", "TS + Standard": "TS + Standard CP"}[lab]), {})
                ptxt = "" if lab == "Standard" else f"  [vs Standard on |Cov−0.90|: p_raw={fp(t.get('p_raw'))}, p_holm={fp(t.get('p_holm'))}]"
                L.append(f"- {lab}: coverage {ms(d[f'{meth}_cov'], 100)} %, |Cov−0.90| {ms((d[f'{meth}_cov'] - NOM).abs(), 100)} pp, class gap {ms(d[f'{meth}_gap'], 100)} %, set size {ms(d[f'{meth}_size'], 1, 2)}, under-coverage {100 * under(d[f'{meth}_cov']):.0f} %{ptxt}")
                j[f"zs_{lab}"] = dict(cov=d[f"{meth}_cov"].mean(), uc=under(d[f"{meth}_cov"]), dev=(d[f"{meth}_cov"] - NOM).abs().mean(), p_holm=t.get("p_holm"))
        L.append("")
        zs = lambda k: j.get(f"zs_{k}")
        if zs("Standard") and zs("Cov-weighted"):
            a_, b_ = zs("Standard"), zs("Cov-weighted")
            claims.append((nm, "covariance weighting does not change coverage deviation materially (|Δdev|<1 pp and Holm p>0.05)", abs(b_["dev"] - a_["dev"]) < 0.01 and not (b_["p_holm"] is not None and b_["p_holm"] < 0.05), f"Δdev={100 * (b_['dev'] - a_['dev']):+.2f} pp, p_holm={fp(b_['p_holm'])}"))
        for k in ("EA + Standard", "TS + Standard"):
            if zs("Standard") and zs(k):
                a_, b_ = zs("Standard"), zs(k)
                claims.append((nm, f"{k} reduces coverage deviation vs Standard (Holm p<0.05)", b_["dev"] < a_["dev"] and b_["p_holm"] is not None and b_["p_holm"] < 0.05, f"Δdev={100 * (b_['dev'] - a_['dev']):+.2f} pp, under-cov {100 * a_['uc']:.0f}→{100 * b_['uc']:.0f} %, p_holm={fp(b_['p_holm'])}"))
        # ---------------- D
        bad = ds in CHRONO_BAD
        L += ["### D. Few-shot recovery, CSP, n ∈ {10, 20, 40, 80} (Table 4 / Fig. 3)"]
        if bad: L += [f"> **{nm}: chronological protocols and within-session drift are NOT reported.** Trials are stored grouped by class (the first stored trials are single-class for most subjects), so 'first-n' and 'time block' are class blocks, not time. Only random few-shot and the random source-subsample control are valid here.", ""]
        for stg, lab in (("random", "random"), ("chrono", "chronological"), ("src_ctrl_random", "source control (random test)"), ("src_ctrl_chrono", "source control (chrono test)")):
            parts = []
            if bad and stg in CHRONO_KINDS: continue
            for n in N_MAIN:
                g = fss[(fss.dataset == ds) & (fss.pipeline == "CSP") & (fss.strategy == stg) & (fss.n == n)]
                if len(g):
                    lo, hi = boot_ci(g["cov"].values); ur, url, urh, _nr = per_run_uc(fsr, ds, "CSP", stg, n)
                    parts.append(f"n={n}: {100 * g['cov'].mean():.1f} % [{100 * lo:.1f}, {100 * hi:.1f}], per-run under-cov {ur:.1f} % [{url:.1f}, {urh:.1f}], subject-level (seed-mean) under-cov {100 * under(g['cov'].values):.0f} %, size {g['size'].mean():.2f}")
                    j[f"fs_{stg}_{n}"] = dict(cov=g["cov"].mean(), uc=under(g["cov"].values), ur=ur / 100)
            if parts: L.append(f"- {lab}: " + "; ".join(parts))
        L += ["", "**Per-run under-coverage** (fair across protocols): % of single runs (subject × seed; one run per subject for chronological protocols) with coverage < 85 %, [95 % cluster-bootstrap CI over subjects]", "",
              "| n | random | source ctrl (random test) | chrono | source ctrl (chrono test) |", "|---|---|---|---|---|"]
        for n in N_MAIN:
            cells = []
            for stg in ("random", "src_ctrl_random", "chrono", "src_ctrl_chrono"):
                if bad and stg in CHRONO_KINDS: cells.append("n/a"); continue
                ur, url, urh, nr = per_run_uc(fsr, ds, "CSP", stg, n)
                cells.append("n/a" if not np.isfinite(ur) else f"{ur:.1f} % [{url:.1f}, {urh:.1f}] (runs={nr})")
            L.append(f"| {n} | " + " | ".join(cells) + " |")
        L += ["", "| n | contrast | metric | mean diff (A−B) | 95 % CI | p_raw | p_holm |", "|---|---|---|---|---|---|---|"]
        for n in N_MAIN:
            for kind in (("random vs source-control",) if bad else ("chrono vs random", "random vs source-control", "chrono vs source-control")):
                for met in ("cov", "dev"):
                    r = st_row(stats, ds, f"{kind} (n={n})", met, "[CSP]")
                    L.append(f"| {n} | {kind} | {'coverage' if met == 'cov' else 'abs. coverage deviation'} | " + ("n/a | n/a | n/a | n/a |" if r is None else f"{100 * r['diff']:+.2f} pp | [{100 * r.ci_lo:+.2f}, {100 * r.ci_hi:+.2f}] | {fp(r.p_raw)} | {fp(r.p_holm)} |"))
        if nmin is not None and len(nmin):
            for q in nmin[(nmin.dataset == ds) & (nmin.pipeline == "CSP")].itertuples():
                if bad and q.strategy == "chrono": continue
                nn = lambda v: "not reached within tested budgets" if pd.isna(v) else str(int(v))
                L.append(f"- minimum n [{q.strategy}]: mean coverage ≥ 0.90 at n = {nn(q.n_min_mean_cov)}; ≤10 % under-covered subjects at n = {nn(q.n_min_undercov_le10pct)}")
        L.append("")
        r10, c80, r80 = j.get("fs_random_10"), j.get("fs_chrono_80"), j.get("fs_random_80")
        if bad: c80 = None
        if r10: claims.append((nm, "random few-shot restores mean coverage ≥ 0.90 already at n = 10", r10["cov"] >= NOM, f"{100 * r10['cov']:.1f} %"))
        if c80 and r80: claims.append((nm, "chronological few-shot is still worse than random at n = 80 (lower coverage or ≥10 pp more under-covered SINGLE RUNS; descriptive only - see Holm p-values)", c80["cov"] < min(r80["cov"], NOM) or (c80["ur"] - r80["ur"]) >= 0.10, f"chrono {100 * c80['cov']:.1f} % cov / {100 * c80['ur']:.1f} % runs under-covered vs random {100 * r80['cov']:.1f} % / {100 * r80['ur']:.1f} % (per-run)"))
        # ---------------- E drift
        g = drift[(drift.dataset == ds) & (drift.pipeline == "CSP")] if (drift is not None and not bad) else pd.DataFrame()
        if bad: L += ["### E. Within-session drift: not reported (trial order is class-sorted, see note in D)", ""]
        if len(g):
            L += ["### E. Within-session drift of zero-shot coverage (Fig. 4)"]
            P = {met: g.pivot_table(index="subject", columns="block", values=met) for met in ("acc", "cov")}
            for met, lab in (("acc", "accuracy"), ("cov", "coverage")):
                mu = P[met].mean(0).values; dlt = P[met].iloc[:, -1].values - P[met].iloc[:, 0].values
                L.append(f"- {lab} by block: " + ", ".join(f"{100 * v:.1f}" for v in mu) + f" %;  last − first = {100 * np.nanmean(dlt):+.1f} pp (Wilcoxon p={fp(wilcoxon_p(dlt))})")
            L.append("")
        # ---------------- F selective
        L += ["### F. Selective classification, LOSO-full (Table 5 / Fig. 5)"]
        err, sr, phi, tphi, tsr = f.err.mean(), np.nanmean(f.std_selrisk), f.std_phi.mean(), f.thr_phi.mean(), np.nanmean(f.thr_selrisk)
        L += [f"- Error without abstention {100 * err:.1f} % → selective risk {100 * sr:.1f} % (relative change {100 * (sr - err) / err:+.0f} %) at decisive rate {100 * phi:.1f} %;  test vs error: {pstr(st_row(stats, ds, 'CP-std selective risk vs error (no abstention)', 'risk', 'LOSO-full'))}.",
              f"- Confidence threshold (max p ≥ 0.90): decisive {100 * tphi:.1f} %, selective risk {100 * tsr:.1f} %.  CP vs threshold: decisive {pstr(st_row(stats, ds, 'CP-std vs conf-threshold: decisive rate', 'phi', 'LOSO-full'))}; risk {pstr(st_row(stats, ds, 'CP-std vs conf-threshold: selective risk', 'risk', 'LOSO-full'))}.",
              f"- AURC {ms(f.aurc, 100)} % (oracle {ms(f.aurc_oracle, 100)} %).", ""]
        j["sel"] = dict(err=err, sr=sr, phi=phi)
    # ---------------- abstract helper sentences
    L += ["## Draft sentences for Abstract / Results (direction-aware; edit before use)", ""]
    for ds in datasets:
        j = J.get(ds, {}); nm = DISP.get(ds, ds)
        if "cov_ws" in j:
            L.append(f"- **{nm}.** Mean empirical coverage was {100 * j['cov_ws']:.1f} % under within-subject calibration and {100 * j['cov_m']:.1f} % under size-matched LOSO calibration (nominal 90 %), "
                     f"while the SD of subject-level coverage {chg(100 * j['sd_ws'], 100 * j['sd_m'], lambda v: f'{v:.1f} pp', 0.05)} and the share of subjects below 85 % coverage {chg(100 * j['uc_ws'], 100 * j['uc_m'], lambda v: f'{v:.0f} %')}.")
        a_, e_, t_ = j.get("zs_Standard"), j.get("zs_EA + Standard"), j.get("zs_TS + Standard")
        if a_ and (e_ or t_):
            s = f"- **{nm} (zero-shot).** Under-coverage with Standard CP was {100 * a_['uc']:.0f} %"
            for lab, z in (("EA", e_), ("tangent-space features", t_)):
                if z: s += f"; with {lab} it {chg(100 * a_['uc'], 100 * z['uc'], lambda v: f'{v:.0f} %')}"
            L.append(s + ".")
        r10, c10, c80 = j.get("fs_random_10"), j.get("fs_chrono_10"), j.get("fs_chrono_80")
        if r10 and not c80:
            L.append(f"- **{nm} (few-shot).** With n = 10 random target trials the mean coverage was {100 * r10['cov']:.1f} % ({100 * r10['ur']:.1f} % of single runs and {100 * r10['uc']:.0f} % of subjects (seed-mean) under-covered); chronological protocols are not applicable to this dataset.")
        if r10 and c80:
            L.append(f"- **{nm} (few-shot).** With n = 10 random target trials the mean coverage was {100 * r10['cov']:.1f} % ({100 * r10['ur']:.1f} % of single runs under-covered); "
                     f"the first-n chronological protocol gave {100 * c10['cov']:.1f} % at n = 10 ({100 * c10['ur']:.1f} % of runs under-covered) and {100 * c80['cov']:.1f} % ({100 * c80['ur']:.1f} % of runs under-covered) at n = 80.")
    # ---------------- claim check
    L += ["", "## Claim check: does the data support the planned messages?", "",
          "These are the messages the paper is planned to make. A ✗ means: do NOT write that sentence as is - rephrase it to match the numbers.", "",
          "| Dataset | planned message | supported? | evidence |", "|---|---|---|---|"]
    for nm, msg, ok, ev in claims: L.append(f"| {nm} | {msg} | {'✓' if ok else '✗'} | {ev} |")
    with open(path, "w", encoding="utf-8") as fh: fh.write("\n".join(L))
    BUILT.append("paper_numbers_clean.md")
    for nm, msg, ok, ev in claims: log(f"CLAIM {'OK ' if ok else 'NOT SUPPORTED'}: {nm}: {msg}  [{ev}]", "INFO" if ok else "WARN")
    return J, claims


# ====================================================================== SUPPLEMENTARY + MAIN
DESC = {
    "table1b_matched_baseline_extended": "Extended Table 1 (F1, Brier, log-loss, class gap, Platt/isotonic ECE, Mondrian coverage)",
    "table2a_probability_calibration": "Full calibration table (mean ± SD) for WS and LOSO",
    "table2b_zero_shot_cp": "Original zero-shot CP table incl. TS+Mondrian and TS+Cov-weighted rows",
    "table3_fewshot": "FULL few-shot table including the degenerate n = 5 rows and all four strategies",
    "table4_selective_classification": "Selective classification incl. WS protocol and Mondrian/Cov-weighted rules",
    "table5_bci_illiteracy": "BCI-illiteracy analysis (low vs high performers, Spearman correlations)",
    "table6_gamma_sensitivity": "Sensitivity of covariance-weighted CP to the bandwidth gamma0",
    "table7_min_n": "Minimum n to restore coverage (two definitions)",
    "table8_key_tests": "Key Wilcoxon tests (Holm-adjusted)", "stats_all_tests": "ALL paired tests with CIs, raw and Holm p-values and family labels",
    "fig00_subject_accuracy": "Per-subject WS vs LOSO accuracy", "fig01_within_vs_loso_paired": "Original 3-row paired slope figure (coverage, accuracy, ECE)",
    "fig02_zero_shot_cp_methods": "Original zero-shot figure (incl. set size)", "fig03_reliability_diagrams": "Reliability diagrams (raw / Platt / isotonic)",
    "fig04_calibration_metrics": "Calibration metric bars", "fig05_coverage_vs_nominal": "Empirical vs nominal coverage over alpha",
    "fig06_class_conditional_coverage": "Class-conditional coverage scatter (Standard vs Mondrian)", "fig07_covariance_weighting": "Distance matrices, gamma sensitivity, effective sample size",
    "fig08_fewshot_recovery": "Original few-shot boxplots INCLUDING n = 5", "fig08b_fewshot_validity_rates": "Runs/subjects meeting nominal coverage vs n",
    "fig09_temporal_drift": "Original drift figure (+ chrono − random difference)", "fig10_risk_coverage": "Per-dataset risk-coverage with operating points",
    "fig11_selective_subject_level": "Subject-level selective analysis (BCI illiteracy)", "fig12_forest_coverage": "Forest plot of coverage across methods",
    "fig13_per_subject_coverage": "Per-subject coverage with Wilson CIs", "fig14_reliability_vs_accuracy": "Coverage / set size / ECE vs accuracy",
    "per_subject_results": "One row per (dataset, pipeline, protocol, subject) with all metrics", "gamma_sweep": "gamma sweep per subject", "alpha_sweep": "alpha sweep per subject",
    "fewshot_per_run": "every (subject, strategy, n, seed) run", "fewshot_per_subject": "seed-averaged few-shot results per subject", "temporal_drift": "block-wise drift per subject",
    "selective_per_subject": "abstention diagnostics per subject", "subject_info": "trial counts per subject"}


def build_supplement(src, out, svm_found):
    sup = os.path.join(out, "supplementary"); idx = []
    for sub, patt in (("tables", ("tables", (".csv", ".tex"))), ("figures", ("figures", (".png", ".pdf"))), ("data", ("data", (".csv",))), ("original_summaries", ("paper", (".md", ".json")))):
        os.makedirs(os.path.join(sup, sub), exist_ok=True)
        d = os.path.join(src, patt[0])
        if not os.path.isdir(d): log(f"missing folder {d}", "WARN"); continue
        for fn in sorted(os.listdir(d)):
            if fn.endswith(patt[1]):
                shutil.copy2(os.path.join(d, fn), os.path.join(sup, sub, fn)); idx.append((sub, fn, DESC.get(os.path.splitext(fn)[0], "")))
    fb = os.path.join(src, "FEEDBACK_send_me.md")
    if os.path.exists(fb): shutil.copy2(fb, os.path.join(sup, "original_summaries", "FEEDBACK_send_me.md")); idx.append(("original_summaries", "FEEDBACK_send_me.md", "run log, checks, config of the full run"))
    t1 = os.path.join(src, "tables")
    for ext in (".csv", ".tex"):
        p = os.path.join(t1, "table1_matched_baseline" + ext)
        dst = os.path.join(out, "tables", "table1_matched_baseline" + ext)
        if os.path.exists(p) and not os.path.exists(dst): shutil.copy2(p, dst); BUILT.append("tables/table1_matched_baseline" + ext)   # keep the regenerated (column-fitting) version
    with open(os.path.join(sup, "NOTE_degenerate_n5.md"), "w", encoding="utf-8") as f:
        f.write("# Why n = 5 is not in the main text\n\nAt α = 0.10 the split-conformal threshold is the ⌈(n+1)(1−α)⌉-th smallest score. For n = 5 this is k = 6 > n, so the threshold is +∞: every prediction set is {0,1}, "
                "coverage is exactly 100 % and the set size exactly 2.00 regardless of the data. For n = 10, k = 10 = n, i.e. the maximum score is used (also conservative). "
                "Rows with n = 5 are kept in `tables/table3_fewshot.csv` and `figures/fig08_*` as degenerate references only.\n")
    if CHRONO_BAD:
        with open(os.path.join(sup, "NOTE_trial_order_invalid_chrono.md"), "w", encoding="utf-8") as f:
            f.write("# Chronological analyses are invalid for: " + ", ".join(sorted(CHRONO_BAD)) + "\n\nMOABB returns these trials grouped by class, so the first n stored trials contain a single class "
                    "(checked automatically from the covariance cache). 'Chronological few-shot', 'source control (chrono test)' and the within-session block (drift) analyses therefore measure class composition, not time. "
                    "The affected rows remain in the raw files for completeness but must NOT be interpreted: `tables/table3_fewshot.csv`, `tables/table7_min_n.csv`, `tables/stats_all_tests.csv` (family F4, contrasts with 'chrono'), "
                    "`data/fewshot_per_run.csv`, `data/fewshot_per_subject.csv`, `data/temporal_drift.csv`, `figures/fig08_*`, `figures/fig09_*`. Random few-shot, source-subsample control, WS and LOSO results are unaffected.\n")
    L = ["# Supplementary material index", "", "Everything produced by the full run is kept here; nothing was deleted.", "",
         "| folder | file | content |", "|---|---|---|"] + [f"| {a} | {b} | {c} |" for a, b, c in idx]
    L += ["", "## Notes", "", ("- **WARNING:** `NOTE_trial_order_invalid_chrono.md` lists files whose chronological rows are invalid." if CHRONO_BAD else "- Trial order verified as usable for chronological analyses."), "- `NOTE_degenerate_n5.md` explains why n = 5 is excluded from the main text.",
          "- **SVM:** " + ("SVM result files were found and copied." if svm_found else "no SVM output exists in the full run (the pipeline only fitted L2 logistic regression), so there is no SVM table here. If an SVM accuracy reference is wanted it must be added to the main experiment script and re-run.")]
    with open(os.path.join(sup, "README.md"), "w", encoding="utf-8") as f: f.write("\n".join(L))
    return len(idx)


def find_src(arg):
    cands = ([arg] if arg else []) + ["/content/drive/MyDrive/bci_cp_results", "/content/bci_cp_results", "bci_cp_results", os.path.join(os.getcwd(), "bci_cp_results")]
    for c in cands:
        if c and os.path.isdir(os.path.join(c, "data")): return os.path.abspath(c)
    if not os.path.isdir("/content/drive/MyDrive"):
        try:
            from google.colab import drive; drive.mount("/content/drive")
            for c in cands:
                if c and os.path.isdir(os.path.join(c, "data")): return os.path.abspath(c)
        except Exception: pass
    hits = glob.glob("/content/drive/MyDrive/*/bci_cp_results") + glob.glob("/content/drive/MyDrive/bci_cp_results*")
    for c in hits:
        if os.path.isdir(os.path.join(c, "data")): return c
    raise SystemExit("Could not find bci_cp_results. Mount Drive first or pass --src /path/to/bci_cp_results")


def rd(path, required=False):
    if os.path.exists(path): return pd.read_csv(path)
    (log if not required else (lambda m, l: (_ for _ in ()).throw(SystemExit(m))))(f"missing file {path}", "WARN" if not required else "ERR"); return None


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("--src"); ap.add_argument("--out"); ap.add_argument("--no-download", action="store_true")
    args, _ = ap.parse_known_args(argv)
    src = find_src(args.src); out = args.out or os.path.join(os.path.dirname(src.rstrip("/")), "for_journal")
    log(f"source : {src}"); log(f"output : {out}")
    if os.path.exists(out): shutil.rmtree(out)
    fdir, tdir = os.path.join(out, "figures"), os.path.join(out, "tables")
    for d in (fdir, tdir, os.path.join(out, "supplementary")): os.makedirs(d, exist_ok=True)
    set_style(); D = os.path.join(src, "data")
    main_df = rd(os.path.join(D, "per_subject_results.csv"), True)
    fss, fsr = rd(os.path.join(D, "fewshot_per_subject.csv")), rd(os.path.join(D, "fewshot_per_run.csv"))
    drift, alp, info = rd(os.path.join(D, "temporal_drift.csv")), rd(os.path.join(D, "alpha_sweep.csv")), rd(os.path.join(D, "subject_info.csv"))
    stats, nmin = rd(os.path.join(src, "tables", "stats_all_tests.csv")), rd(os.path.join(src, "tables", "table7_min_n.csv"))
    present = list(main_df.dataset.unique()); datasets = [d for d in ORDER if d in present] + sorted(d for d in present if d not in ORDER)
    log(f"datasets found: {datasets}; subjects: " + ", ".join(f"{d}={main_df[(main_df.dataset == d) & (main_df.pipeline == 'CSP') & (main_df.protocol == 'LOSO-full')].shape[0]}" for d in datasets))
    CHRONO_BAD.update(detect_chrono_invalid(src, datasets)); log(f"datasets with invalid chronological order: {sorted(CHRONO_BAD) or 'none'}")
    for c in ("std_cov", "mon_cov", "w_cov"):
        if c not in main_df: main_df[c] = np.nan
    if fss is not None: fss = fss[fss.n.isin(N_MAIN) | True]
    steps = [("fig1", lambda: fig1_ws_vs_loso(main_df, datasets, fdir)), ("fig2", lambda: fig2_zeroshot(main_df, datasets, fdir)),
             ("fig3", lambda: fig3_fewshot(main_df, fss, fsr, datasets, fdir)), ("fig4", lambda: fig4_drift(drift, datasets, fdir)),
             ("fig5", lambda: fig5_selective(main_df, alp, datasets, src, fdir))]
    for name, fn in steps:
        try: fn(); log(f"{name} done")
        except Exception as e: log(f"{name} FAILED: {type(e).__name__}: {e}\n{traceback.format_exc()[-1200:]}", "ERR")
    t2 = {}
    for name, fn in (("table1", lambda: table1_matched(main_df, datasets, tdir)), ("table2", lambda: table2_unified(main_df, datasets, tdir)), ("table3", lambda: table3_calibration(main_df, datasets, tdir)),
                     ("table4", lambda: table4_fewshot(fss, fsr, datasets, tdir)), ("table5", lambda: table5_selective(main_df, datasets, tdir))):
        try:
            r = fn(); log(f"{name} done")
            if name == "table2": t2 = r[1]
        except Exception as e: log(f"{name} FAILED: {type(e).__name__}: {e}\n{traceback.format_exc()[-1200:]}", "ERR")
    try: write_numbers(main_df, fss, fsr, drift, stats, info, nmin, t2, datasets, os.path.join(out, "paper_numbers_clean.md")); log("paper_numbers_clean.md done")
    except Exception as e: log(f"paper_numbers FAILED: {type(e).__name__}: {e}\n{traceback.format_exc()[-1500:]}", "ERR")
    svm = any("svm" in f.lower() for _, _, fs in os.walk(src) for f in fs)
    try: n = build_supplement(src, out, svm); log(f"supplementary: {n} files copied")
    except Exception as e: log(f"supplement FAILED: {type(e).__name__}: {e}", "ERR")
    for fn in sorted(glob.glob(os.path.join(tdir, "*.tex"))):
        txt = open(fn, encoding="utf-8").read(); bad_ch = sorted({c for c in txt if ord(c) > 127})
        log(f"LaTeX ASCII check {os.path.basename(fn)}: " + ("OK" if not bad_ch else f"NON-ASCII characters {bad_ch}"), "INFO" if not bad_ch else "WARN")
        if "supplement" in txt.lower(): log(f"{os.path.basename(fn)} mentions 'supplement'", "WARN")
    rep = ["# BUILD REPORT (send me this file if anything looks wrong)", "", f"- source: {src}", f"- datasets: {datasets}", "", "## Built files"] + [f"- {b}" for b in sorted(set(BUILT))] + ["", "## Log"] + LOG
    with open(os.path.join(out, "BUILD_REPORT.md"), "w", encoding="utf-8") as f: f.write("\n".join(rep))
    zp = os.path.join(os.path.dirname(out.rstrip("/")), "for_journal.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for root, _, fs in os.walk(out):
            for fn in fs: full = os.path.join(root, fn); z.write(full, os.path.join("for_journal", os.path.relpath(full, out)))
    log(f"FOLDER: {out}"); log(f"ZIP   : {zp}  ({os.path.getsize(zp) / 1e6:.1f} MB)")
    if not args.no_download:
        try:
            from google.colab import files; files.download(zp)
        except Exception: pass
    return out


if __name__ == "__main__":
    main()
