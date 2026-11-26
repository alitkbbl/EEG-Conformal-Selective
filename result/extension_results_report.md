# extension_results_report.md

Generated: 2026-11-26T11:49  |  total compute time over all invocations: 26.4 min  |  invocations: 4

## Header

**Library versions**

```
{
 "python": "3.13.18",
 "platform": "Linux-6.6.159+-x86_64-with-glibc2.39",
 "numpy": "2.4.6",
 "scipy": "1.16.3",
 "sklearn": "1.6.1",
 "pandas": "2.2.3",
 "matplotlib": "3.10.0",
 "torch": "2.14.1+cpu",
 "moabb": "1.7.2",
 "mne": "1.13.2",
 "cuda": "False"
}
```

**CONFIG (complete)**

```
MODE: "full"
OUT_DIR: null
USE_DRIVE: true
LEGACY_CACHE_DIR: null
FORCE_RECOMPUTE: false
CACHE_VERSION: "v1"
SEED: 42
ALPHA: 0.1
DATASETS: ["BNCI2014_002", "BNCI2014_001", "Cho2017"]
MAX_SUBJECTS: {}
EXCLUDE_SUBJECTS: {"Cho2017": "auto"}
QUICK_N_SUBJECTS: 4
FMIN: 8.0
FMAX: 30.0
RESAMPLE: 128
TMIN: null
TMAX: null
COV_RIDGE: 0.001
N_CSP_PAIRS: 3
LR_CS: [0.001, 0.01, 0.1, 1.0, 10.0, 100.0]
LR_CS_TS: [0.0001, 0.001, 0.01, 0.1, 1.0]
TS_ENABLED: true
TS_MAX_CHANNELS: 24
TS_CAP_THRESHOLD_TRIALS: 6000
TS_TRAIN_CAP_PER_SUBJ: 60
PROTO_MAX_TRIALS: 100
WS_REPEATS: 3
SIZE_MATCH_DRAWS: 100
GAMMA_MAIN: 2.0
THR_BASELINE: 0.9
UNDER_COV_MARGIN: 0.05
N_BOOT: 5000
PIPELINES: ["CSP", "EA-CSP", "TS"]
ALPHAS: [0.05, 0.1, 0.2]
UC_THRESHOLDS: [0.8, 0.85, 0.88]
PREFIX_N: [10, 20, 40, 80]
THEORY_N: [10, 20, 40, 80, 120, 160]
MIN_TEST: 20
N_SEEDS: 30
EA_FEWSHOT_N: [10, 20, 40]
NMIN_DELTAS: [0.05, 0.1]
NMIN_EPS: 0.05
NMIN_MAX: 3000
NMIN_FINITE_M: 100
CRC_R: [0.05, 0.1, 0.15]
CRC_GRID: [0.5, 1.0, 501]
SEL_PIPES: ["CSP", "EA-CSP", "TS"]
RC_GRID_PTS: 96
DR_FOLDS: 5
DR_C_GRID: [0.001, 0.01, 0.1, 1.0]
DR_CLIP_PCT: 99.0
TS_PCA_DIM: 16
DR_PROB_EPS: 1e-06
DR_SPACES: ["csp_raw", "csp_ea", "ts_raw", "ts_ea"]
DR_PIPE_SPACE: {"CSP": "csp_raw", "EA-CSP": "csp_ea", "TS": "ts_raw"}
EEG_DATASETS: ["BNCI2014_002", "BNCI2014_001"]
EEG_SEEDS: [1, 2, 3]
EEG_EPOCHS: 80
EEG_LR: 0.001
EEG_WD: 0.01
EEG_BATCH: 64
EEG_DROPOUT: 0.5
EEG_K: 4
EEG_F1: 8
EEG_D: 2
EEG_F2: 16
EEG_KERN: 64
REPRO_TOL: {"acc_pp": 1.0, "cov_pp": 1.0, "ece": 0.01, "size": 0.05, "uc_subjects": 1}
REFERENCE: {"BNCI2014_002": {"ws_acc": 77.7, "loso_acc": 64.0, "loso_ece": 0.152, "ws_cov": 90.9, "matched_cov": 91.1, "full_cov": 90.2, "full_size": 1.63, "full_uc": 4, "ea_cov": 89.2, "ts_cov": 90.3}, "BNCI2014_001": {"ws_acc": 77.7, "loso_acc": 69.5, "loso_ece": 0.089, "ws_cov": 91.3, "matched_cov": 91.9, "full_cov": 90.1, "full_size": 1.49, "full_uc": 2, "ea_cov": 90.8, "ts_cov": 90.6}, "Cho2017": {"ws_acc": 63.5, "loso_acc": 60.5, "loso_ece": 0.109, "ws_cov": 90.3, "matched_cov": 90.2, "full_cov": 90.0, "full_size": 1.69, "full_uc": 10, "ea_cov": 90.1, "ts_cov": 89.8}}
EXPECTED_N: 72
DPI: 300
```

**Seeds**: global SEED=42; few-shot RNG = default_rng([SEED, 202, subject, n, draw]); size-matched draws [SEED, 101, subject, draw]; domain cross-fitting [SEED, 404, subject]; EEGNet groups [SEED, 505, subject]; EEGNet training seeds [1, 2, 3].

**Subjects used**

- BNCI2014-002: N=14; subject ids [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]; trials/subject (median) 160; channels 15; MOABB BNCI2014_002, band 8.0-30.0 Hz, resample 128
- BNCI2014-001: N=9; subject ids [1, 2, 3, 4, 5, 6, 7, 8, 9]; trials/subject (median) 288; channels 22; MOABB BNCI2014_001, band 8.0-30.0 Hz, resample 128
- Cho2017: N=49; subject ids [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 47, 48, 50, 51, 52]; trials/subject (median) 200; channels 64; MOABB Cho2017, band 8.0-30.0 Hz, resample 128

**Conventions.** Subject = statistical unit; repeated draws/seeds are averaged within subject before any test. Paired two-sided Wilcoxon; Holm within the stated small family; bootstrap CIs resample subjects (B = 5000). Percent columns have 1 decimal, other numbers 3 significant digits. p < 0.001 is shown as '<0.001' with the exact value in the next column. Under-coverage = per-subject coverage < 1−α−0.05 (strict, float-safe). pp = percentage points.


## ۰. تست‌های صحت (Sanity)


### T0.1 — Sanity tests

| test | status | value | detail |
|---|---|---|---|
| Reproduce BNCI2014-002: WS accuracy (%) | PASS | 77.7 | manuscript 77.7; allowed \|Δ\| ≤ 1.0 |
| Reproduce BNCI2014-002: LOSO accuracy (%) | PASS | 64.0 | manuscript 64.0; allowed \|Δ\| ≤ 1.0 |
| Reproduce BNCI2014-002: LOSO ECE | PASS | 0.152 | manuscript 0.152; allowed \|Δ\| ≤ 0.01 |
| Reproduce BNCI2014-002: WS coverage (%) | PASS | 90.9 | manuscript 90.9; allowed \|Δ\| ≤ 1.0 |
| Reproduce BNCI2014-002: LOSO-matched coverage (%) | PASS | 91.1 | manuscript 91.1; allowed \|Δ\| ≤ 1.0 |
| Reproduce BNCI2014-002: LOSO-full coverage (%) | PASS | 90.2 | manuscript 90.2; allowed \|Δ\| ≤ 1.0 |
| Reproduce BNCI2014-002: LOSO-full set size | PASS | 1.63 | manuscript 1.63; allowed \|Δ\| ≤ 0.05 |
| Reproduce BNCI2014-002: LOSO-full #under-covered subjects | PASS | 4.00 | manuscript 4.00; allowed \|Δ\| ≤ 1 |
| Reproduce BNCI2014-002: EA+Standard coverage (%) | PASS | 89.2 | manuscript 89.2; allowed \|Δ\| ≤ 1.0 |
| Reproduce BNCI2014-002: TS+Standard coverage (%) | PASS | 90.3 | manuscript 90.3; allowed \|Δ\| ≤ 1.0 |
| Reproduce BNCI2014-001: WS accuracy (%) | PASS | 77.7 | manuscript 77.7; allowed \|Δ\| ≤ 1.0 |
| Reproduce BNCI2014-001: LOSO accuracy (%) | PASS | 69.5 | manuscript 69.5; allowed \|Δ\| ≤ 1.0 |
| Reproduce BNCI2014-001: LOSO ECE | PASS | 0.0888 | manuscript 0.089; allowed \|Δ\| ≤ 0.01 |
| Reproduce BNCI2014-001: WS coverage (%) | PASS | 91.3 | manuscript 91.3; allowed \|Δ\| ≤ 1.0 |
| Reproduce BNCI2014-001: LOSO-matched coverage (%) | PASS | 91.9 | manuscript 91.9; allowed \|Δ\| ≤ 1.0 |
| Reproduce BNCI2014-001: LOSO-full coverage (%) | PASS | 90.1 | manuscript 90.1; allowed \|Δ\| ≤ 1.0 |
| Reproduce BNCI2014-001: LOSO-full set size | PASS | 1.49 | manuscript 1.49; allowed \|Δ\| ≤ 0.05 |
| Reproduce BNCI2014-001: LOSO-full #under-covered subjects | PASS | 2.00 | manuscript 2.00; allowed \|Δ\| ≤ 1 |
| Reproduce BNCI2014-001: EA+Standard coverage (%) | PASS | 90.8 | manuscript 90.8; allowed \|Δ\| ≤ 1.0 |
| Reproduce BNCI2014-001: TS+Standard coverage (%) | PASS | 90.6 | manuscript 90.6; allowed \|Δ\| ≤ 1.0 |
| Reproduce Cho2017: WS accuracy (%) | PASS | 63.5 | manuscript 63.5; allowed \|Δ\| ≤ 1.0 |
| Reproduce Cho2017: LOSO accuracy (%) | PASS | 60.5 | manuscript 60.5; allowed \|Δ\| ≤ 1.0 |
| Reproduce Cho2017: LOSO ECE | PASS | 0.109 | manuscript 0.109; allowed \|Δ\| ≤ 0.01 |
| Reproduce Cho2017: WS coverage (%) | PASS | 90.3 | manuscript 90.3; allowed \|Δ\| ≤ 1.0 |
| Reproduce Cho2017: LOSO-matched coverage (%) | PASS | 90.2 | manuscript 90.2; allowed \|Δ\| ≤ 1.0 |
| Reproduce Cho2017: LOSO-full coverage (%) | PASS | 90.0 | manuscript 90.0; allowed \|Δ\| ≤ 1.0 |
| Reproduce Cho2017: LOSO-full set size | PASS | 1.69 | manuscript 1.69; allowed \|Δ\| ≤ 0.05 |
| Reproduce Cho2017: LOSO-full #under-covered subjects | PASS | 10.0 | manuscript 10.0; allowed \|Δ\| ≤ 1 |
| Reproduce Cho2017: EA+Standard coverage (%) | PASS | 90.1 | manuscript 90.1; allowed \|Δ\| ≤ 1.0 |
| Reproduce Cho2017: TS+Standard coverage (%) | PASS | 89.8 | manuscript 89.8; allowed \|Δ\| ≤ 1.0 |
| Beta(10,1): P(Cov<0.85), n=10, α=0.1 | PASS | 0.1969 | 0.85^10 = 0.1969 |
| Stable n_min(α=0.10, ε=0.05): δ=0.10 ≈ 60, δ=0.05 ≈ 100 (accepted 95–115) | PASS | 60 / 110 |  |
| Weighted-CP with uniform weights = Standard CP (synthetic scores) | PASS | 0 mismatching set entries | 15 (n, α) configurations |
| Weighted-CP uniform = Standard CP (real targets, all pipelines) | PASS | 0 mismatching entries | 72 target subjects |
| ESS ∈ [1, n_src] | PASS | ESS/n_src ∈ [0.0122, 0.986] |  |
| Density-ratio weights non-negative | PASS | 0 subjects with negative weight |  |
| Cross-fitting: no point weighted by a classifier trained on it; every point scored exactly once | PASS | violations=0, unscored points=0 | 2155232 point-scorings checked |
| Singleton-CP ≡ threshold on max p̂ (target + calibration points) | PASS | max difference: 0 mismatching decisions | 216 (subject, pipeline) pairs |
| CRC: calibration empirical bound ≤ r at τ̂ | PASS | 0 violations | τ̂ = ∞ (no feasible τ) in 0 of 648 cases |
| Temperature scaling keeps binary CP sets identical (synthetic logits) | PASS | 0 mismatching set entries |  |
| Temperature scaling keeps CP sets identical (real models) | PASS | 0 mismatching set entries | 46 (subject, model) pairs |
| No leakage: held-out subject never in the training set of CSP / LR / EEGNet (structural check per fit) | PASS | violations=0 | 0 fits checked; LOSO scores loaded from the legacy cache were not re-verified. Scaler/PCA/CSP/tangent reference (Section 4) and temperature (Section 5) are fitted on source data only by construction; the unlabeled target trials enter only EA and the domain classifier. |
| Independent subjects N = 72 (14 + 9 + 49) | PASS | 72 |  |

**Summary: 43 PASS, 0 FAIL, 0 SKIPPED.**


## ۱. حساسیت و اصلاحات آماری (Section 1)


### T1.1 — Per-subject coverage tail behaviour (Standard CP, α = 0.10, nominal 90%)

_Cov = per-subject empirical coverage; protocol WS = within-subject, LOSO-matched = size-matched calibration (100 draws averaged per subject), LOSO-full = full source calibration. CI = exact Clopper–Pearson 95%. Rates are subject-level (one indicator per subject)._

| pipeline | dataset | protocol | N | Cov mean ± SD (%) | min (%) | q05 (%) | q10 (%) | under-cov < 80%  rate (k/N) [CP 95% CI] | under-cov < 85%  rate (k/N) [CP 95% CI] | under-cov < 88%  rate (k/N) [CP 95% CI] |
|---|---|---|---|---|---|---|---|---|---|---|
| CSP | BNCI2014-002 | WS | 14 | 90.9 ± 1.2 | 87.5 | 89.0 | 89.9 | 0.0% (0/14) [0.0, 23.2] | 0.0% (0/14) [0.0, 23.2] | 7.1% (1/14) [0.2, 33.9] |
| CSP | BNCI2014-002 | LOSO-matched | 14 | 91.1 ± 11.1 | 67.9 | 70.8 | 74.4 | 28.6% (4/14) [8.4, 58.1] | 28.6% (4/14) [8.4, 58.1] | 28.6% (4/14) [8.4, 58.1] |
| CSP | BNCI2014-002 | LOSO-full | 14 | 90.2 ± 12.7 | 68.1 | 68.9 | 70.5 | 28.6% (4/14) [8.4, 58.1] | 28.6% (4/14) [8.4, 58.1] | 28.6% (4/14) [8.4, 58.1] |
| CSP | BNCI2014-001 | WS | 9 | 91.3 ± 1.3 | 88.8 | 89.5 | 90.3 | 0.0% (0/9) [0.0, 33.6] | 0.0% (0/9) [0.0, 33.6] | 0.0% (0/9) [0.0, 33.6] |
| CSP | BNCI2014-001 | LOSO-matched | 9 | 91.9 ± 6.2 | 78.7 | 81.8 | 84.8 | 11.1% (1/9) [0.3, 48.2] | 11.1% (1/9) [0.3, 48.2] | 22.2% (2/9) [2.8, 60.0] |
| CSP | BNCI2014-001 | LOSO-full | 9 | 90.1 ± 7.0 | 76.0 | 79.0 | 81.9 | 11.1% (1/9) [0.3, 48.2] | 22.2% (2/9) [2.8, 60.0] | 33.3% (3/9) [7.5, 70.1] |
| CSP | Cho2017 | WS | 49 | 90.3 ± 1.3 | 87.8 | 88.2 | 88.7 | 0.0% (0/49) [0.0, 7.3] | 0.0% (0/49) [0.0, 7.3] | 4.1% (2/49) [0.5, 14.0] |
| CSP | Cho2017 | LOSO-matched | 49 | 90.2 ± 11.0 | 52.8 | 68.1 | 79.2 | 10.2% (5/49) [3.4, 22.2] | 20.4% (10/49) [10.2, 34.3] | 26.5% (13/49) [14.9, 41.1] |
| CSP | Cho2017 | LOSO-full | 49 | 90.0 ± 12.0 | 50.5 | 63.7 | 78.3 | 10.2% (5/49) [3.4, 22.2] | 20.4% (10/49) [10.2, 34.3] | 28.6% (14/49) [16.6, 43.3] |
| CSP | ALL (pooled) | WS | 72 | 90.6 ± 1.3 | 87.5 | 88.3 | 88.8 | 0.0% (0/72) [0.0, 5.0] | 0.0% (0/72) [0.0, 5.0] | 4.2% (3/72) [0.9, 11.7] |
| CSP | ALL (pooled) | LOSO-matched | 72 | 90.5 ± 10.5 | 52.8 | 68.1 | 78.7 | 13.9% (10/72) [6.9, 24.1] | 20.8% (15/72) [12.2, 32.0] | 26.4% (19/72) [16.7, 38.1] |
| CSP | ALL (pooled) | LOSO-full | 72 | 90.0 ± 11.5 | 50.5 | 65.5 | 73.2 | 13.9% (10/72) [6.9, 24.1] | 22.2% (16/72) [13.3, 33.6] | 29.2% (21/72) [19.0, 41.1] |
| EA-CSP | BNCI2014-002 | WS | 14 | 91.1 ± 1.1 | 89.6 | 89.6 | 89.6 | 0.0% (0/14) [0.0, 23.2] | 0.0% (0/14) [0.0, 23.2] | 0.0% (0/14) [0.0, 23.2] |
| EA-CSP | BNCI2014-002 | LOSO-matched | 14 | 90.3 ± 14.7 | 56.0 | 57.2 | 65.9 | 14.3% (2/14) [1.8, 42.8] | 21.4% (3/14) [4.7, 50.8] | 21.4% (3/14) [4.7, 50.8] |
| EA-CSP | BNCI2014-002 | LOSO-full | 14 | 89.2 ± 17.0 | 50.6 | 51.4 | 60.1 | 21.4% (3/14) [4.7, 50.8] | 21.4% (3/14) [4.7, 50.8] | 21.4% (3/14) [4.7, 50.8] |
| EA-CSP | BNCI2014-001 | WS | 9 | 91.1 ± 0.8 | 89.9 | 90.1 | 90.3 | 0.0% (0/9) [0.0, 33.6] | 0.0% (0/9) [0.0, 33.6] | 0.0% (0/9) [0.0, 33.6] |
| EA-CSP | BNCI2014-001 | LOSO-matched | 9 | 91.9 ± 5.9 | 84.5 | 84.9 | 85.4 | 0.0% (0/9) [0.0, 33.6] | 11.1% (1/9) [0.3, 48.2] | 44.4% (4/9) [13.7, 78.8] |
| EA-CSP | BNCI2014-001 | LOSO-full | 9 | 90.8 ± 6.7 | 82.3 | 82.4 | 82.6 | 0.0% (0/9) [0.0, 33.6] | 22.2% (2/9) [2.8, 60.0] | 44.4% (4/9) [13.7, 78.8] |
| EA-CSP | Cho2017 | WS | 49 | 90.1 ± 1.3 | 87.2 | 87.8 | 88.7 | 0.0% (0/49) [0.0, 7.3] | 0.0% (0/49) [0.0, 7.3] | 6.1% (3/49) [1.3, 16.9] |
| EA-CSP | Cho2017 | LOSO-matched | 49 | 90.4 ± 6.3 | 65.5 | 81.5 | 82.3 | 4.1% (2/49) [0.5, 14.0] | 20.4% (10/49) [10.2, 34.3] | 28.6% (14/49) [16.6, 43.3] |
| EA-CSP | Cho2017 | LOSO-full | 49 | 90.1 ± 6.8 | 63.0 | 79.9 | 81.5 | 6.1% (3/49) [1.3, 16.9] | 20.4% (10/49) [10.2, 34.3] | 28.6% (14/49) [16.6, 43.3] |
| EA-CSP | ALL (pooled) | WS | 72 | 90.4 ± 1.3 | 87.2 | 88.5 | 88.8 | 0.0% (0/72) [0.0, 5.0] | 0.0% (0/72) [0.0, 5.0] | 4.2% (3/72) [0.9, 11.7] |
| EA-CSP | ALL (pooled) | LOSO-matched | 72 | 90.6 ± 8.4 | 56.0 | 80.3 | 82.5 | 5.6% (4/72) [1.5, 13.6] | 19.4% (14/72) [11.1, 30.5] | 29.2% (21/72) [19.0, 41.1] |
| EA-CSP | ALL (pooled) | LOSO-full | 72 | 90.0 ± 9.4 | 50.6 | 79.2 | 81.5 | 8.3% (6/72) [3.1, 17.3] | 20.8% (15/72) [12.2, 32.0] | 29.2% (21/72) [19.0, 41.1] |
| TS | BNCI2014-002 | WS | 14 | 90.9 ± 0.6 | 89.4 | 89.9 | 90.3 | 0.0% (0/14) [0.0, 23.2] | 0.0% (0/14) [0.0, 23.2] | 0.0% (0/14) [0.0, 23.2] |
| TS | BNCI2014-002 | LOSO-matched | 14 | 91.1 ± 15.1 | 50.0 | 58.0 | 71.3 | 14.3% (2/14) [1.8, 42.8] | 14.3% (2/14) [1.8, 42.8] | 14.3% (2/14) [1.8, 42.8] |
| TS | BNCI2014-002 | LOSO-full | 14 | 90.3 ± 17.3 | 50.0 | 50.0 | 62.4 | 14.3% (2/14) [1.8, 42.8] | 14.3% (2/14) [1.8, 42.8] | 14.3% (2/14) [1.8, 42.8] |
| TS | BNCI2014-001 | WS | 9 | 91.9 ± 0.7 | 90.7 | 90.8 | 90.8 | 0.0% (0/9) [0.0, 33.6] | 0.0% (0/9) [0.0, 33.6] | 0.0% (0/9) [0.0, 33.6] |
| TS | BNCI2014-001 | LOSO-matched | 9 | 92.2 ± 10.4 | 65.8 | 75.4 | 85.0 | 11.1% (1/9) [0.3, 48.2] | 11.1% (1/9) [0.3, 48.2] | 11.1% (1/9) [0.3, 48.2] |
| TS | BNCI2014-001 | LOSO-full | 9 | 90.6 ± 11.5 | 61.8 | 72.2 | 82.6 | 11.1% (1/9) [0.3, 48.2] | 11.1% (1/9) [0.3, 48.2] | 22.2% (2/9) [2.8, 60.0] |
| TS | Cho2017 | WS | 49 | 90.3 ± 1.0 | 87.7 | 88.9 | 89.2 | 0.0% (0/49) [0.0, 7.3] | 0.0% (0/49) [0.0, 7.3] | 2.0% (1/49) [0.1, 10.9] |
| TS | Cho2017 | LOSO-matched | 49 | 90.2 ± 6.2 | 69.8 | 78.1 | 82.6 | 6.1% (3/49) [1.3, 16.9] | 16.3% (8/49) [7.3, 29.7] | 30.6% (15/49) [18.3, 45.4] |
| TS | Cho2017 | LOSO-full | 49 | 89.8 ± 6.9 | 66.5 | 75.7 | 80.3 | 10.2% (5/49) [3.4, 22.2] | 14.3% (7/49) [5.9, 27.2] | 28.6% (14/49) [16.6, 43.3] |
| TS | ALL (pooled) | WS | 72 | 90.6 ± 1.1 | 87.7 | 89.1 | 89.2 | 0.0% (0/72) [0.0, 5.0] | 0.0% (0/72) [0.0, 5.0] | 1.4% (1/72) [0.0, 7.5] |
| TS | ALL (pooled) | LOSO-matched | 72 | 90.6 ± 9.0 | 50.0 | 72.9 | 81.2 | 8.3% (6/72) [3.1, 17.3] | 15.3% (11/72) [7.9, 25.7] | 25.0% (18/72) [15.5, 36.6] |
| TS | ALL (pooled) | LOSO-full | 72 | 90.0 ± 10.1 | 50.0 | 69.5 | 79.6 | 11.1% (8/72) [4.9, 20.7] | 13.9% (10/72) [6.9, 24.1] | 25.0% (18/72) [15.5, 36.6] |


### T1.2 — Table-I analogue for α ∈ {0.05, 0.10, 0.20} (CSP pipeline, Standard CP)

_Under-coverage threshold is 1−α−0.05 (0.90, 0.85, 0.75)._

| dataset | α | nominal (%) | protocol | N | Cov mean ± SD (%) | SD of Cov (pp) | \|Cov−(1−α)\| mean ± SD (pp) | Set size mean ± SD | under-cov (< 1−α−5pp) rate (k/N) [CP CI] |
|---|---|---|---|---|---|---|---|---|---|
| BNCI2014-002 | 0.05 | 95 | WS | 14 | 97.1 ± 1.1 | 1.1 | 2.1 ± 1.1 | 1.61 ± 0.254 | 0.0% (0/14) [0.0, 23.2] |
| BNCI2014-002 | 0.05 | 95 | LOSO-matched | 14 | 96.2 ± 7.8 | 7.8 | 5.6 ± 5.3 | 1.86 ± 0.174 | 14.3% (2/14) [1.8, 42.8] |
| BNCI2014-002 | 0.05 | 95 | LOSO-full | 14 | 95.4 ± 9.5 | 9.5 | 6.5 ± 6.7 | 1.82 ± 0.24 | 14.3% (2/14) [1.8, 42.8] |
| BNCI2014-002 | 0.1 | 90 | WS | 14 | 90.9 ± 1.2 | 1.2 | 1.2 ± 0.8 | 1.34 ± 0.253 | 0.0% (0/14) [0.0, 23.2] |
| BNCI2014-002 | 0.1 | 90 | LOSO-matched | 14 | 91.1 ± 11.1 | 11.1 | 9.7 ± 4.8 | 1.67 ± 0.253 | 28.6% (4/14) [8.4, 58.1] |
| BNCI2014-002 | 0.1 | 90 | LOSO-full | 14 | 90.2 ± 12.7 | 12.7 | 11.0 ± 5.6 | 1.63 ± 0.292 | 28.6% (4/14) [8.4, 58.1] |
| BNCI2014-002 | 0.2 | 80 | WS | 14 | 81.5 ± 1.9 | 1.9 | 1.9 ± 1.4 | 1.11 ± 0.214 | 0.0% (0/14) [0.0, 23.2] |
| BNCI2014-002 | 0.2 | 80 | LOSO-matched | 14 | 82.4 ± 14.8 | 14.8 | 13.1 ± 6.3 | 1.42 ± 0.248 | 28.6% (4/14) [8.4, 58.1] |
| BNCI2014-002 | 0.2 | 80 | LOSO-full | 14 | 80.8 ± 15.9 | 15.9 | 13.1 ± 8.4 | 1.37 ± 0.245 | 28.6% (4/14) [8.4, 58.1] |
| BNCI2014-001 | 0.05 | 95 | WS | 9 | 96.3 ± 1.0 | 1.0 | 1.4 ± 0.8 | 1.52 ± 0.337 | 0.0% (0/9) [0.0, 33.6] |
| BNCI2014-001 | 0.05 | 95 | LOSO-matched | 9 | 96.8 ± 3.7 | 3.7 | 3.6 ± 1.6 | 1.74 ± 0.182 | 11.1% (1/9) [0.3, 48.2] |
| BNCI2014-001 | 0.05 | 95 | LOSO-full | 9 | 95.6 ± 4.9 | 4.9 | 3.9 ± 2.7 | 1.65 ± 0.217 | 22.2% (2/9) [2.8, 60.0] |
| BNCI2014-001 | 0.1 | 90 | WS | 9 | 91.3 ± 1.3 | 1.3 | 1.6 ± 0.8 | 1.34 ± 0.323 | 0.0% (0/9) [0.0, 33.6] |
| BNCI2014-001 | 0.1 | 90 | LOSO-matched | 9 | 91.9 ± 6.2 | 6.2 | 5.2 ± 3.5 | 1.55 ± 0.216 | 11.1% (1/9) [0.3, 48.2] |
| BNCI2014-001 | 0.1 | 90 | LOSO-full | 9 | 90.1 ± 7.0 | 7.0 | 5.4 ± 4.0 | 1.49 ± 0.212 | 22.2% (2/9) [2.8, 60.0] |
| BNCI2014-001 | 0.2 | 80 | WS | 9 | 80.6 ± 0.9 | 0.9 | 0.9 ± 0.6 | 1.10 ± 0.284 | 0.0% (0/9) [0.0, 33.6] |
| BNCI2014-001 | 0.2 | 80 | LOSO-matched | 9 | 81.5 ± 9.0 | 9.0 | 7.5 ± 4.5 | 1.27 ± 0.133 | 33.3% (3/9) [7.5, 70.1] |
| BNCI2014-001 | 0.2 | 80 | LOSO-full | 9 | 79.5 ± 10.0 | 10.0 | 8.1 ± 5.1 | 1.23 ± 0.109 | 33.3% (3/9) [7.5, 70.1] |
| Cho2017 | 0.05 | 95 | WS | 49 | 95.1 ± 1.1 | 1.1 | 0.9 ± 0.6 | 1.75 ± 0.206 | 0.0% (0/49) [0.0, 7.3] |
| Cho2017 | 0.05 | 95 | LOSO-matched | 49 | 95.0 ± 7.9 | 7.9 | 4.9 ± 6.2 | 1.85 ± 0.167 | 10.2% (5/49) [3.4, 22.2] |
| Cho2017 | 0.05 | 95 | LOSO-full | 49 | 94.9 ± 9.5 | 9.5 | 5.7 ± 7.5 | 1.85 ± 0.197 | 12.2% (6/49) [4.6, 24.8] |
| Cho2017 | 0.1 | 90 | WS | 49 | 90.3 ± 1.3 | 1.3 | 1.1 ± 0.8 | 1.61 ± 0.220 | 0.0% (0/49) [0.0, 7.3] |
| Cho2017 | 0.1 | 90 | LOSO-matched | 49 | 90.2 ± 11.0 | 11.0 | 7.8 ± 7.7 | 1.70 ± 0.22 | 20.4% (10/49) [10.2, 34.3] |
| Cho2017 | 0.1 | 90 | LOSO-full | 49 | 90.0 ± 12.0 | 12.0 | 8.7 ± 8.3 | 1.69 ± 0.243 | 20.4% (10/49) [10.2, 34.3] |
| Cho2017 | 0.2 | 80 | WS | 49 | 80.5 ± 1.5 | 1.5 | 1.2 ± 1.0 | 1.37 ± 0.218 | 0.0% (0/49) [0.0, 7.3] |
| Cho2017 | 0.2 | 80 | LOSO-matched | 49 | 80.5 ± 12.4 | 12.4 | 9.9 ± 7.3 | 1.45 ± 0.202 | 28.6% (14/49) [16.6, 43.3] |
| Cho2017 | 0.2 | 80 | LOSO-full | 49 | 80.2 ± 13.0 | 13.0 | 10.4 ± 7.5 | 1.43 ± 0.209 | 28.6% (14/49) [16.6, 43.3] |
| ALL (pooled) | 0.05 | 95 | WS | 72 | 95.6 ± 1.4 | 1.4 | 1.2 ± 0.9 | 1.69 ± 0.246 | 0.0% (0/72) [0.0, 5.0] |
| ALL (pooled) | 0.05 | 95 | LOSO-matched | 72 | 95.5 ± 7.5 | 7.5 | 4.9 ± 5.6 | 1.84 ± 0.172 | 11.1% (8/72) [4.9, 20.7] |
| ALL (pooled) | 0.05 | 95 | LOSO-full | 72 | 95.1 ± 8.9 | 8.9 | 5.7 ± 6.9 | 1.82 ± 0.215 | 13.9% (10/72) [6.9, 24.1] |
| ALL (pooled) | 0.1 | 90 | WS | 72 | 90.6 ± 1.3 | 1.3 | 1.2 ± 0.8 | 1.52 ± 0.269 | 0.0% (0/72) [0.0, 5.0] |
| ALL (pooled) | 0.1 | 90 | LOSO-matched | 72 | 90.5 ± 10.5 | 10.5 | 7.9 ± 6.9 | 1.68 ± 0.229 | 20.8% (15/72) [12.2, 32.0] |
| ALL (pooled) | 0.1 | 90 | LOSO-full | 72 | 90.0 ± 11.5 | 11.5 | 8.7 ± 7.5 | 1.65 ± 0.255 | 22.2% (16/72) [13.3, 33.6] |
| ALL (pooled) | 0.2 | 80 | WS | 72 | 80.7 ± 1.5 | 1.5 | 1.3 ± 1.1 | 1.28 ± 0.255 | 0.0% (0/72) [0.0, 5.0] |
| ALL (pooled) | 0.2 | 80 | LOSO-matched | 72 | 81.0 ± 12.4 | 12.4 | 10.3 ± 6.9 | 1.42 ± 0.210 | 29.2% (21/72) [19.0, 41.1] |
| ALL (pooled) | 0.2 | 80 | LOSO-full | 72 | 80.2 ± 13.1 | 13.1 | 10.6 ± 7.5 | 1.39 ± 0.215 | 29.2% (21/72) [19.0, 41.1] |


### T1.3 — Table-II analogue for α ∈ {0.05, 0.10, 0.20} (LOSO-full; p-values: paired Wilcoxon on |Cov−(1−α)| vs Standard CP)

_Holm family = the 4 non-Standard methods within (dataset, α). The heuristic covariance weighting is kept only as a negative-result row; it is superseded by the density-ratio weighting of Section 4._

| dataset | α | method | N | Cov mean ± SD (%) | \|Cov−(1−α)\| mean ± SD (pp) | class gap (pp) | Set size | under-cov rate (k/N) | p_raw vs Standard | p_holm vs Standard |
|---|---|---|---|---|---|---|---|---|---|---|
| BNCI2014-002 | 0.05 | Standard CP | 14 | 95.4 ± 9.5 | 6.5 ± 6.7 | 11.0 ± 16.1 | 1.82 ± 0.24 | 14.3% (2/14) | — | — |
| BNCI2014-002 | 0.05 | Cov-weighted CP (heuristic) | 14 | 95.2 ± 9.2 | 6.1 ± 6.7 | 10.8 ± 15.6 | 1.80 ± 0.234 | 14.3% (2/14) | 0.131 | 0.435 |
| BNCI2014-002 | 0.05 | Mondrian CP | 14 | 94.7 ± 9.4 | 6.0 ± 7.0 | 11.3 ± 16.0 | 1.78 ± 0.237 | 14.3% (2/14) | 0.109 | 0.435 |
| BNCI2014-002 | 0.05 | EA + Standard CP | 14 | 92.9 ± 16.1 | 9.3 ± 13.0 | 16.2 ± 28.8 | 1.76 ± 0.341 | 14.3% (2/14) | 0.575 | 0.575 |
| BNCI2014-002 | 0.05 | TS + Standard CP | 14 | 93.1 ± 17.1 | 10.2 ± 13.6 | 17.1 ± 30.7 | 1.83 ± 0.349 | 14.3% (2/14) | 0.154 | 0.435 |
| BNCI2014-002 | 0.1 | Standard CP | 14 | 90.2 ± 12.7 | 11.0 ± 5.6 | 20.6 ± 18.0 | 1.63 ± 0.292 | 28.6% (4/14) | — | — |
| BNCI2014-002 | 0.1 | Cov-weighted CP (heuristic) | 14 | 89.9 ± 13.2 | 11.3 ± 6.0 | 21.2 ± 19.1 | 1.62 ± 0.311 | 28.6% (4/14) | 0.61 | 1.00 |
| BNCI2014-002 | 0.1 | Mondrian CP | 14 | 89.5 ± 14.4 | 12.2 ± 6.9 | 22.4 ± 21.1 | 1.62 ± 0.324 | 28.6% (4/14) | 0.173 | 0.693 |
| BNCI2014-002 | 0.1 | EA + Standard CP | 14 | 89.2 ± 17.0 | 11.8 ± 11.8 | 20.3 ± 27.9 | 1.54 ± 0.361 | 21.4% (3/14) | 0.675 | 1.00 |
| BNCI2014-002 | 0.1 | TS + Standard CP | 14 | 90.3 ± 17.3 | 11.7 ± 12.3 | 21.2 ± 29.1 | 1.67 ± 0.328 | 14.3% (2/14) | 0.362 | 1.00 |
| BNCI2014-002 | 0.2 | Standard CP | 14 | 80.8 ± 15.9 | 13.1 ± 8.4 | 31.0 ± 21.6 | 1.37 ± 0.245 | 28.6% (4/14) | — | — |
| BNCI2014-002 | 0.2 | Cov-weighted CP (heuristic) | 14 | 80.8 ± 16.2 | 13.5 ± 8.1 | 31.2 ± 22.2 | 1.37 ± 0.258 | 28.6% (4/14) | 0.282 | 0.845 |
| BNCI2014-002 | 0.2 | Mondrian CP | 14 | 80.6 ± 17.4 | 14.8 ± 8.3 | 32.1 ± 23.8 | 1.37 ± 0.269 | 35.7% (5/14) | 0.0184 | 0.0735 |
| BNCI2014-002 | 0.2 | EA + Standard CP | 14 | 80.4 ± 15.5 | 12.0 ± 9.3 | 23.2 ± 23.3 | 1.20 ± 0.211 | 21.4% (3/14) | 0.600 | 0.845 |
| BNCI2014-002 | 0.2 | TS + Standard CP | 14 | 81.0 ± 14.7 | 10.9 ± 9.4 | 29.3 ± 22.0 | 1.39 ± 0.222 | 21.4% (3/14) | 0.401 | 0.845 |
| BNCI2014-001 | 0.05 | Standard CP | 9 | 95.6 ± 4.9 | 3.9 ± 2.7 | 7.4 ± 7.0 | 1.65 ± 0.217 | 22.2% (2/9) | — | — |
| BNCI2014-001 | 0.05 | Cov-weighted CP (heuristic) | 9 | 95.2 ± 5.1 | 3.9 ± 3.0 | 7.6 ± 7.5 | 1.64 ± 0.224 | 22.2% (2/9) | 0.656 | 1.00 |
| BNCI2014-001 | 0.05 | Mondrian CP | 9 | 95.7 ± 5.0 | 4.2 ± 2.5 | 7.3 ± 6.6 | 1.66 ± 0.221 | 22.2% (2/9) | 0.359 | 1.00 |
| BNCI2014-001 | 0.05 | EA + Standard CP | 9 | 95.4 ± 4.0 | 3.4 ± 1.6 | 4.3 ± 1.2 | 1.63 ± 0.169 | 11.1% (1/9) | 0.938 | 1.00 |
| BNCI2014-001 | 0.05 | TS + Standard CP | 9 | 95.7 ± 8.8 | 5.8 ± 6.4 | 10.0 ± 15.0 | 1.74 ± 0.197 | 11.1% (1/9) | 0.25 | 1.00 |
| BNCI2014-001 | 0.1 | Standard CP | 9 | 90.1 ± 7.0 | 5.4 ± 4.0 | 12.7 ± 9.8 | 1.49 ± 0.212 | 22.2% (2/9) | — | — |
| BNCI2014-001 | 0.1 | Cov-weighted CP (heuristic) | 9 | 89.7 ± 7.1 | 5.6 ± 4.0 | 13.0 ± 10.1 | 1.48 ± 0.215 | 22.2% (2/9) | 0.688 | 1.00 |
| BNCI2014-001 | 0.1 | Mondrian CP | 9 | 90.0 ± 7.4 | 6.0 ± 3.7 | 13.1 ± 8.9 | 1.49 ± 0.219 | 22.2% (2/9) | 0.312 | 1.00 |
| BNCI2014-001 | 0.1 | EA + Standard CP | 9 | 90.8 ± 6.7 | 6.0 ± 2.2 | 8.1 ± 1.3 | 1.44 ± 0.151 | 22.2% (2/9) | 0.359 | 1.00 |
| BNCI2014-001 | 0.1 | TS + Standard CP | 9 | 90.6 ± 11.5 | 7.4 ± 8.4 | 15.0 ± 19.5 | 1.56 ± 0.216 | 11.1% (1/9) | 0.570 | 1.00 |
| BNCI2014-001 | 0.2 | Standard CP | 9 | 79.5 ± 10.0 | 8.1 ± 5.1 | 20.5 ± 11.6 | 1.23 ± 0.109 | 33.3% (3/9) | — | — |
| BNCI2014-001 | 0.2 | Cov-weighted CP (heuristic) | 9 | 79.0 ± 10.0 | 8.0 ± 5.3 | 20.8 ± 11.7 | 1.21 ± 0.11 | 33.3% (3/9) | 0.391 | 1.00 |
| BNCI2014-001 | 0.2 | Mondrian CP | 9 | 80.3 ± 9.7 | 7.7 ± 5.1 | 19.6 ± 10.4 | 1.23 ± 0.126 | 33.3% (3/9) | 0.547 | 1.00 |
| BNCI2014-001 | 0.2 | EA + Standard CP | 9 | 80.1 ± 13.2 | 10.5 ± 7.2 | 14.7 ± 7.5 | 1.14 ± 0.06 | 33.3% (3/9) | 0.203 | 0.812 |
| BNCI2014-001 | 0.2 | TS + Standard CP | 9 | 80.6 ± 12.7 | 9.2 ± 8.2 | 23.3 ± 20.2 | 1.28 ± 0.141 | 22.2% (2/9) | 0.945 | 1.00 |
| Cho2017 | 0.05 | Standard CP | 49 | 94.9 ± 9.5 | 5.7 ± 7.5 | 10.5 ± 16.6 | 1.85 ± 0.197 | 12.2% (6/49) | — | — |
| Cho2017 | 0.05 | Cov-weighted CP (heuristic) | 49 | 94.8 ± 9.5 | 5.7 ± 7.5 | 10.6 ± 16.6 | 1.84 ± 0.198 | 14.3% (7/49) | 0.751 | 1.00 |
| Cho2017 | 0.05 | Mondrian CP | 49 | 94.7 ± 10.0 | 6.0 ± 8.0 | 11.0 ± 17.7 | 1.84 ± 0.205 | 12.2% (6/49) | 0.733 | 1.00 |
| Cho2017 | 0.05 | EA + Standard CP | 49 | 95.1 ± 4.9 | 3.5 ± 3.3 | 5.0 ± 3.7 | 1.76 ± 0.145 | 12.2% (6/49) | 0.00667 | 0.0267 |
| Cho2017 | 0.05 | TS + Standard CP | 49 | 94.9 ± 4.9 | 3.7 ± 3.2 | 8.2 ± 7.6 | 1.80 ± 0.122 | 12.2% (6/49) | 0.0121 | 0.0362 |
| Cho2017 | 0.1 | Standard CP | 49 | 90.0 ± 12.0 | 8.7 ± 8.3 | 17.9 ± 19.2 | 1.69 ± 0.243 | 20.4% (10/49) | — | — |
| Cho2017 | 0.1 | Cov-weighted CP (heuristic) | 49 | 89.7 ± 12.1 | 8.7 ± 8.3 | 18.2 ± 19.3 | 1.68 ± 0.245 | 22.4% (11/49) | 0.771 | 0.771 |
| Cho2017 | 0.1 | Mondrian CP | 49 | 89.7 ± 12.3 | 8.5 ± 8.7 | 17.9 ± 20.1 | 1.68 ± 0.245 | 22.4% (11/49) | 0.0863 | 0.173 |
| Cho2017 | 0.1 | EA + Standard CP | 49 | 90.1 ± 6.8 | 5.2 ± 4.3 | 7.4 ± 5.1 | 1.59 ± 0.154 | 20.4% (10/49) | 0.00412 | 0.0124 |
| Cho2017 | 0.1 | TS + Standard CP | 49 | 89.8 ± 6.9 | 5.1 ± 4.7 | 13.7 ± 10.9 | 1.65 ± 0.141 | 14.3% (7/49) | 0.00135 | 0.00539 |
| Cho2017 | 0.2 | Standard CP | 49 | 80.2 ± 13.0 | 10.4 ± 7.5 | 26.5 ± 18.7 | 1.43 ± 0.209 | 28.6% (14/49) | — | — |
| Cho2017 | 0.2 | Cov-weighted CP (heuristic) | 49 | 80.1 ± 12.9 | 10.4 ± 7.5 | 26.7 ± 18.6 | 1.42 ± 0.211 | 28.6% (14/49) | 0.965 | 1.00 |
| Cho2017 | 0.2 | Mondrian CP | 49 | 80.0 ± 13.0 | 10.4 ± 7.7 | 26.7 ± 18.8 | 1.43 ± 0.208 | 28.6% (14/49) | 0.724 | 1.00 |
| Cho2017 | 0.2 | EA + Standard CP | 49 | 80.2 ± 9.1 | 7.1 ± 5.6 | 10.6 ± 7.1 | 1.32 ± 0.103 | 24.5% (12/49) | 0.017 | 0.0509 |
| Cho2017 | 0.2 | TS + Standard CP | 49 | 79.9 ± 8.5 | 6.4 ± 5.4 | 21.2 ± 13.2 | 1.41 ± 0.130 | 22.4% (11/49) | <0.001 | <0.001 |
| ALL (pooled) | 0.05 | Standard CP | 72 | 95.1 ± 8.9 | 5.7 ± 6.9 | 10.2 ± 15.5 | 1.82 ± 0.215 | 13.9% (10/72) | — | — |
| ALL (pooled) | 0.05 | Cov-weighted CP (heuristic) | 72 | 94.9 ± 8.9 | 5.6 ± 6.9 | 10.2 ± 15.5 | 1.81 ± 0.216 | 15.3% (11/72) | 0.391 | 0.796 |
| ALL (pooled) | 0.05 | Mondrian CP | 72 | 94.8 ± 9.3 | 5.8 ± 7.3 | 10.6 ± 16.3 | 1.81 ± 0.219 | 13.9% (10/72) | 0.881 | 0.881 |
| ALL (pooled) | 0.05 | EA + Standard CP | 72 | 94.7 ± 8.1 | 4.6 ± 6.7 | 7.1 ± 13.5 | 1.74 ± 0.202 | 12.5% (9/72) | 0.0356 | 0.142 |
| ALL (pooled) | 0.05 | TS + Standard CP | 72 | 94.7 ± 8.9 | 5.2 ± 7.2 | 10.2 ± 15.8 | 1.80 ± 0.193 | 12.5% (9/72) | 0.265 | 0.796 |
| ALL (pooled) | 0.1 | Standard CP | 72 | 90.0 ± 11.5 | 8.7 ± 7.5 | 17.8 ± 18.0 | 1.65 ± 0.255 | 22.2% (16/72) | — | — |
| ALL (pooled) | 0.1 | Cov-weighted CP (heuristic) | 72 | 89.8 ± 11.7 | 8.9 ± 7.6 | 18.1 ± 18.3 | 1.64 ± 0.261 | 23.6% (17/72) | 0.612 | 1.00 |
| ALL (pooled) | 0.1 | Mondrian CP | 72 | 89.7 ± 12.1 | 8.9 ± 8.1 | 18.2 ± 19.2 | 1.65 ± 0.264 | 23.6% (17/72) | 0.821 | 1.00 |
| ALL (pooled) | 0.1 | EA + Standard CP | 72 | 90.0 ± 9.4 | 6.6 ± 6.7 | 10.0 ± 13.6 | 1.56 ± 0.212 | 20.8% (15/72) | 0.0176 | 0.0528 |
| ALL (pooled) | 0.1 | TS + Standard CP | 72 | 90.0 ± 10.1 | 6.6 ± 7.6 | 15.3 ± 16.9 | 1.64 ± 0.199 | 13.9% (10/72) | 0.00444 | 0.0178 |
| ALL (pooled) | 0.2 | Standard CP | 72 | 80.2 ± 13.1 | 10.6 ± 7.5 | 26.6 ± 18.6 | 1.39 ± 0.215 | 29.2% (21/72) | — | — |
| ALL (pooled) | 0.2 | Cov-weighted CP (heuristic) | 72 | 80.1 ± 13.1 | 10.7 ± 7.5 | 26.8 ± 18.7 | 1.39 ± 0.22 | 29.2% (21/72) | 0.761 | 0.761 |
| ALL (pooled) | 0.2 | Mondrian CP | 72 | 80.2 ± 13.4 | 10.9 ± 7.7 | 26.9 ± 19.1 | 1.39 ± 0.220 | 30.6% (22/72) | 0.355 | 0.71 |
| ALL (pooled) | 0.2 | EA + Standard CP | 72 | 80.2 ± 11.0 | 8.5 ± 6.9 | 13.6 ± 12.8 | 1.27 ± 0.142 | 25.0% (18/72) | 0.0810 | 0.243 |
| ALL (pooled) | 0.2 | TS + Standard CP | 72 | 80.2 ± 10.3 | 7.7 ± 6.8 | 23.0 ± 16.2 | 1.39 ± 0.157 | 22.2% (16/72) | 0.00132 | 0.00529 |


### T1.4 — Detailed paired tests behind T1.3

| Holm family | group | contrast (A − B) | metric | N | mean diff | 95% CI (boot) | p_raw | p_raw (exact) | p_holm | p_holm (exact) |
|---|---|---|---|---|---|---|---|---|---|---|
| F1.3 BNCI2014-002 α=0.05 | BNCI2014-002 | Cov-weighted CP (heuristic) vs Standard CP | \|Cov−(1−α)\| | 14 | -0.4 | [-0.9, +0.0] | 0.131 | 1.308e-01 | 0.435 | 4.352e-01 |
| F1.3 BNCI2014-002 α=0.05 | BNCI2014-002 | Mondrian CP vs Standard CP | \|Cov−(1−α)\| | 14 | -0.4 | [-1.0, +0.0] | 0.109 | 1.088e-01 | 0.435 | 4.352e-01 |
| F1.3 BNCI2014-002 α=0.05 | BNCI2014-002 | EA + Standard CP vs Standard CP | \|Cov−(1−α)\| | 14 | +2.8 | [-1.7, +9.3] | 0.575 | 5.751e-01 | 0.575 | 5.751e-01 |
| F1.3 BNCI2014-002 α=0.05 | BNCI2014-002 | TS + Standard CP vs Standard CP | \|Cov−(1−α)\| | 14 | +3.7 | [-3.2, +11.9] | 0.154 | 1.538e-01 | 0.435 | 4.352e-01 |
| F1.3 BNCI2014-002 α=0.1 | BNCI2014-002 | Cov-weighted CP (heuristic) vs Standard CP | \|Cov−(1−α)\| | 14 | +0.3 | [-0.3, +1.2] | 0.61 | 6.095e-01 | 1.00 | 1.000e+00 |
| F1.3 BNCI2014-002 α=0.1 | BNCI2014-002 | Mondrian CP vs Standard CP | \|Cov−(1−α)\| | 14 | +1.2 | [-0.1, +2.8] | 0.173 | 1.732e-01 | 0.693 | 6.928e-01 |
| F1.3 BNCI2014-002 α=0.1 | BNCI2014-002 | EA + Standard CP vs Standard CP | \|Cov−(1−α)\| | 14 | +0.8 | [-4.4, +7.1] | 0.675 | 6.748e-01 | 1.00 | 1.000e+00 |
| F1.3 BNCI2014-002 α=0.1 | BNCI2014-002 | TS + Standard CP vs Standard CP | \|Cov−(1−α)\| | 14 | +0.7 | [-5.4, +8.0] | 0.362 | 3.621e-01 | 1.00 | 1.000e+00 |
| F1.3 BNCI2014-002 α=0.2 | BNCI2014-002 | Cov-weighted CP (heuristic) vs Standard CP | \|Cov−(1−α)\| | 14 | +0.4 | [-0.2, +1.2] | 0.282 | 2.816e-01 | 0.845 | 8.449e-01 |
| F1.3 BNCI2014-002 α=0.2 | BNCI2014-002 | Mondrian CP vs Standard CP | \|Cov−(1−α)\| | 14 | +1.7 | [+0.7, +2.8] | 0.0184 | 1.836e-02 | 0.0735 | 7.346e-02 |
| F1.3 BNCI2014-002 α=0.2 | BNCI2014-002 | EA + Standard CP vs Standard CP | \|Cov−(1−α)\| | 14 | -1.1 | [-7.9, +6.2] | 0.600 | 6.001e-01 | 0.845 | 8.449e-01 |
| F1.3 BNCI2014-002 α=0.2 | BNCI2014-002 | TS + Standard CP vs Standard CP | \|Cov−(1−α)\| | 14 | -2.2 | [-7.9, +3.6] | 0.401 | 4.014e-01 | 0.845 | 8.449e-01 |
| F1.3 BNCI2014-001 α=0.05 | BNCI2014-001 | Cov-weighted CP (heuristic) vs Standard CP | \|Cov−(1−α)\| | 9 | -0.1 | [-0.4, +0.2] | 0.656 | 6.562e-01 | 1.00 | 1.000e+00 |
| F1.3 BNCI2014-001 α=0.05 | BNCI2014-001 | Mondrian CP vs Standard CP | \|Cov−(1−α)\| | 9 | +0.2 | [-0.2, +0.6] | 0.359 | 3.594e-01 | 1.00 | 1.000e+00 |
| F1.3 BNCI2014-001 α=0.05 | BNCI2014-001 | EA + Standard CP vs Standard CP | \|Cov−(1−α)\| | 9 | -0.5 | [-2.3, +0.9] | 0.938 | 9.375e-01 | 1.00 | 1.000e+00 |
| F1.3 BNCI2014-001 α=0.05 | BNCI2014-001 | TS + Standard CP vs Standard CP | \|Cov−(1−α)\| | 9 | +1.9 | [-2.0, +6.6] | 0.25 | 2.500e-01 | 1.00 | 1.000e+00 |
| F1.3 BNCI2014-001 α=0.1 | BNCI2014-001 | Cov-weighted CP (heuristic) vs Standard CP | \|Cov−(1−α)\| | 9 | +0.2 | [-0.2, +0.5] | 0.688 | 6.875e-01 | 1.00 | 1.000e+00 |
| F1.3 BNCI2014-001 α=0.1 | BNCI2014-001 | Mondrian CP vs Standard CP | \|Cov−(1−α)\| | 9 | +0.6 | [-0.3, +1.4] | 0.312 | 3.125e-01 | 1.00 | 1.000e+00 |
| F1.3 BNCI2014-001 α=0.1 | BNCI2014-001 | EA + Standard CP vs Standard CP | \|Cov−(1−α)\| | 9 | +0.5 | [-2.7, +3.1] | 0.359 | 3.594e-01 | 1.00 | 1.000e+00 |
| F1.3 BNCI2014-001 α=0.1 | BNCI2014-001 | TS + Standard CP vs Standard CP | \|Cov−(1−α)\| | 9 | +1.9 | [-2.9, +7.9] | 0.570 | 5.703e-01 | 1.00 | 1.000e+00 |
| F1.3 BNCI2014-001 α=0.2 | BNCI2014-001 | Cov-weighted CP (heuristic) vs Standard CP | \|Cov−(1−α)\| | 9 | -0.0 | [-0.6, +0.8] | 0.391 | 3.906e-01 | 1.00 | 1.000e+00 |
| F1.3 BNCI2014-001 α=0.2 | BNCI2014-001 | Mondrian CP vs Standard CP | \|Cov−(1−α)\| | 9 | -0.4 | [-1.7, +1.0] | 0.547 | 5.469e-01 | 1.00 | 1.000e+00 |
| F1.3 BNCI2014-001 α=0.2 | BNCI2014-001 | EA + Standard CP vs Standard CP | \|Cov−(1−α)\| | 9 | +2.4 | [-1.5, +5.7] | 0.203 | 2.031e-01 | 0.812 | 8.125e-01 |
| F1.3 BNCI2014-001 α=0.2 | BNCI2014-001 | TS + Standard CP vs Standard CP | \|Cov−(1−α)\| | 9 | +1.2 | [-3.5, +6.4] | 0.945 | 9.453e-01 | 1.00 | 1.000e+00 |
| F1.3 Cho2017 α=0.05 | Cho2017 | Cov-weighted CP (heuristic) vs Standard CP | \|Cov−(1−α)\| | 49 | -0.0 | [-0.2, +0.2] | 0.751 | 7.507e-01 | 1.00 | 1.000e+00 |
| F1.3 Cho2017 α=0.05 | Cho2017 | Mondrian CP vs Standard CP | \|Cov−(1−α)\| | 49 | +0.2 | [-0.3, +0.8] | 0.733 | 7.329e-01 | 1.00 | 1.000e+00 |
| F1.3 Cho2017 α=0.05 | Cho2017 | EA + Standard CP vs Standard CP | \|Cov−(1−α)\| | 49 | -2.2 | [-4.8, +0.0] | 0.00667 | 6.673e-03 | 0.0267 | 2.669e-02 |
| F1.3 Cho2017 α=0.05 | Cho2017 | TS + Standard CP vs Standard CP | \|Cov−(1−α)\| | 49 | -2.1 | [-4.1, -0.4] | 0.0121 | 1.207e-02 | 0.0362 | 3.620e-02 |
| F1.3 Cho2017 α=0.1 | Cho2017 | Cov-weighted CP (heuristic) vs Standard CP | \|Cov−(1−α)\| | 49 | +0.1 | [-0.1, +0.3] | 0.771 | 7.711e-01 | 0.771 | 7.711e-01 |
| F1.3 Cho2017 α=0.1 | Cho2017 | Mondrian CP vs Standard CP | \|Cov−(1−α)\| | 49 | -0.2 | [-0.5, +0.3] | 0.0863 | 8.628e-02 | 0.173 | 1.726e-01 |
| F1.3 Cho2017 α=0.1 | Cho2017 | EA + Standard CP vs Standard CP | \|Cov−(1−α)\| | 49 | -3.5 | [-6.2, -1.1] | 0.00412 | 4.121e-03 | 0.0124 | 1.236e-02 |
| F1.3 Cho2017 α=0.1 | Cho2017 | TS + Standard CP vs Standard CP | \|Cov−(1−α)\| | 49 | -3.6 | [-6.0, -1.5] | 0.00135 | 1.347e-03 | 0.00539 | 5.389e-03 |
| F1.3 Cho2017 α=0.2 | Cho2017 | Cov-weighted CP (heuristic) vs Standard CP | \|Cov−(1−α)\| | 49 | -0.0 | [-0.1, +0.1] | 0.965 | 9.650e-01 | 1.00 | 1.000e+00 |
| F1.3 Cho2017 α=0.2 | Cho2017 | Mondrian CP vs Standard CP | \|Cov−(1−α)\| | 49 | -0.0 | [-0.3, +0.2] | 0.724 | 7.245e-01 | 1.00 | 1.000e+00 |
| F1.3 Cho2017 α=0.2 | Cho2017 | EA + Standard CP vs Standard CP | \|Cov−(1−α)\| | 49 | -3.3 | [-5.7, -1.0] | 0.017 | 1.695e-02 | 0.0509 | 5.086e-02 |
| F1.3 Cho2017 α=0.2 | Cho2017 | TS + Standard CP vs Standard CP | \|Cov−(1−α)\| | 49 | -4.0 | [-6.1, -2.0] | <0.001 | 1.773e-04 | <0.001 | 7.093e-04 |
| F1.3 ALL (pooled) α=0.05 | ALL (pooled) | Cov-weighted CP (heuristic) vs Standard CP | \|Cov−(1−α)\| | 72 | -0.1 | [-0.3, +0.1] | 0.391 | 3.912e-01 | 0.796 | 7.962e-01 |
| F1.3 ALL (pooled) α=0.05 | ALL (pooled) | Mondrian CP vs Standard CP | \|Cov−(1−α)\| | 72 | +0.1 | [-0.3, +0.5] | 0.881 | 8.813e-01 | 0.881 | 8.813e-01 |
| F1.3 ALL (pooled) α=0.05 | ALL (pooled) | EA + Standard CP vs Standard CP | \|Cov−(1−α)\| | 72 | -1.0 | [-3.2, +1.1] | 0.0356 | 3.556e-02 | 0.142 | 1.422e-01 |
| F1.3 ALL (pooled) α=0.05 | ALL (pooled) | TS + Standard CP vs Standard CP | \|Cov−(1−α)\| | 72 | -0.5 | [-2.5, +1.8] | 0.265 | 2.654e-01 | 0.796 | 7.962e-01 |
| F1.3 ALL (pooled) α=0.1 | ALL (pooled) | Cov-weighted CP (heuristic) vs Standard CP | \|Cov−(1−α)\| | 72 | +0.1 | [-0.1, +0.4] | 0.612 | 6.121e-01 | 1.00 | 1.000e+00 |
| F1.3 ALL (pooled) α=0.1 | ALL (pooled) | Mondrian CP vs Standard CP | \|Cov−(1−α)\| | 72 | +0.2 | [-0.2, +0.6] | 0.821 | 8.211e-01 | 1.00 | 1.000e+00 |
| F1.3 ALL (pooled) α=0.1 | ALL (pooled) | EA + Standard CP vs Standard CP | \|Cov−(1−α)\| | 72 | -2.2 | [-4.4, -0.0] | 0.0176 | 1.759e-02 | 0.0528 | 5.277e-02 |
| F1.3 ALL (pooled) α=0.1 | ALL (pooled) | TS + Standard CP vs Standard CP | \|Cov−(1−α)\| | 72 | -2.1 | [-4.3, +0.1] | 0.00444 | 4.441e-03 | 0.0178 | 1.776e-02 |
| F1.3 ALL (pooled) α=0.2 | ALL (pooled) | Cov-weighted CP (heuristic) vs Standard CP | \|Cov−(1−α)\| | 72 | +0.1 | [-0.1, +0.3] | 0.761 | 7.610e-01 | 0.761 | 7.610e-01 |
| F1.3 ALL (pooled) α=0.2 | ALL (pooled) | Mondrian CP vs Standard CP | \|Cov−(1−α)\| | 72 | +0.3 | [-0.1, +0.6] | 0.355 | 3.549e-01 | 0.71 | 7.098e-01 |
| F1.3 ALL (pooled) α=0.2 | ALL (pooled) | EA + Standard CP vs Standard CP | \|Cov−(1−α)\| | 72 | -2.2 | [-4.4, +0.1] | 0.0810 | 8.101e-02 | 0.243 | 2.430e-01 |
| F1.3 ALL (pooled) α=0.2 | ALL (pooled) | TS + Standard CP vs Standard CP | \|Cov−(1−α)\| | 72 | -3.0 | [-4.9, -1.1] | 0.00132 | 1.323e-03 | 0.00529 | 5.293e-03 |


### T1.5 — Audit of the first-n stored trials (CSP, α = 0.10): class balance and chronological-calibration coverage

_'Apparent coverage' of the chronological protocol = coverage on all trials after the first n, with the quantile calibrated on the first n. Use this table to substantiate or delete the '≈75% apparent coverage' statement for Cho2017._

| dataset | n (first stored trials) | N | class-1 share in prefix mean ± SD (%) | single-class prefix (k/N) | class-1 share in remaining trials (%) | chronological Cov mean ± SD (%) | Cov class 0 (%) | Cov class 1 (%) | subjects < 85% (k/N) |
|---|---|---|---|---|---|---|---|---|---|
| BNCI2014-002 | 10 | 14 | 49.3 ± 12.1 | 0.0% (0/14) [0.0, 23.2] | 50.0 | 91.4 ± 7.3 | 90.1 | 92.9 | 14.3% (2/14) |
| BNCI2014-002 | 20 | 14 | 50.0 ± 0.0 | 0.0% (0/14) [0.0, 23.2] | 50.0 | 92.2 ± 7.0 | 89.5 | 95.0 | 7.1% (1/14) |
| BNCI2014-002 | 40 | 14 | 50.0 ± 0.0 | 0.0% (0/14) [0.0, 23.2] | 50.0 | 90.0 ± 10.2 | 85.5 | 94.5 | 21.4% (3/14) |
| BNCI2014-002 | 80 | 14 | 50.0 ± 0.0 | 0.0% (0/14) [0.0, 23.2] | 50.0 | 87.4 ± 11.3 | 80.2 | 94.6 | 28.6% (4/14) |
| BNCI2014-001 | 10 | 9 | 54.4 ± 7.3 | 0.0% (0/9) [0.0, 33.6] | 49.8 | 84.3 ± 11.1 | 81.5 | 87.1 | 66.7% (6/9) |
| BNCI2014-001 | 20 | 9 | 46.7 ± 2.5 | 0.0% (0/9) [0.0, 33.6] | 50.2 | 88.0 ± 7.3 | 86.9 | 89.1 | 33.3% (3/9) |
| BNCI2014-001 | 40 | 9 | 47.8 ± 1.5 | 0.0% (0/9) [0.0, 33.6] | 50.4 | 90.0 ± 6.6 | 88.5 | 91.4 | 22.2% (2/9) |
| BNCI2014-001 | 80 | 9 | 49.4 ± 0.7 | 0.0% (0/9) [0.0, 33.6] | 50.2 | 89.7 ± 5.1 | 88.2 | 91.3 | 22.2% (2/9) |
| Cho2017 | 10 | 49 | 0.0 ± 0.0 | 100.0% (49/49) [92.7, 100.0] | 52.6 | 78.3 ± 22.7 | 82.9 | 74.1 | 44.9% (22/49) |
| Cho2017 | 20 | 49 | 0.0 ± 0.0 | 100.0% (49/49) [92.7, 100.0] | 55.5 | 76.3 ± 24.6 | 82.7 | 71.2 | 42.9% (21/49) |
| Cho2017 | 40 | 49 | 0.0 ± 0.0 | 100.0% (49/49) [92.7, 100.0] | 62.4 | 77.9 ± 23.2 | 86.9 | 72.5 | 44.9% (22/49) |
| Cho2017 | 80 | 49 | 0.0 ± 0.0 | 100.0% (49/49) [92.7, 100.0] | 83.0 | 74.8 ± 27.8 | 86.1 | 72.6 | 46.9% (23/49) |


## ۲. تئوری Beta و few-shot (Section 2)


### T2.1 — Theory vs. empirical single-run under-coverage, random few-shot (CSP, α = 0.10, under-cov = Cov < 85%)

_Theory: Cov | Dcal ~ Beta(k, n+1−k) (Cov<0.85 with m=∞) and X ~ BetaBinomial(m, k, n+1−k) for a finite test set (X/m < 0.85), averaged over the eligible subjects. Seed-averaged under-coverage ≈ 0 is a direct consequence of CP expectation validity, not an EEG-specific finding. n only where N_trials − n ≥ MIN_TEST._

| dataset | n | N subj. (eligible) | k=⌈(n+1)(1−α)⌉ | P_theory Beta (m=∞) (%) | P_theory Beta-Binomial (m=N_trials−n) (%) | empirical single-run under-cov (%) | binomial CP 95% CI, runs treated independent (%) | cluster-bootstrap 95% CI over subjects (%) | empirical − theory BB (pp) | seed-averaged subject under-cov (k/N) | mean Cov (%) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| BNCI2014-002 | 10 | 14 | 10 | 19.7 | 20.2 | 21.0 | [17.2, 25.2] (runs=420) | [16.7, 25.5] | +0.8 | 0.0% (0/14) | 90.8 |
| BNCI2014-002 | 20 | 14 | 19 | 17.6 | 17.7 | 16.4 | [13.0, 20.3] (runs=420) | [13.8, 19.5] | -1.2 | 0.0% (0/14) | 90.2 |
| BNCI2014-002 | 40 | 14 | 37 | 13.0 | 14.3 | 11.9 | [9.0, 15.4] (runs=420) | [9.0, 14.5] | -2.4 | 0.0% (0/14) | 90.8 |
| BNCI2014-002 | 80 | 14 | 73 | 7.3 | 11.6 | 9.5 | [6.9, 12.7] (runs=420) | [6.9, 12.4] | -2.0 | 0.0% (0/14) | 90.2 |
| BNCI2014-002 | 120 | 14 | 109 | 4.2 | 12.6 | 10.7 | [7.9, 14.1] (runs=420) | [7.6, 13.8] | -1.8 | 0.0% (0/14) | 90.2 |
| BNCI2014-001 | 10 | 9 | 10 | 19.7 | 20.1 | 15.6 | [11.4, 20.4] (runs=270) | [9.6, 21.1] | -4.6 | 0.0% (0/9) | 92.2 |
| BNCI2014-001 | 20 | 9 | 19 | 17.6 | 17.8 | 19.3 | [14.7, 24.5] (runs=270) | [13.7, 25.6] | +1.4 | 0.0% (0/9) | 90.3 |
| BNCI2014-001 | 40 | 9 | 37 | 13.0 | 14.0 | 14.1 | [10.2, 18.8] (runs=270) | [7.8, 20.7] | +0.1 | 0.0% (0/9) | 90.3 |
| BNCI2014-001 | 80 | 9 | 73 | 7.3 | 9.7 | 11.9 | [8.2, 16.3] (runs=270) | [9.3, 14.8] | +2.1 | 0.0% (0/9) | 90.1 |
| BNCI2014-001 | 120 | 9 | 109 | 4.2 | 7.9 | 8.5 | [5.5, 12.5] (runs=270) | [6.3, 10.7] | +0.6 | 0.0% (0/9) | 89.9 |
| BNCI2014-001 | 160 | 9 | 145 | 2.5 | 7.7 | 4.8 | [2.6, 8.1] (runs=270) | [3.0, 7.4] | -2.8 | 0.0% (0/9) | 90.2 |
| Cho2017 | 10 | 49 | 10 | 19.7 | 20.1 | 18.9 | [16.9, 21.0] (runs=1470) | [16.8, 21.0] | -1.2 | 0.0% (0/49) | 91.4 |
| Cho2017 | 20 | 49 | 19 | 17.6 | 17.6 | 15.3 | [13.5, 17.2] (runs=1470) | [13.7, 17.1] | -2.3 | 0.0% (0/49) | 90.9 |
| Cho2017 | 40 | 49 | 37 | 13.0 | 14.1 | 14.4 | [12.7, 16.3] (runs=1470) | [12.8, 16.1] | +0.4 | 0.0% (0/49) | 90.4 |
| Cho2017 | 80 | 49 | 73 | 7.3 | 10.5 | 10.7 | [9.2, 12.4] (runs=1470) | [9.2, 12.3] | +0.3 | 0.0% (0/49) | 90.1 |
| Cho2017 | 120 | 49 | 109 | 4.2 | 9.9 | 8.7 | [7.3, 10.3] (runs=1470) | [7.3, 10.2] | -1.2 | 0.0% (0/49) | 90.3 |
| Cho2017 | 160 | 49 | 145 | 2.5 | 11.9 | 11.4 | [9.8, 13.1] (runs=1470) | [9.8, 12.9] | -0.5 | 0.0% (0/49) | 90.1 |
| ALL (pooled) | 10 | 72 | 10 | 19.7 | 20.1 | 18.9 | [17.3, 20.6] (runs=2160) | [17.1, 20.7] | -1.2 | 0.0% (0/72) | 91.4 |
| ALL (pooled) | 20 | 72 | 19 | 17.6 | 17.7 | 16.0 | [14.5, 17.6] (runs=2160) | [14.6, 17.5] | -1.7 | 0.0% (0/72) | 90.7 |
| ALL (pooled) | 40 | 72 | 37 | 13.0 | 14.1 | 13.9 | [12.5, 15.4] (runs=2160) | [12.4, 15.4] | -0.2 | 0.0% (0/72) | 90.4 |
| ALL (pooled) | 80 | 72 | 73 | 7.3 | 10.6 | 10.6 | [9.4, 12.0] (runs=2160) | [9.4, 11.9] | +0.0 | 0.0% (0/72) | 90.2 |
| ALL (pooled) | 120 | 72 | 109 | 4.2 | 10.2 | 9.1 | [7.9, 10.4] (runs=2160) | [7.8, 10.2] | -1.1 | 0.0% (0/72) | 90.2 |
| ALL (pooled) | 160 | 58 | 145 | 2.5 | 11.2 | 10.3 | [9.0, 11.9] (runs=1740) | [8.9, 11.8] | -0.9 | 0.0% (0/58) | 90.1 |


### T2.2 — Chronological calibration (BNCI only) vs. the exchangeability prediction

_Single run per subject; Poisson-binomial tail probabilities use each subject's own Beta-Binomial under-coverage probability. Cho2017 is excluded (stored trial order is class-grouped, not chronological)._

| dataset | n | N | chronological under-cov observed (k/N) | expected under theory (count) | expected (%) | P(count ≥ observed) (Poisson-binomial) | P(count ≤ observed) | chronological mean Cov (%) |
|---|---|---|---|---|---|---|---|---|
| BNCI2014-002 | 10 | 14 | 2/14 (14.3%) | 2.82 | 20.2 | 0.806 | 0.442 | 91.4 |
| BNCI2014-002 | 20 | 14 | 1/14 (7.1%) | 2.47 | 17.7 | 0.934 | 0.264 | 92.2 |
| BNCI2014-002 | 40 | 14 | 3/14 (21.4%) | 2.01 | 14.3 | 0.324 | 0.871 | 90.0 |
| BNCI2014-002 | 80 | 14 | 4/14 (28.6%) | 1.62 | 11.6 | 0.0694 | 0.983 | 87.4 |
| BNCI2014-002 | 120 | 14 | 5/14 (35.7%) | 1.76 | 12.6 | 0.0234 | 0.995 | 86.8 |
| BNCI2014-001 | 10 | 9 | 6/9 (66.7%) | 1.81 | 20.1 | 0.00316 | 1.00 | 84.3 |
| BNCI2014-001 | 20 | 9 | 3/9 (33.3%) | 1.61 | 17.8 | 0.207 | 0.940 | 88.0 |
| BNCI2014-001 | 40 | 9 | 2/9 (22.2%) | 1.26 | 14.0 | 0.366 | 0.879 | 90.0 |
| BNCI2014-001 | 80 | 9 | 2/9 (22.2%) | 0.874 | 9.7 | 0.215 | 0.951 | 89.7 |
| BNCI2014-001 | 120 | 9 | 1/9 (11.1%) | 0.715 | 7.9 | 0.525 | 0.843 | 89.1 |
| BNCI2014-001 | 160 | 9 | 1/9 (11.1%) | 0.689 | 7.7 | 0.511 | 0.853 | 89.5 |


### T2.3 — n_min(α, ε = 0.05, δ): smallest n with P(Cov < 1−α−ε) ≤ δ

_Headline n_min = smallest n from which P(Cov<1−α−ε) ≤ δ holds for every larger n (P is not monotone in n because k = ⌈(n+1)(1−α)⌉ jumps, e.g. tiny n with k = n). Only n with k ≤ n (non-trivial sets) are considered. — = never reached up to NMIN_MAX (for finite m the binomial noise sets a floor)._

| alpha | eps | delta | thr | n_min (m=∞), stable: condition holds for ALL n' ≥ n_min | first n meeting the bound (m=∞; non-monotone in n) | first n meeting the bound (m=100) | P(Cov<thr) at first n (m=∞) |
|---|---|---|---|---|---|---|---|
| 0.0500 | 0.0500 | 0.0500 | 0.90 | 61 | 29 | 30 | 0.0471 |
| 0.0500 | 0.0500 | 0.100 | 0.90 | 22 | 22 | 23 | 0.0985 |
| 0.100 | 0.0500 | 0.0500 | 0.85 | 110 | 68 | 448 | 0.0465 |
| 0.100 | 0.0500 | 0.100 | 0.85 | 60 | 15 | 15 | 0.0874 |
| 0.200 | 0.0500 | 0.0500 | 0.75 | 185 | 153 | — | 0.0481 |
| 0.200 | 0.0500 | 0.100 | 0.75 | 105 | 73 | 528 | 0.0965 |


### T2.4 — EA + random few-shot vs CSP + random few-shot (30 class-stratified draws per subject and n)

| dataset | n | pipeline | N | Cov mean ± SD (%) | \|Cov−0.90\| mean ± SD (pp) | Set size | single-run under-cov (%) | seed-averaged under-cov (k/N) |
|---|---|---|---|---|---|---|---|---|
| BNCI2014-002 | 10 | CSP | 14 | 90.8 ± 1.6 | 6.3 ± 1.1 | 1.59 ± 0.237 | 21.0 | 0.0% (0/14) |
| BNCI2014-002 | 10 | EA-CSP | 14 | 90.8 ± 1.3 | 6.5 ± 1.2 | 1.50 ± 0.255 | 21.9 | 0.0% (0/14) |
| BNCI2014-002 | 20 | CSP | 14 | 90.2 ± 1.1 | 5.2 ± 0.7 | 1.55 ± 0.256 | 16.4 | 0.0% (0/14) |
| BNCI2014-002 | 20 | EA-CSP | 14 | 90.4 ± 1.2 | 5.2 ± 0.8 | 1.46 ± 0.259 | 16.9 | 0.0% (0/14) |
| BNCI2014-002 | 40 | CSP | 14 | 90.8 ± 0.7 | 4.1 ± 0.5 | 1.55 ± 0.265 | 11.9 | 0.0% (0/14) |
| BNCI2014-002 | 40 | EA-CSP | 14 | 90.3 ± 1.1 | 4.0 ± 0.7 | 1.43 ± 0.285 | 14.3 | 0.0% (0/14) |
| BNCI2014-001 | 10 | CSP | 9 | 92.2 ± 1.8 | 6.0 ± 1.0 | 1.55 ± 0.274 | 15.6 | 0.0% (0/9) |
| BNCI2014-001 | 10 | EA-CSP | 9 | 90.8 ± 2.2 | 6.8 ± 1.0 | 1.45 ± 0.308 | 21.5 | 0.0% (0/9) |
| BNCI2014-001 | 20 | CSP | 9 | 90.3 ± 0.9 | 5.2 ± 0.8 | 1.49 ± 0.284 | 19.3 | 0.0% (0/9) |
| BNCI2014-001 | 20 | EA-CSP | 9 | 89.9 ± 1.1 | 5.3 ± 0.6 | 1.41 ± 0.301 | 20.4 | 0.0% (0/9) |
| BNCI2014-001 | 40 | CSP | 9 | 90.3 ± 1.2 | 3.9 ± 0.6 | 1.48 ± 0.288 | 14.1 | 0.0% (0/9) |
| BNCI2014-001 | 40 | EA-CSP | 9 | 90.4 ± 1.1 | 4.1 ± 0.4 | 1.41 ± 0.292 | 15.2 | 0.0% (0/9) |
| Cho2017 | 10 | CSP | 49 | 91.4 ± 1.2 | 6.4 ± 0.8 | 1.68 ± 0.191 | 18.9 | 0.0% (0/49) |
| Cho2017 | 10 | EA-CSP | 49 | 91.0 ± 1.6 | 6.7 ± 0.8 | 1.61 ± 0.209 | 20.0 | 0.0% (0/49) |
| Cho2017 | 20 | CSP | 49 | 90.9 ± 1.1 | 4.9 ± 0.7 | 1.65 ± 0.195 | 15.3 | 0.0% (0/49) |
| Cho2017 | 20 | EA-CSP | 49 | 89.9 ± 1.5 | 5.5 ± 0.8 | 1.57 ± 0.218 | 19.9 | 2.0% (1/49) |
| Cho2017 | 40 | CSP | 49 | 90.4 ± 0.9 | 4.1 ± 0.5 | 1.64 ± 0.195 | 14.4 | 0.0% (0/49) |
| Cho2017 | 40 | EA-CSP | 49 | 90.3 ± 1.0 | 4.2 ± 0.7 | 1.57 ± 0.216 | 14.6 | 0.0% (0/49) |
| ALL (pooled) | 10 | CSP | 72 | 91.4 ± 1.4 | 6.3 ± 0.9 | 1.64 ± 0.214 | 18.9 | 0.0% (0/72) |
| ALL (pooled) | 10 | EA-CSP | 72 | 90.9 ± 1.6 | 6.7 ± 0.9 | 1.57 ± 0.237 | 20.6 | 0.0% (0/72) |
| ALL (pooled) | 20 | CSP | 72 | 90.7 ± 1.1 | 5.0 ± 0.7 | 1.61 ± 0.225 | 16.0 | 0.0% (0/72) |
| ALL (pooled) | 20 | EA-CSP | 72 | 90.0 ± 1.4 | 5.4 ± 0.8 | 1.53 ± 0.242 | 19.4 | 1.4% (1/72) |
| ALL (pooled) | 40 | CSP | 72 | 90.4 ± 0.9 | 4.1 ± 0.5 | 1.60 ± 0.226 | 13.9 | 0.0% (0/72) |
| ALL (pooled) | 40 | EA-CSP | 72 | 90.3 ± 1.0 | 4.2 ± 0.7 | 1.53 ± 0.247 | 14.6 | 0.0% (0/72) |


### T2.5 — Paired Wilcoxon (EA-CSP − CSP), subject-level means over the 30 draws

_Holm family = the three n values for a given (dataset, metric)._

| Holm family | group | contrast (A − B) | metric | N | mean diff | 95% CI (boot) | p_raw | p_raw (exact) | p_holm | p_holm (exact) |
|---|---|---|---|---|---|---|---|---|---|---|
| F2.EA BNCI2014-002 / \|Cov−0.90\| | BNCI2014-002 | EA-CSP vs CSP (n=10) | \|Cov−0.90\| | 14 | +0.2 | [-0.4, +0.6] | 0.296 | 2.958e-01 | 0.887 | 8.873e-01 |
| F2.EA BNCI2014-002 / Cov | BNCI2014-002 | EA-CSP vs CSP (n=10) | Cov | 14 | -0.0 | [-0.9, +1.0] | 0.761 | 7.609e-01 | 0.761 | 7.609e-01 |
| F2.EA BNCI2014-002 / set size | BNCI2014-002 | EA-CSP vs CSP (n=10) | set size | 14 | -0.0957 | [-0.161, -0.0375] | 0.0245 | 2.454e-02 | 0.0405 | 4.053e-02 |
| F2.EA BNCI2014-002 / single-run under-cov rate | BNCI2014-002 | EA-CSP vs CSP (n=10) | single-run under-cov rate | 14 | +1.0 | [-4.8, +6.0] | 0.594 | 5.935e-01 | 1.00 | 1.000e+00 |
| F2.EA BNCI2014-002 / \|Cov−0.90\| | BNCI2014-002 | EA-CSP vs CSP (n=20) | \|Cov−0.90\| | 14 | +0.0 | [-0.5, +0.5] | 0.761 | 7.609e-01 | 0.887 | 8.873e-01 |
| F2.EA BNCI2014-002 / Cov | BNCI2014-002 | EA-CSP vs CSP (n=20) | Cov | 14 | +0.2 | [-0.6, +0.9] | 0.326 | 3.258e-01 | 0.652 | 6.516e-01 |
| F2.EA BNCI2014-002 / set size | BNCI2014-002 | EA-CSP vs CSP (n=20) | set size | 14 | -0.0974 | [-0.166, -0.0330] | 0.0203 | 2.026e-02 | 0.0405 | 4.053e-02 |
| F2.EA BNCI2014-002 / single-run under-cov rate | BNCI2014-002 | EA-CSP vs CSP (n=20) | single-run under-cov rate | 14 | +0.5 | [-3.1, +4.5] | 0.968 | 9.684e-01 | 1.00 | 1.000e+00 |
| F2.EA BNCI2014-002 / \|Cov−0.90\| | BNCI2014-002 | EA-CSP vs CSP (n=40) | \|Cov−0.90\| | 14 | -0.1 | [-0.4, +0.1] | 0.315 | 3.151e-01 | 0.887 | 8.873e-01 |
| F2.EA BNCI2014-002 / Cov | BNCI2014-002 | EA-CSP vs CSP (n=40) | Cov | 14 | -0.4 | [-0.9, +0.0] | 0.0419 | 4.187e-02 | 0.126 | 1.256e-01 |
| F2.EA BNCI2014-002 / set size | BNCI2014-002 | EA-CSP vs CSP (n=40) | set size | 14 | -0.122 | [-0.19, -0.0597] | 0.00305 | 3.052e-03 | 0.00916 | 9.155e-03 |
| F2.EA BNCI2014-002 / single-run under-cov rate | BNCI2014-002 | EA-CSP vs CSP (n=40) | single-run under-cov rate | 14 | +2.4 | [-1.9, +6.9] | 0.479 | 4.792e-01 | 1.00 | 1.000e+00 |
| F2.EA BNCI2014-001 / \|Cov−0.90\| | BNCI2014-001 | EA-CSP vs CSP (n=10) | \|Cov−0.90\| | 9 | +0.8 | [-0.0, +1.5] | 0.129 | 1.289e-01 | 0.387 | 3.867e-01 |
| F2.EA BNCI2014-001 / Cov | BNCI2014-001 | EA-CSP vs CSP (n=10) | Cov | 9 | -1.4 | [-2.3, -0.5] | 0.0195 | 1.953e-02 | 0.0586 | 5.859e-02 |
| F2.EA BNCI2014-001 / set size | BNCI2014-001 | EA-CSP vs CSP (n=10) | set size | 9 | -0.0911 | [-0.144, -0.0423] | 0.0117 | 1.172e-02 | 0.0234 | 2.344e-02 |
| F2.EA BNCI2014-001 / single-run under-cov rate | BNCI2014-001 | EA-CSP vs CSP (n=10) | single-run under-cov rate | 9 | +5.9 | [-0.4, +11.9] | 0.137 | 1.367e-01 | 0.410 | 4.102e-01 |
| F2.EA BNCI2014-001 / \|Cov−0.90\| | BNCI2014-001 | EA-CSP vs CSP (n=20) | \|Cov−0.90\| | 9 | +0.1 | [-0.2, +0.5] | 0.570 | 5.703e-01 | 0.719 | 7.188e-01 |
| F2.EA BNCI2014-001 / Cov | BNCI2014-001 | EA-CSP vs CSP (n=20) | Cov | 9 | -0.4 | [-1.0, +0.1] | 0.129 | 1.289e-01 | 0.258 | 2.578e-01 |
| F2.EA BNCI2014-001 / set size | BNCI2014-001 | EA-CSP vs CSP (n=20) | set size | 9 | -0.0751 | [-0.111, -0.0423] | 0.00781 | 7.812e-03 | 0.0234 | 2.344e-02 |
| F2.EA BNCI2014-001 / single-run under-cov rate | BNCI2014-001 | EA-CSP vs CSP (n=20) | single-run under-cov rate | 9 | +1.1 | [-3.3, +5.6] | 0.625 | 6.250e-01 | 1.00 | 1.000e+00 |
| F2.EA BNCI2014-001 / \|Cov−0.90\| | BNCI2014-001 | EA-CSP vs CSP (n=40) | \|Cov−0.90\| | 9 | +0.3 | [-0.3, +0.7] | 0.359 | 3.594e-01 | 0.719 | 7.188e-01 |
| F2.EA BNCI2014-001 / Cov | BNCI2014-001 | EA-CSP vs CSP (n=40) | Cov | 9 | +0.1 | [-0.5, +0.7] | 0.652 | 6.523e-01 | 0.652 | 6.523e-01 |
| F2.EA BNCI2014-001 / set size | BNCI2014-001 | EA-CSP vs CSP (n=40) | set size | 9 | -0.0706 | [-0.120, -0.0197] | 0.0547 | 5.469e-02 | 0.0547 | 5.469e-02 |
| F2.EA BNCI2014-001 / single-run under-cov rate | BNCI2014-001 | EA-CSP vs CSP (n=40) | single-run under-cov rate | 9 | +1.1 | [-5.6, +7.4] | 0.758 | 7.578e-01 | 1.00 | 1.000e+00 |
| F2.EA Cho2017 / \|Cov−0.90\| | Cho2017 | EA-CSP vs CSP (n=10) | \|Cov−0.90\| | 49 | +0.3 | [-0.0, +0.6] | 0.044 | 4.397e-02 | 0.0879 | 8.794e-02 |
| F2.EA Cho2017 / Cov | Cho2017 | EA-CSP vs CSP (n=10) | Cov | 49 | -0.4 | [-0.9, +0.1] | 0.0758 | 7.580e-02 | 0.152 | 1.516e-01 |
| F2.EA Cho2017 / set size | Cho2017 | EA-CSP vs CSP (n=10) | set size | 49 | -0.0628 | [-0.088, -0.0376] | <0.001 | 3.928e-05 | <0.001 | 3.928e-05 |
| F2.EA Cho2017 / single-run under-cov rate | Cho2017 | EA-CSP vs CSP (n=10) | single-run under-cov rate | 49 | +1.1 | [-1.6, +3.7] | 0.419 | 4.188e-01 | 0.838 | 8.376e-01 |
| F2.EA Cho2017 / \|Cov−0.90\| | Cho2017 | EA-CSP vs CSP (n=20) | \|Cov−0.90\| | 49 | +0.6 | [+0.3, +0.9] | <0.001 | 7.594e-04 | 0.00228 | 2.278e-03 |
| F2.EA Cho2017 / Cov | Cho2017 | EA-CSP vs CSP (n=20) | Cov | 49 | -1.0 | [-1.4, -0.6] | <0.001 | 4.083e-05 | <0.001 | 1.225e-04 |
| F2.EA Cho2017 / set size | Cho2017 | EA-CSP vs CSP (n=20) | set size | 49 | -0.0813 | [-0.108, -0.0558] | <0.001 | 3.486e-08 | <0.001 | 1.046e-07 |
| F2.EA Cho2017 / single-run under-cov rate | Cho2017 | EA-CSP vs CSP (n=20) | single-run under-cov rate | 49 | +4.6 | [+2.0, +7.2] | 0.00270 | 2.701e-03 | 0.00810 | 8.103e-03 |
| F2.EA Cho2017 / \|Cov−0.90\| | Cho2017 | EA-CSP vs CSP (n=40) | \|Cov−0.90\| | 49 | +0.1 | [-0.1, +0.3] | 0.698 | 6.981e-01 | 0.698 | 6.981e-01 |
| F2.EA Cho2017 / Cov | Cho2017 | EA-CSP vs CSP (n=40) | Cov | 49 | -0.1 | [-0.3, +0.2] | 0.665 | 6.652e-01 | 0.665 | 6.652e-01 |
| F2.EA Cho2017 / set size | Cho2017 | EA-CSP vs CSP (n=40) | set size | 49 | -0.0649 | [-0.0892, -0.0415] | <0.001 | 4.823e-08 | <0.001 | 1.046e-07 |
| F2.EA Cho2017 / single-run under-cov rate | Cho2017 | EA-CSP vs CSP (n=40) | single-run under-cov rate | 49 | +0.2 | [-2.4, +2.7] | 0.880 | 8.805e-01 | 0.880 | 8.805e-01 |
| F2.EA ALL (pooled) / \|Cov−0.90\| | ALL (pooled) | EA-CSP vs CSP (n=10) | \|Cov−0.90\| | 72 | +0.3 | [+0.1, +0.6] | 0.00695 | 6.950e-03 | 0.0139 | 1.390e-02 |
| F2.EA ALL (pooled) / Cov | ALL (pooled) | EA-CSP vs CSP (n=10) | Cov | 72 | -0.4 | [-0.8, -0.1] | 0.0173 | 1.734e-02 | 0.0347 | 3.468e-02 |
| F2.EA ALL (pooled) / set size | ALL (pooled) | EA-CSP vs CSP (n=10) | set size | 72 | -0.0728 | [-0.0961, -0.0507] | <0.001 | 2.094e-07 | <0.001 | 2.094e-07 |
| F2.EA ALL (pooled) / single-run under-cov rate | ALL (pooled) | EA-CSP vs CSP (n=10) | single-run under-cov rate | 72 | +1.7 | [-0.6, +4.0] | 0.138 | 1.384e-01 | 0.277 | 2.768e-01 |
| F2.EA ALL (pooled) / \|Cov−0.90\| | ALL (pooled) | EA-CSP vs CSP (n=20) | \|Cov−0.90\| | 72 | +0.4 | [+0.2, +0.7] | 0.00167 | 1.675e-03 | 0.00502 | 5.024e-03 |
| F2.EA ALL (pooled) / Cov | ALL (pooled) | EA-CSP vs CSP (n=20) | Cov | 72 | -0.7 | [-1.0, -0.4] | <0.001 | 1.871e-04 | <0.001 | 5.612e-04 |
| F2.EA ALL (pooled) / set size | ALL (pooled) | EA-CSP vs CSP (n=20) | set size | 72 | -0.0837 | [-0.107, -0.0625] | <0.001 | 1.671e-09 | <0.001 | 5.012e-09 |
| F2.EA ALL (pooled) / single-run under-cov rate | ALL (pooled) | EA-CSP vs CSP (n=20) | single-run under-cov rate | 72 | +3.4 | [+1.4, +5.5] | 0.00561 | 5.611e-03 | 0.0168 | 1.683e-02 |
| F2.EA ALL (pooled) / \|Cov−0.90\| | ALL (pooled) | EA-CSP vs CSP (n=40) | \|Cov−0.90\| | 72 | +0.1 | [-0.1, +0.2] | 0.703 | 7.028e-01 | 0.703 | 7.028e-01 |
| F2.EA ALL (pooled) / Cov | ALL (pooled) | EA-CSP vs CSP (n=40) | Cov | 72 | -0.1 | [-0.3, +0.1] | 0.334 | 3.344e-01 | 0.334 | 3.344e-01 |
| F2.EA ALL (pooled) / set size | ALL (pooled) | EA-CSP vs CSP (n=40) | set size | 72 | -0.0768 | [-0.0998, -0.0554] | <0.001 | 3.682e-09 | <0.001 | 7.364e-09 |
| F2.EA ALL (pooled) / single-run under-cov rate | ALL (pooled) | EA-CSP vs CSP (n=40) | single-run under-cov rate | 72 | +0.7 | [-1.3, +2.8] | 0.510 | 5.103e-01 | 0.510 | 5.103e-01 |


## ۳. Selective classification: baseline منصفانه و CRC (Section 3)

**Binary-case note.** For two classes the singleton CP rule is *exactly* a threshold on max p̂ (τ_CP = max(q̂, 1−q̂)); the 'source-matched threshold' therefore coincides with CP (see T3.4). CP's value is the automatic choice of the operating point, not a better ranking (AURC is identical for all rules). The fixed 0.90 rule is a straw man and is kept only as the previous reference. Empty prediction sets (|C| = 0) are counted as abstentions. CRC controls the *unconditional* false-decisive rate E[1(decisive ∧ error)] on a pooled-source exchangeability assumption; it is NOT a guarantee on P(err | decisive).


### T3.1 — Selective-classification operating points (mean ± SD over target subjects; LOSO, α = 0.10 for CP)

| pipeline | dataset | method | N | decisive rate (%) | false-decisive rate (%) [unconditional] | conditional selective risk (%) | N with ≥1 decisive |
|---|---|---|---|---|---|---|---|
| CSP | BNCI2014-002 | No abstention | 14 | 100.0 ± 0.0 | 36.0 ± 14.0 | 36.0 ± 14.0 | 14 |
| CSP | BNCI2014-002 | Fixed threshold max p>=0.90 | 14 | 2.8 ± 8.1 | 1.0 ± 3.5 | 23.8 ± 26.2 | 6 |
| CSP | BNCI2014-002 | Source-matched threshold | 14 | 37.2 ± 29.2 | 9.8 ± 12.7 | 23.3 ± 20.8 | 14 |
| CSP | BNCI2014-002 | CP-singleton (alpha=0.10) | 14 | 37.2 ± 29.2 | 9.8 ± 12.7 | 23.3 ± 20.8 | 14 |
| CSP | BNCI2014-002 | CRC r=0.05 | 14 | 18.3 ± 24.0 | 4.6 ± 9.5 | 27.7 ± 24.9 | 11 |
| CSP | BNCI2014-002 | CRC r=0.10 | 14 | 37.1 ± 29.1 | 9.8 ± 12.7 | 23.3 ± 20.8 | 14 |
| CSP | BNCI2014-002 | CRC r=0.15 | 14 | 50.4 ± 28.9 | 13.9 ± 15.2 | 24.4 ± 16.6 | 14 |
| CSP | BNCI2014-001 | No abstention | 9 | 100.0 ± 0.0 | 30.5 ± 13.4 | 30.5 ± 13.4 | 9 |
| CSP | BNCI2014-001 | Fixed threshold max p>=0.90 | 9 | 7.3 ± 7.2 | 0.5 ± 1.0 | 14.3 ± 25.9 | 7 |
| CSP | BNCI2014-001 | Source-matched threshold | 9 | 50.7 ± 21.2 | 9.9 ± 7.0 | 23.5 ± 18.3 | 9 |
| CSP | BNCI2014-001 | CP-singleton (alpha=0.10) | 9 | 50.7 ± 21.2 | 9.9 ± 7.0 | 23.5 ± 18.3 | 9 |
| CSP | BNCI2014-001 | CRC r=0.05 | 9 | 34.6 ± 21.7 | 4.4 ± 4.9 | 17.2 ± 17.4 | 9 |
| CSP | BNCI2014-001 | CRC r=0.10 | 9 | 50.6 ± 21.3 | 9.9 ± 7.0 | 23.6 ± 18.4 | 9 |
| CSP | BNCI2014-001 | CRC r=0.15 | 9 | 64.4 ± 17.1 | 14.5 ± 7.8 | 24.7 ± 14.8 | 9 |
| CSP | Cho2017 | No abstention | 49 | 100.0 ± 0.0 | 39.5 ± 10.7 | 39.5 ± 10.7 | 49 |
| CSP | Cho2017 | Fixed threshold max p>=0.90 | 49 | 0.3 ± 0.9 | 0.1 ± 0.3 | 32.4 ± 38.3 | 7 |
| CSP | Cho2017 | Source-matched threshold | 49 | 31.0 ± 24.3 | 10.0 ± 12.0 | 31.6 ± 22.7 | 49 |
| CSP | Cho2017 | CP-singleton (alpha=0.10) | 49 | 31.0 ± 24.3 | 10.0 ± 12.0 | 31.6 ± 22.7 | 49 |
| CSP | Cho2017 | CRC r=0.05 | 49 | 15.2 ± 19.6 | 5.1 ± 9.4 | 28.8 ± 24.4 | 45 |
| CSP | Cho2017 | CRC r=0.10 | 49 | 31.0 ± 24.3 | 10.0 ± 12.0 | 31.5 ± 22.8 | 49 |
| CSP | Cho2017 | CRC r=0.15 | 49 | 44.0 ± 24.1 | 14.8 ± 13.0 | 31.9 ± 15.1 | 49 |
| CSP | ALL (pooled) | No abstention | 72 | 100.0 ± 0.0 | 37.7 ± 12.0 | 37.7 ± 12.0 | 72 |
| CSP | ALL (pooled) | Fixed threshold max p>=0.90 | 72 | 1.7 ± 4.9 | 0.3 ± 1.6 | 23.5 ± 30.3 | 20 |
| CSP | ALL (pooled) | Source-matched threshold | 72 | 34.7 ± 25.5 | 10.0 ± 11.5 | 28.9 ± 21.9 | 72 |
| CSP | ALL (pooled) | CP-singleton (alpha=0.10) | 72 | 34.7 ± 25.5 | 10.0 ± 11.5 | 28.9 ± 21.9 | 72 |
| CSP | ALL (pooled) | CRC r=0.05 | 72 | 18.2 ± 21.4 | 4.9 ± 8.9 | 27.0 ± 23.6 | 65 |
| CSP | ALL (pooled) | CRC r=0.10 | 72 | 34.6 ± 25.5 | 10.0 ± 11.5 | 28.9 ± 21.9 | 72 |
| CSP | ALL (pooled) | CRC r=0.15 | 72 | 47.8 ± 25.0 | 14.6 ± 12.8 | 29.6 ± 15.5 | 72 |
| EA-CSP | BNCI2014-002 | No abstention | 14 | 100.0 ± 0.0 | 29.2 ± 14.9 | 29.2 ± 14.9 | 14 |
| EA-CSP | BNCI2014-002 | Fixed threshold max p>=0.90 | 14 | 13.9 ± 21.6 | 3.4 ± 9.4 | 9.2 ± 16.9 | 9 |
| EA-CSP | BNCI2014-002 | Source-matched threshold | 14 | 46.3 ± 36.1 | 10.8 ± 17.0 | 15.7 ± 18.5 | 13 |
| EA-CSP | BNCI2014-002 | CP-singleton (alpha=0.10) | 14 | 46.3 ± 36.1 | 10.8 ± 17.0 | 15.7 ± 18.5 | 13 |
| EA-CSP | BNCI2014-002 | CRC r=0.05 | 14 | 24.3 ± 34.1 | 7.1 ± 16.1 | 18.8 ± 20.4 | 9 |
| EA-CSP | BNCI2014-002 | CRC r=0.10 | 14 | 46.2 ± 36.1 | 10.8 ± 17.0 | 15.7 ± 18.4 | 13 |
| EA-CSP | BNCI2014-002 | CRC r=0.15 | 14 | 66.0 ± 30.0 | 15.0 ± 16.2 | 21.8 ± 16.6 | 14 |
| EA-CSP | BNCI2014-001 | No abstention | 9 | 100.0 ± 0.0 | 25.9 ± 14.1 | 25.9 ± 14.1 | 9 |
| EA-CSP | BNCI2014-001 | Fixed threshold max p>=0.90 | 9 | 17.1 ± 13.1 | 1.6 ± 2.1 | 17.3 ± 22.5 | 9 |
| EA-CSP | BNCI2014-001 | Source-matched threshold | 9 | 56.0 ± 15.1 | 9.2 ± 6.7 | 19.2 ± 16.2 | 9 |
| EA-CSP | BNCI2014-001 | CP-singleton (alpha=0.10) | 9 | 56.0 ± 15.1 | 9.2 ± 6.7 | 19.2 ± 16.2 | 9 |
| EA-CSP | BNCI2014-001 | CRC r=0.05 | 9 | 37.2 ± 16.9 | 4.6 ± 4.0 | 16.1 ± 15.4 | 9 |
| EA-CSP | BNCI2014-001 | CRC r=0.10 | 9 | 56.0 ± 15.0 | 9.2 ± 6.7 | 19.2 ± 16.2 | 9 |
| EA-CSP | BNCI2014-001 | CRC r=0.15 | 9 | 72.9 ± 10.1 | 15.0 ± 10.4 | 21.9 ± 16.2 | 9 |
| EA-CSP | Cho2017 | No abstention | 49 | 100.0 ± 0.0 | 34.0 ± 11.6 | 34.0 ± 11.6 | 49 |
| EA-CSP | Cho2017 | Fixed threshold max p>=0.90 | 49 | 2.1 ± 3.3 | 0.5 ± 1.0 | 26.6 ± 36.5 | 36 |
| EA-CSP | Cho2017 | Source-matched threshold | 49 | 41.1 ± 15.4 | 9.9 ± 6.8 | 25.8 ± 14.9 | 49 |
| EA-CSP | Cho2017 | CP-singleton (alpha=0.10) | 49 | 41.1 ± 15.4 | 9.9 ± 6.8 | 25.8 ± 15.0 | 49 |
| EA-CSP | Cho2017 | CRC r=0.05 | 49 | 23.8 ± 14.4 | 4.9 ± 4.9 | 23.0 ± 16.3 | 49 |
| EA-CSP | Cho2017 | CRC r=0.10 | 49 | 41.0 ± 15.4 | 9.8 ± 6.8 | 25.8 ± 14.9 | 49 |
| EA-CSP | Cho2017 | CRC r=0.15 | 49 | 55.4 ± 13.0 | 14.8 ± 8.0 | 27.9 ± 14.1 | 49 |
| EA-CSP | ALL (pooled) | No abstention | 72 | 100.0 ± 0.0 | 32.1 ± 12.8 | 32.1 ± 12.8 | 72 |
| EA-CSP | ALL (pooled) | Fixed threshold max p>=0.90 | 72 | 6.3 ± 12.3 | 1.2 ± 4.3 | 22.1 ± 32.3 | 54 |
| EA-CSP | ALL (pooled) | Source-matched threshold | 72 | 44.0 ± 21.2 | 10.0 ± 9.4 | 23.1 ± 16.1 | 71 |
| EA-CSP | ALL (pooled) | CP-singleton (alpha=0.10) | 72 | 44.0 ± 21.2 | 10.0 ± 9.4 | 23.1 ± 16.1 | 71 |
| EA-CSP | ALL (pooled) | CRC r=0.05 | 72 | 25.6 ± 20.1 | 5.3 ± 8.1 | 21.5 ± 16.7 | 67 |
| EA-CSP | ALL (pooled) | CRC r=0.10 | 72 | 43.8 ± 21.2 | 9.9 ± 9.4 | 23.1 ± 16.1 | 71 |
| EA-CSP | ALL (pooled) | CRC r=0.15 | 72 | 59.6 ± 18.2 | 14.8 ± 10.2 | 26.0 ± 14.9 | 72 |
| TS | BNCI2014-002 | No abstention | 14 | 100.0 ± 0.0 | 38.8 ± 9.3 | 38.8 ± 9.3 | 14 |
| TS | BNCI2014-002 | Fixed threshold max p>=0.90 | 14 | 7.1 ± 26.6 | 3.6 ± 13.4 | 50.3 ± 0.0 | 1 |
| TS | BNCI2014-002 | Source-matched threshold | 14 | 32.6 ± 32.8 | 9.7 ± 17.3 | 19.0 ± 18.8 | 14 |
| TS | BNCI2014-002 | CP-singleton (alpha=0.10) | 14 | 32.7 ± 32.8 | 9.7 ± 17.3 | 19.1 ± 18.7 | 14 |
| TS | BNCI2014-002 | CRC r=0.05 | 14 | 17.2 ± 34.8 | 6.9 ± 17.1 | 20.8 ± 26.7 | 5 |
| TS | BNCI2014-002 | CRC r=0.10 | 14 | 32.5 ± 32.9 | 9.7 ± 17.3 | 19.0 ± 18.6 | 14 |
| TS | BNCI2014-002 | CRC r=0.15 | 14 | 47.4 ± 27.7 | 14.2 ± 15.9 | 26.7 ± 15.1 | 14 |
| TS | BNCI2014-001 | No abstention | 9 | 100.0 ± 0.0 | 32.5 ± 12.4 | 32.5 ± 12.4 | 9 |
| TS | BNCI2014-001 | Fixed threshold max p>=0.90 | 9 | 1.3 ± 2.2 | 0.3 ± 0.8 | 22.8 ± 40.6 | 6 |
| TS | BNCI2014-001 | Source-matched threshold | 9 | 44.4 ± 21.6 | 9.4 ± 11.5 | 21.3 ± 17.1 | 9 |
| TS | BNCI2014-001 | CP-singleton (alpha=0.10) | 9 | 44.4 ± 21.6 | 9.4 ± 11.5 | 21.3 ± 17.1 | 9 |
| TS | BNCI2014-001 | CRC r=0.05 | 9 | 25.5 ± 19.6 | 4.2 ± 8.9 | 17.6 ± 22.0 | 8 |
| TS | BNCI2014-001 | CRC r=0.10 | 9 | 44.2 ± 21.5 | 9.3 ± 11.5 | 21.1 ± 17.4 | 9 |
| TS | BNCI2014-001 | CRC r=0.15 | 9 | 58.5 ± 19.1 | 14.3 ± 12.6 | 24.7 ± 15.8 | 9 |
| TS | Cho2017 | No abstention | 49 | 100.0 ± 0.0 | 39.4 ± 8.7 | 39.4 ± 8.7 | 49 |
| TS | Cho2017 | Fixed threshold max p>=0.90 | 49 | 0.0 ± 0.2 | 0.0 ± 0.0 | 0.0 ± 0.0 | 2 |
| TS | Cho2017 | Source-matched threshold | 49 | 35.2 ± 14.1 | 10.2 ± 6.9 | 29.4 ± 13.5 | 49 |
| TS | Cho2017 | CP-singleton (alpha=0.10) | 49 | 35.2 ± 14.1 | 10.2 ± 6.9 | 29.4 ± 13.5 | 49 |
| TS | Cho2017 | CRC r=0.05 | 49 | 20.1 ± 12.2 | 5.1 ± 4.9 | 26.4 ± 16.9 | 49 |
| TS | Cho2017 | CRC r=0.10 | 49 | 34.8 ± 14.0 | 10.0 ± 6.8 | 29.3 ± 13.5 | 49 |
| TS | Cho2017 | CRC r=0.15 | 49 | 47.4 ± 14.1 | 15.0 ± 7.7 | 31.9 ± 11.6 | 49 |
| TS | ALL (pooled) | No abstention | 72 | 100.0 ± 0.0 | 38.4 ± 9.4 | 38.4 ± 9.4 | 72 |
| TS | ALL (pooled) | Fixed threshold max p>=0.90 | 72 | 1.6 ± 11.7 | 0.7 ± 5.9 | 20.8 ± 35.3 | 9 |
| TS | ALL (pooled) | Source-matched threshold | 72 | 35.8 ± 19.9 | 10.0 ± 10.1 | 26.4 ± 15.5 | 72 |
| TS | ALL (pooled) | CP-singleton (alpha=0.10) | 72 | 35.8 ± 19.9 | 10.0 ± 10.1 | 26.4 ± 15.5 | 72 |
| TS | ALL (pooled) | CRC r=0.05 | 72 | 20.2 ± 19.3 | 5.3 ± 8.9 | 24.8 ± 18.4 | 62 |
| TS | ALL (pooled) | CRC r=0.10 | 72 | 35.6 ± 19.9 | 9.9 ± 10.1 | 26.2 ± 15.5 | 72 |
| TS | ALL (pooled) | CRC r=0.15 | 72 | 48.8 ± 18.1 | 14.7 ± 10.2 | 30.0 ± 13.0 | 72 |


### T3.2 — AURC, empty-set and full-set rates

| pipeline | dataset | N | AURC (%) (all rules share the ranking) | AURC oracle (%) | no-abstention error (%) | CP empty-set rate \|C\|=0 (%) | CP full-set rate \|C\|=2 (%) |
|---|---|---|---|---|---|---|---|
| CSP | BNCI2014-002 | 14 | 27.5 ± 16.1 | 8.9 ± 5.7 | 36.0 ± 14.0 | 0.0 ± 0.0 | 62.8 ± 29.2 |
| CSP | BNCI2014-001 | 9 | 22.4 ± 17.5 | 6.4 ± 4.7 | 30.5 ± 13.4 | 0.0 ± 0.0 | 49.3 ± 21.2 |
| CSP | Cho2017 | 49 | 32.1 ± 13.4 | 10.1 ± 4.5 | 39.5 ± 10.7 | 0.0 ± 0.0 | 69.0 ± 24.3 |
| CSP | ALL (pooled) | 72 | 30.0 ± 14.6 | 9.4 ± 4.9 | 37.7 ± 12.0 | 0.0 ± 0.0 | 65.3 ± 25.5 |
| EA-CSP | BNCI2014-002 | 14 | 20.3 ± 13.8 | 6.3 ± 5.4 | 29.2 ± 14.9 | 0.0 ± 0.0 | 53.7 ± 36.1 |
| EA-CSP | BNCI2014-001 | 9 | 18.7 ± 16.1 | 4.9 ± 4.7 | 25.9 ± 14.1 | 0.0 ± 0.0 | 44.0 ± 15.1 |
| EA-CSP | Cho2017 | 49 | 27.3 ± 14.6 | 7.7 ± 4.9 | 34.0 ± 11.6 | 0.0 ± 0.0 | 58.9 ± 15.4 |
| EA-CSP | ALL (pooled) | 72 | 24.8 ± 14.8 | 7.1 ± 5.0 | 32.1 ± 12.8 | 0.0 ± 0.0 | 56.0 ± 21.2 |
| TS | BNCI2014-002 | 14 | 26.1 ± 11.7 | 9.5 ± 4.8 | 38.8 ± 9.3 | 0.0 ± 0.0 | 67.3 ± 32.8 |
| TS | BNCI2014-001 | 9 | 22.7 ± 15.9 | 7.0 ± 5.1 | 32.5 ± 12.4 | 0.0 ± 0.0 | 55.6 ± 21.6 |
| TS | Cho2017 | 49 | 31.6 ± 12.0 | 9.7 ± 3.9 | 39.4 ± 8.7 | 0.0 ± 0.0 | 64.8 ± 14.1 |
| TS | ALL (pooled) | 72 | 29.4 ± 12.7 | 9.4 ± 4.2 | 38.4 ± 9.4 | 0.0 ± 0.0 | 64.2 ± 19.9 |


### T3.3 — CRC: share of held-out subjects whose false-decisive rate exceeds r

_The CRC guarantee is for pooled-source exchangeability; under per-subject shift it need not hold for an individual subject. This table reports that empirical violation share (a finding, not a failure of the script)._

| pipeline | dataset | r (target FDR) | N | mean FDR (%) | targets with FDR > r (k/N) [CP 95% CI] | τ̂ mean (finite) | τ̂ = ∞ (count) | Dcal empirical L at τ̂ (mean, %) |
|---|---|---|---|---|---|---|---|---|
| CSP | BNCI2014-002 | 0.05 | 14 | 4.6 | 14.3% (2/14) [1.8, 42.8] | 0.751 | 0 | 4.9 |
| CSP | BNCI2014-002 | 0.1 | 14 | 9.8 | 28.6% (4/14) [8.4, 58.1] | 0.671 | 0 | 9.9 |
| CSP | BNCI2014-002 | 0.15 | 14 | 13.9 | 28.6% (4/14) [8.4, 58.1] | 0.622 | 0 | 14.9 |
| CSP | BNCI2014-001 | 0.05 | 9 | 4.4 | 33.3% (3/9) [7.5, 70.1] | 0.734 | 0 | 4.9 |
| CSP | BNCI2014-001 | 0.1 | 9 | 9.9 | 44.4% (4/9) [13.7, 78.8] | 0.667 | 0 | 9.9 |
| CSP | BNCI2014-001 | 0.15 | 9 | 14.5 | 44.4% (4/9) [13.7, 78.8] | 0.615 | 0 | 14.8 |
| CSP | Cho2017 | 0.05 | 49 | 5.1 | 22.4% (11/49) [11.8, 36.6] | 0.704 | 0 | 5.0 |
| CSP | Cho2017 | 0.1 | 49 | 10.0 | 36.7% (18/49) [23.4, 51.7] | 0.643 | 0 | 9.9 |
| CSP | Cho2017 | 0.15 | 49 | 14.8 | 38.8% (19/49) [25.2, 53.8] | 0.605 | 0 | 14.9 |
| CSP | ALL (pooled) | 0.05 | 72 | 4.9 | 22.2% (16/72) [13.3, 33.6] | 0.717 | 0 | 4.9 |
| CSP | ALL (pooled) | 0.1 | 72 | 10.0 | 36.1% (26/72) [25.1, 48.3] | 0.652 | 0 | 9.9 |
| CSP | ALL (pooled) | 0.15 | 72 | 14.6 | 37.5% (27/72) [26.4, 49.7] | 0.61 | 0 | 14.9 |
| EA-CSP | BNCI2014-002 | 0.05 | 14 | 7.1 | 14.3% (2/14) [1.8, 42.8] | 0.835 | 0 | 4.9 |
| EA-CSP | BNCI2014-002 | 0.1 | 14 | 10.8 | 21.4% (3/14) [4.7, 50.8] | 0.679 | 0 | 9.9 |
| EA-CSP | BNCI2014-002 | 0.15 | 14 | 15.0 | 28.6% (4/14) [8.4, 58.1] | 0.593 | 0 | 14.9 |
| EA-CSP | BNCI2014-001 | 0.05 | 9 | 4.6 | 44.4% (4/9) [13.7, 78.8] | 0.795 | 0 | 4.9 |
| EA-CSP | BNCI2014-001 | 0.1 | 9 | 9.2 | 44.4% (4/9) [13.7, 78.8] | 0.702 | 0 | 9.9 |
| EA-CSP | BNCI2014-001 | 0.15 | 9 | 15.0 | 55.6% (5/9) [21.2, 86.3] | 0.632 | 0 | 14.9 |
| EA-CSP | Cho2017 | 0.05 | 49 | 4.9 | 34.7% (17/49) [21.7, 49.6] | 0.730 | 0 | 5.0 |
| EA-CSP | Cho2017 | 0.1 | 49 | 9.8 | 38.8% (19/49) [25.2, 53.8] | 0.661 | 0 | 9.9 |
| EA-CSP | Cho2017 | 0.15 | 49 | 14.8 | 36.7% (18/49) [23.4, 51.7] | 0.616 | 0 | 14.9 |
| EA-CSP | ALL (pooled) | 0.05 | 72 | 5.3 | 31.9% (23/72) [21.4, 44.0] | 0.759 | 0 | 5.0 |
| EA-CSP | ALL (pooled) | 0.1 | 72 | 9.9 | 36.1% (26/72) [25.1, 48.3] | 0.67 | 0 | 9.9 |
| EA-CSP | ALL (pooled) | 0.15 | 72 | 14.8 | 37.5% (27/72) [26.4, 49.7] | 0.614 | 0 | 14.9 |
| TS | BNCI2014-002 | 0.05 | 14 | 6.9 | 14.3% (2/14) [1.8, 42.8] | 0.798 | 0 | 4.9 |
| TS | BNCI2014-002 | 0.1 | 14 | 9.7 | 14.3% (2/14) [1.8, 42.8] | 0.656 | 0 | 9.9 |
| TS | BNCI2014-002 | 0.15 | 14 | 14.2 | 21.4% (3/14) [4.7, 50.8] | 0.607 | 0 | 14.9 |
| TS | BNCI2014-001 | 0.05 | 9 | 4.2 | 22.2% (2/9) [2.8, 60.0] | 0.74 | 0 | 4.9 |
| TS | BNCI2014-001 | 0.1 | 9 | 9.3 | 22.2% (2/9) [2.8, 60.0] | 0.656 | 0 | 9.9 |
| TS | BNCI2014-001 | 0.15 | 9 | 14.3 | 44.4% (4/9) [13.7, 78.8] | 0.608 | 0 | 14.9 |
| TS | Cho2017 | 0.05 | 49 | 5.1 | 36.7% (18/49) [23.4, 51.7] | 0.66 | 0 | 4.9 |
| TS | Cho2017 | 0.1 | 49 | 10.0 | 34.7% (17/49) [21.7, 49.6] | 0.618 | 0 | 9.9 |
| TS | Cho2017 | 0.15 | 49 | 15.0 | 36.7% (18/49) [23.4, 51.7] | 0.591 | 0 | 14.9 |
| TS | ALL (pooled) | 0.05 | 72 | 5.3 | 30.6% (22/72) [20.2, 42.5] | 0.697 | 0 | 4.9 |
| TS | ALL (pooled) | 0.1 | 72 | 9.9 | 29.2% (21/72) [19.0, 41.1] | 0.630 | 0 | 9.9 |
| TS | ALL (pooled) | 0.15 | 72 | 14.7 | 34.7% (25/72) [23.9, 46.9] | 0.596 | 0 | 14.9 |


### T3.4 — Binary equivalence: source-matched threshold vs CP-singleton, and singleton ≡ threshold on max p̂

| pipeline | dataset | N | mean decision agreement matched vs CP on target (%) | max \|τ_matched − τ_CP\| (finite) | singleton ≠ threshold-rule mismatches (total count) |
|---|---|---|---|---|---|
| CSP | BNCI2014-002 | 14 | 100.0 | 0.000405 | 0 |
| CSP | BNCI2014-001 | 9 | 100.0 | 0.000267 | 0 |
| CSP | Cho2017 | 49 | 100.0 | 0.000197 | 0 |
| CSP | ALL (pooled) | 72 | 100.0 | 0.000405 | 0 |
| EA-CSP | BNCI2014-002 | 14 | 100.0 | 0.000451 | 0 |
| EA-CSP | BNCI2014-001 | 9 | 100.0 | 0.000715 | 0 |
| EA-CSP | Cho2017 | 49 | 100.0 | 0.000226 | 0 |
| EA-CSP | ALL (pooled) | 72 | 100.0 | 0.000715 | 0 |
| TS | BNCI2014-002 | 14 | 100.0 | 0.000791 | 0 |
| TS | BNCI2014-001 | 9 | 100.0 | 0.000491 | 0 |
| TS | Cho2017 | 49 | 100.0 | 0.000101 | 0 |
| TS | ALL (pooled) | 72 | 100.0 | 0.000791 | 0 |


### T3.5 — Paired Wilcoxon contrasts (CSP pipeline; subject = unit; identical Wilcoxon p for ties/zero differences is NA)

_Holm families: F3a = 3 metrics (CP vs fixed 0.90); F3b = 2 metrics (matched vs CP); F3c = 2 metrics (CRC 0.10 vs CP); F3d = 1 metric. Within each dataset (+ pooled)._

| Holm family | group | contrast (A − B) | metric | N | mean diff | 95% CI (boot) | p_raw | p_raw (exact) | p_holm | p_holm (exact) |
|---|---|---|---|---|---|---|---|---|---|---|
| F3a BNCI2014-002 | BNCI2014-002 | CP-singleton − Fixed 0.90 | decisive rate | 14 | +34.4 | [+21.2, +47.3] | <0.001 | 1.221e-04 | <0.001 | 3.662e-04 |
| F3a BNCI2014-002 | BNCI2014-002 | CP-singleton − Fixed 0.90 | false-decisive rate | 14 | +8.8 | [+3.5, +14.9] | 0.00145 | 1.454e-03 | 0.00291 | 2.908e-03 |
| F3a BNCI2014-002 | BNCI2014-002 | CP-singleton − Fixed 0.90 | conditional risk | 6 | +4.9 | [-0.9, +11.2] | 0.312 | 3.125e-01 | 0.312 | 3.125e-01 |
| F3b BNCI2014-002 | BNCI2014-002 | Source-matched − CP-singleton | decisive rate | 14 | +0.0 | [+0.0, +0.0] | NA | NA | NA | NA |
| F3b BNCI2014-002 | BNCI2014-002 | Source-matched − CP-singleton | false-decisive rate | 14 | +0.0 | [+0.0, +0.0] | NA | NA | NA | NA |
| F3c BNCI2014-002 | BNCI2014-002 | CRC r=0.10 − CP-singleton | decisive rate | 14 | -0.1 | [-0.2, +0.0] | 0.157 | 1.573e-01 | 0.157 | 1.573e-01 |
| F3c BNCI2014-002 | BNCI2014-002 | CRC r=0.10 − CP-singleton | false-decisive rate | 14 | +0.0 | [+0.0, +0.0] | NA | NA | NA | NA |
| F3d BNCI2014-002 | BNCI2014-002 | CP-singleton − No abstention | conditional risk | 14 | -12.7 | [-20.1, -5.5] | 0.00403 | 4.028e-03 | 0.00403 | 4.028e-03 |
| F3a BNCI2014-001 | BNCI2014-001 | CP-singleton − Fixed 0.90 | decisive rate | 9 | +43.4 | [+34.1, +52.9] | 0.00391 | 3.906e-03 | 0.0117 | 1.172e-02 |
| F3a BNCI2014-001 | BNCI2014-001 | CP-singleton − Fixed 0.90 | false-decisive rate | 9 | +9.4 | [+5.7, +13.5] | 0.00391 | 3.906e-03 | 0.0117 | 1.172e-02 |
| F3a BNCI2014-001 | BNCI2014-001 | CP-singleton − Fixed 0.90 | conditional risk | 7 | +6.2 | [-4.2, +13.3] | 0.297 | 2.969e-01 | 0.297 | 2.969e-01 |
| F3b BNCI2014-001 | BNCI2014-001 | Source-matched − CP-singleton | decisive rate | 9 | +0.0 | [+0.0, +0.0] | NA | NA | NA | NA |
| F3b BNCI2014-001 | BNCI2014-001 | Source-matched − CP-singleton | false-decisive rate | 9 | +0.0 | [+0.0, +0.0] | NA | NA | NA | NA |
| F3c BNCI2014-001 | BNCI2014-001 | CRC r=0.10 − CP-singleton | decisive rate | 9 | -0.1 | [-0.2, +0.0] | 1.00 | 1.000e+00 | 1.00 | 1.000e+00 |
| F3c BNCI2014-001 | BNCI2014-001 | CRC r=0.10 − CP-singleton | false-decisive rate | 9 | +0.0 | [+0.0, +0.0] | NA | NA | NA | NA |
| F3d BNCI2014-001 | BNCI2014-001 | CP-singleton − No abstention | conditional risk | 9 | -7.0 | [-12.0, -1.8] | 0.0391 | 3.906e-02 | 0.0391 | 3.906e-02 |
| F3a Cho2017 | Cho2017 | CP-singleton − Fixed 0.90 | decisive rate | 49 | +30.7 | [+24.3, +37.7] | <0.001 | 1.109e-09 | <0.001 | 3.327e-09 |
| F3a Cho2017 | Cho2017 | CP-singleton − Fixed 0.90 | false-decisive rate | 49 | +10.0 | [+6.8, +13.5] | <0.001 | 1.113e-08 | <0.001 | 2.227e-08 |
| F3a Cho2017 | Cho2017 | CP-singleton − Fixed 0.90 | conditional risk | 7 | +5.6 | [-19.2, +27.0] | 0.688 | 6.875e-01 | 0.688 | 6.875e-01 |
| F3b Cho2017 | Cho2017 | Source-matched − CP-singleton | decisive rate | 49 | +0.0 | [+0.0, +0.0] | NA | NA | NA | NA |
| F3b Cho2017 | Cho2017 | Source-matched − CP-singleton | false-decisive rate | 49 | +0.0 | [+0.0, +0.0] | NA | NA | NA | NA |
| F3c Cho2017 | Cho2017 | CRC r=0.10 − CP-singleton | decisive rate | 49 | -0.1 | [-0.1, -0.0] | 0.0339 | 3.389e-02 | 0.0678 | 6.779e-02 |
| F3c Cho2017 | Cho2017 | CRC r=0.10 − CP-singleton | false-decisive rate | 49 | -0.0 | [-0.1, +0.0] | 0.102 | 1.025e-01 | 0.102 | 1.025e-01 |
| F3d Cho2017 | Cho2017 | CP-singleton − No abstention | conditional risk | 49 | -8.0 | [-12.5, -2.7] | <0.001 | 1.989e-05 | <0.001 | 1.989e-05 |
| F3a ALL (pooled) | ALL (pooled) | CP-singleton − Fixed 0.90 | decisive rate | 72 | +33.0 | [+27.8, +38.5] | <0.001 | 1.658e-13 | <0.001 | 4.974e-13 |
| F3a ALL (pooled) | ALL (pooled) | CP-singleton − Fixed 0.90 | false-decisive rate | 72 | +9.7 | [+7.2, +12.3] | <0.001 | 2.396e-12 | <0.001 | 4.792e-12 |
| F3a ALL (pooled) | ALL (pooled) | CP-singleton − Fixed 0.90 | conditional risk | 20 | +5.6 | [-3.7, +14.1] | 0.107 | 1.075e-01 | 0.107 | 1.075e-01 |
| F3b ALL (pooled) | ALL (pooled) | Source-matched − CP-singleton | decisive rate | 72 | +0.0 | [+0.0, +0.0] | NA | NA | NA | NA |
| F3b ALL (pooled) | ALL (pooled) | Source-matched − CP-singleton | false-decisive rate | 72 | +0.0 | [+0.0, +0.0] | NA | NA | NA | NA |
| F3c ALL (pooled) | ALL (pooled) | CRC r=0.10 − CP-singleton | decisive rate | 72 | -0.1 | [-0.1, -0.0] | 0.0106 | 1.061e-02 | 0.0212 | 2.123e-02 |
| F3c ALL (pooled) | ALL (pooled) | CRC r=0.10 − CP-singleton | false-decisive rate | 72 | -0.0 | [-0.0, +0.0] | 0.102 | 1.025e-01 | 0.102 | 1.025e-01 |
| F3d ALL (pooled) | ALL (pooled) | CP-singleton − No abstention | conditional risk | 72 | -8.8 | [-12.3, -5.0] | <0.001 | 1.500e-07 | <0.001 | 1.500e-07 |


## ۴. نسبت چگالی و ESS (Section 4)

**Reading guide.** Importance weighting corrects covariate shift only; if P(Y|X) also changes it cannot help. ESS and domain-AUC are *diagnostic evidence*, not a proof of why weighting fails. The domain classifier is cross-fitted (5 folds; source folds by subject, target folds random); weights are w = p/(1−p) with class_weight='balanced', clipped at the source 99th percentile (same cap for w(x_test)). The weighting is transductive: it uses the *unlabeled* target trials (stated in the paper).


### T4.1 — Density-ratio weighted CP vs Standard CP (LOSO, α = 0.10)

| dataset | pipeline | N | weights from | Standard Cov (%) | DR-weighted Cov (%) | Standard \|Cov−0.90\| (pp) | DR-weighted \|Cov−0.90\| (pp) | Standard size | DR-weighted size | Standard under-cov (k/N) | DR-weighted under-cov (k/N) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| BNCI2014-002 | CSP | 14 | csp_raw | 90.2 ± 12.7 | 88.6 ± 14.8 | 11.0 ± 5.6 | 10.8 ± 9.7 | 1.63 ± 0.292 | 1.57 ± 0.342 | 28.6% (4/14) | 21.4% (3/14) |
| BNCI2014-002 | EA-CSP | 14 | csp_ea | 89.2 ± 17.0 | 93.1 ± 8.1 | 11.8 ± 11.8 | 6.9 ± 4.9 | 1.54 ± 0.361 | 1.59 ± 0.351 | 21.4% (3/14) | 14.3% (2/14) |
| BNCI2014-002 | TS | 14 | ts_raw | 90.3 ± 17.3 | 85.2 ± 16.7 | 11.7 ± 12.3 | 11.1 ± 13.1 | 1.67 ± 0.328 | 1.53 ± 0.34 | 14.3% (2/14) | 28.6% (4/14) |
| BNCI2014-001 | CSP | 9 | csp_raw | 90.1 ± 7.0 | 88.0 ± 9.8 | 5.4 ± 4.0 | 8.4 ± 4.6 | 1.49 ± 0.212 | 1.48 ± 0.296 | 22.2% (2/9) | 44.4% (4/9) |
| BNCI2014-001 | EA-CSP | 9 | csp_ea | 90.8 ± 6.7 | 90.8 ± 6.3 | 6.0 ± 2.2 | 5.7 ± 2.2 | 1.44 ± 0.151 | 1.44 ± 0.165 | 22.2% (2/9) | 22.2% (2/9) |
| BNCI2014-001 | TS | 9 | ts_raw | 90.6 ± 11.5 | 89.0 ± 14.6 | 7.4 ± 8.4 | 10.3 ± 9.8 | 1.56 ± 0.216 | 1.55 ± 0.315 | 11.1% (1/9) | 22.2% (2/9) |
| Cho2017 | CSP | 49 | csp_raw | 90.0 ± 12.0 | 89.5 ± 11.0 | 8.7 ± 8.3 | 8.1 ± 7.4 | 1.69 ± 0.243 | 1.66 ± 0.227 | 20.4% (10/49) | 24.5% (12/49) |
| Cho2017 | EA-CSP | 49 | csp_ea | 90.1 ± 6.8 | 89.9 ± 6.5 | 5.2 ± 4.3 | 4.7 ± 4.4 | 1.59 ± 0.154 | 1.58 ± 0.117 | 20.4% (10/49) | 18.4% (9/49) |
| Cho2017 | TS | 49 | ts_raw | 89.8 ± 6.9 | 91.3 ± 8.4 | 5.1 ± 4.7 | 7.0 ± 4.8 | 1.65 ± 0.141 | 1.70 ± 0.208 | 14.3% (7/49) | 20.4% (10/49) |
| ALL (pooled) | CSP | 72 | csp_raw | 90.0 ± 11.5 | 89.1 ± 11.5 | 8.7 ± 7.5 | 8.7 ± 7.6 | 1.65 ± 0.255 | 1.62 ± 0.264 | 22.2% (16/72) | 26.4% (19/72) |
| ALL (pooled) | EA-CSP | 72 | csp_ea | 90.0 ± 9.4 | 90.6 ± 6.8 | 6.6 ± 6.7 | 5.3 ± 4.4 | 1.56 ± 0.212 | 1.57 ± 0.193 | 20.8% (15/72) | 18.1% (13/72) |
| ALL (pooled) | TS | 72 | ts_raw | 90.0 ± 10.1 | 89.9 ± 11.4 | 6.6 ± 7.6 | 8.2 ± 7.8 | 1.64 ± 0.199 | 1.65 ± 0.26 | 13.9% (10/72) | 22.2% (16/72) |


### T4.2 — Paired tests for T4.1 (+ comparison with the earlier heuristic covariance weighting)

_Holm families: F4a = 3 pipelines (|dev|), F4b = 3 pipelines (set size), F4h = single contrast; within each dataset (+ pooled)._

| Holm family | group | contrast (A − B) | metric | N | mean diff | 95% CI (boot) | p_raw | p_raw (exact) | p_holm | p_holm (exact) |
|---|---|---|---|---|---|---|---|---|---|---|
| F4a BNCI2014-002 \|dev\| | BNCI2014-002 | DR-weighted vs Standard [CSP] | \|Cov−0.90\| | 14 | -0.2 | [-2.6, +2.4] | 0.572 | 5.715e-01 | 0.889 | 8.886e-01 |
| F4b BNCI2014-002 size | BNCI2014-002 | DR-weighted vs Standard [CSP] | set size | 14 | -0.0540 | [-0.143, 0.0692] | 0.0735 | 7.345e-02 | 0.147 | 1.469e-01 |
| F4a BNCI2014-002 \|dev\| | BNCI2014-002 | DR-weighted vs Standard [EA-CSP] | \|Cov−0.90\| | 14 | -4.9 | [-10.9, +0.0] | 0.209 | 2.087e-01 | 0.626 | 6.262e-01 |
| F4b BNCI2014-002 size | BNCI2014-002 | DR-weighted vs Standard [EA-CSP] | set size | 14 | 0.0487 | [-0.158, 0.298] | 0.65 | 6.496e-01 | 0.65 | 6.496e-01 |
| F4a BNCI2014-002 \|dev\| | BNCI2014-002 | DR-weighted vs Standard [TS] | \|Cov−0.90\| | 14 | -0.6 | [-3.2, +2.4] | 0.444 | 4.443e-01 | 0.889 | 8.886e-01 |
| F4b BNCI2014-002 size | BNCI2014-002 | DR-weighted vs Standard [TS] | set size | 14 | -0.142 | [-0.247, -0.0371] | 0.0342 | 3.417e-02 | 0.103 | 1.025e-01 |
| F4a BNCI2014-001 \|dev\| | BNCI2014-001 | DR-weighted vs Standard [CSP] | \|Cov−0.90\| | 9 | +2.9 | [+0.2, +6.3] | 0.0977 | 9.766e-02 | 0.293 | 2.930e-01 |
| F4b BNCI2014-001 size | BNCI2014-001 | DR-weighted vs Standard [CSP] | set size | 9 | -0.00965 | [-0.177, 0.156] | 0.820 | 8.203e-01 | 1.00 | 1.000e+00 |
| F4a BNCI2014-001 \|dev\| | BNCI2014-001 | DR-weighted vs Standard [EA-CSP] | \|Cov−0.90\| | 9 | -0.3 | [-0.6, +0.0] | 0.25 | 2.500e-01 | 0.293 | 2.930e-01 |
| F4b BNCI2014-001 size | BNCI2014-001 | DR-weighted vs Standard [EA-CSP] | set size | 9 | -0.00347 | [-0.0224, 0.0100] | 0.844 | 8.438e-01 | 1.00 | 1.000e+00 |
| F4a BNCI2014-001 \|dev\| | BNCI2014-001 | DR-weighted vs Standard [TS] | \|Cov−0.90\| | 9 | +2.9 | [+0.0, +6.7] | 0.125 | 1.250e-01 | 0.293 | 2.930e-01 |
| F4b BNCI2014-001 size | BNCI2014-001 | DR-weighted vs Standard [TS] | set size | 9 | -0.00926 | [-0.147, 0.123] | 0.910 | 9.102e-01 | 1.00 | 1.000e+00 |
| F4a Cho2017 \|dev\| | Cho2017 | DR-weighted vs Standard [CSP] | \|Cov−0.90\| | 49 | -0.6 | [-2.1, +0.9] | 0.336 | 3.361e-01 | 0.672 | 6.723e-01 |
| F4b Cho2017 size | Cho2017 | DR-weighted vs Standard [CSP] | set size | 49 | -0.0317 | [-0.0701, 0.0108] | 0.0329 | 3.286e-02 | 0.0657 | 6.572e-02 |
| F4a Cho2017 \|dev\| | Cho2017 | DR-weighted vs Standard [EA-CSP] | \|Cov−0.90\| | 49 | -0.4 | [-1.1, +0.1] | 0.343 | 3.429e-01 | 0.672 | 6.723e-01 |
| F4b Cho2017 size | Cho2017 | DR-weighted vs Standard [EA-CSP] | set size | 49 | -0.00430 | [-0.0230, 0.0169] | 0.158 | 1.580e-01 | 0.158 | 1.580e-01 |
| F4a Cho2017 \|dev\| | Cho2017 | DR-weighted vs Standard [TS] | \|Cov−0.90\| | 49 | +1.9 | [+0.9, +3.0] | <0.001 | 2.700e-04 | <0.001 | 8.099e-04 |
| F4b Cho2017 size | Cho2017 | DR-weighted vs Standard [TS] | set size | 49 | 0.0528 | [0.00735, 0.0918] | 0.00272 | 2.723e-03 | 0.00817 | 8.169e-03 |
| F4a ALL (pooled) \|dev\| | ALL (pooled) | DR-weighted vs Standard [CSP] | \|Cov−0.90\| | 72 | -0.1 | [-1.4, +1.1] | 0.704 | 7.039e-01 | 0.704 | 7.039e-01 |
| F4b ALL (pooled) size | ALL (pooled) | DR-weighted vs Standard [CSP] | set size | 72 | -0.0333 | [-0.0723, 0.00951] | 0.00732 | 7.324e-03 | 0.022 | 2.197e-02 |
| F4a ALL (pooled) \|dev\| | ALL (pooled) | DR-weighted vs Standard [EA-CSP] | \|Cov−0.90\| | 72 | -1.3 | [-2.7, -0.2] | 0.0856 | 8.559e-02 | 0.171 | 1.712e-01 |
| F4b ALL (pooled) size | ALL (pooled) | DR-weighted vs Standard [EA-CSP] | set size | 72 | 0.0061 | [-0.0364, 0.0588] | 0.0829 | 8.294e-02 | 0.166 | 1.659e-01 |
| F4a ALL (pooled) \|dev\| | ALL (pooled) | DR-weighted vs Standard [TS] | \|Cov−0.90\| | 72 | +1.6 | [+0.6, +2.6] | 0.00108 | 1.077e-03 | 0.00323 | 3.232e-03 |
| F4b ALL (pooled) size | ALL (pooled) | DR-weighted vs Standard [TS] | set size | 72 | 0.00729 | [-0.0364, 0.0495] | 0.290 | 2.904e-01 | 0.290 | 2.904e-01 |
| F4h BNCI2014-002 | BNCI2014-002 | DR-weighted − heuristic Cov-weighted [CSP] | \|Cov−0.90\| | 14 | -0.5 | [-2.9, +2.2] | 0.409 | 4.090e-01 | 0.409 | 4.090e-01 |
| F4h BNCI2014-001 | BNCI2014-001 | DR-weighted − heuristic Cov-weighted [CSP] | \|Cov−0.90\| | 9 | +2.8 | [+0.2, +5.9] | 0.0703 | 7.031e-02 | 0.0703 | 7.031e-02 |
| F4h Cho2017 | Cho2017 | DR-weighted − heuristic Cov-weighted [CSP] | \|Cov−0.90\| | 49 | -0.7 | [-2.1, +0.8] | 0.227 | 2.273e-01 | 0.227 | 2.273e-01 |
| F4h ALL (pooled) | ALL (pooled) | DR-weighted − heuristic Cov-weighted [CSP] | \|Cov−0.90\| | 72 | -0.2 | [-1.4, +1.0] | 0.479 | 4.785e-01 | 0.479 | 4.785e-01 |


### T4.3 — Effective sample size and domain-classifier AUC (cross-fitted)

_ESS = (Σw)²/Σw² over the (clipped) source weights; AUC computed on the out-of-fold domain probabilities (source = 0, target = 1)._

| dataset | space | N | ESS/n_src mean ± SD | ESS/n_src min | ESS (absolute) mean | domain AUC (OOF) mean ± SD | AUC min / max | source trials clipped at p99 (%) |
|---|---|---|---|---|---|---|---|---|
| BNCI2014-002 | csp_raw | 14 | 0.0791 ± 0.0562 | 0.0176 | 164 | 0.920 ± 0.0812 | 0.723 / 0.999 | 1.0 |
| BNCI2014-002 | csp_ea | 14 | 0.543 ± 0.274 | 0.0251 | 1130 | 0.685 ± 0.152 | 0.484 / 0.981 | 1.0 |
| BNCI2014-002 | ts_raw | 14 | 0.0729 ± 0.0787 | 0.0246 | 152 | 0.810 ± 0.179 | 0.352 / 0.997 | 0.4 |
| BNCI2014-002 | ts_ea | 14 | 0.346 ± 0.221 | 0.0512 | 719 | 0.708 ± 0.144 | 0.527 / 0.996 | 0.9 |
| BNCI2014-001 | csp_raw | 9 | 0.081 ± 0.0504 | 0.0230 | 187 | 0.885 ± 0.0677 | 0.754 / 0.964 | 1.0 |
| BNCI2014-001 | csp_ea | 9 | 0.723 ± 0.202 | 0.338 | 1670 | 0.613 ± 0.0662 | 0.505 / 0.729 | 1.0 |
| BNCI2014-001 | ts_raw | 9 | 0.0438 ± 0.0202 | 0.0218 | 101 | 0.847 ± 0.0821 | 0.738 / 0.993 | 0.5 |
| BNCI2014-001 | ts_ea | 9 | 0.302 ± 0.184 | 0.0437 | 697 | 0.625 ± 0.0617 | 0.561 / 0.741 | 1.0 |
| Cho2017 | csp_raw | 49 | 0.123 ± 0.112 | 0.0122 | 1190 | 0.920 ± 0.0689 | 0.714 / 1.00 | 1.0 |
| Cho2017 | csp_ea | 49 | 0.827 ± 0.185 | 0.117 | 8010 | 0.594 ± 0.0847 | 0.440 / 0.804 | 1.0 |
| Cho2017 | ts_raw | 49 | 0.0207 ± 0.00521 | 0.0133 | 200 | 0.957 ± 0.0388 | 0.844 / 1.00 | 0.8 |
| Cho2017 | ts_ea | 49 | 0.368 ± 0.227 | 0.0209 | 3560 | 0.759 ± 0.104 | 0.608 / 0.976 | 1.0 |
| ALL (pooled) | csp_raw | 72 | 0.109 ± 0.0989 | 0.0122 | 863 | 0.916 ± 0.0712 | 0.714 / 1.00 | 1.0 |
| ALL (pooled) | csp_ea | 72 | 0.759 ± 0.232 | 0.0251 | 5880 | 0.614 ± 0.104 | 0.440 / 0.981 | 1.0 |
| ALL (pooled) | ts_raw | 72 | 0.0337 ± 0.0404 | 0.0133 | 178 | 0.915 ± 0.108 | 0.352 / 1.00 | 0.7 |
| ALL (pooled) | ts_ea | 72 | 0.355 ± 0.22 | 0.0209 | 2650 | 0.732 ± 0.116 | 0.527 / 0.996 | 1.0 |


### T4.4 — Unlabeled predictors of coverage deviation: Spearman ρ (subject = unit, bootstrap CI over subjects)

_Predictors use only unlabeled target information. Outcome |Cov−0.90| = Standard-CP coverage deviation of the stated pipeline (LOSO-full). The pooled row ranks predictor and outcome within each dataset before pooling. Few subjects/events: exploratory._

| outcome pipeline | dataset | predictor | N | Spearman ρ with \|Cov−0.90\| | 95% bootstrap CI |
|---|---|---|---|---|---|
| CSP | BNCI2014-002 | ESS/n_src [csp_raw] | 14 | -0.296 | [-0.755, 0.281] |
| CSP | BNCI2014-002 | domain AUC [csp_raw] | 14 | 0.144 | [-0.438, 0.632] |
| CSP | BNCI2014-002 | mean log w(x_test) [csp_raw] | 14 | 0.338 | [-0.279, 0.790] |
| CSP | BNCI2014-002 | Riemannian distance to source mean | 14 | 0.457 | [-0.178, 0.894] |
| CSP | BNCI2014-001 | ESS/n_src [csp_raw] | 9 | 0.151 | [-0.622, 0.737] |
| CSP | BNCI2014-001 | domain AUC [csp_raw] | 9 | 0.126 | [-0.735, 0.684] |
| CSP | BNCI2014-001 | mean log w(x_test) [csp_raw] | 9 | -0.142 | [-0.826, 0.579] |
| CSP | BNCI2014-001 | Riemannian distance to source mean | 9 | 0.251 | [-0.635, 0.932] |
| CSP | Cho2017 | ESS/n_src [csp_raw] | 49 | -0.188 | [-0.462, 0.104] |
| CSP | Cho2017 | domain AUC [csp_raw] | 49 | 0.249 | [-0.0524, 0.512] |
| CSP | Cho2017 | mean log w(x_test) [csp_raw] | 49 | 0.193 | [-0.109, 0.473] |
| CSP | Cho2017 | Riemannian distance to source mean | 49 | 0.115 | [-0.162, 0.367] |
| CSP | ALL (pooled) | ESS/n_src [csp_raw] | 72 | -0.182 | [-0.399, 0.0582] |
| CSP | ALL (pooled) | domain AUC [csp_raw] | 72 | 0.280 | [0.0571, 0.481] |
| CSP | ALL (pooled) | mean log w(x_test) [csp_raw] | 72 | 0.180 | [-0.0715, 0.408] |
| CSP | ALL (pooled) | Riemannian distance to source mean | 72 | 0.0705 | [-0.162, 0.297] |
| CSP | ALL (pooled, within-dataset ranks) | ESS/n_src [csp_raw] | 72 | -0.178 | [-0.389, 0.0568] |
| CSP | ALL (pooled, within-dataset ranks) | domain AUC [csp_raw] | 72 | 0.22 | [-0.0122, 0.429] |
| CSP | ALL (pooled, within-dataset ranks) | mean log w(x_test) [csp_raw] | 72 | 0.185 | [-0.0544, 0.405] |
| CSP | ALL (pooled, within-dataset ranks) | Riemannian distance to source mean | 72 | 0.196 | [-0.0374, 0.406] |
| EA-CSP | BNCI2014-002 | ESS/n_src [csp_ea] | 14 | -0.396 | [-0.876, 0.228] |
| EA-CSP | BNCI2014-002 | domain AUC [csp_ea] | 14 | 0.568 | [-0.0091, 0.928] |
| EA-CSP | BNCI2014-002 | mean log w(x_test) [csp_ea] | 14 | 0.526 | [-0.094, 0.906] |
| EA-CSP | BNCI2014-002 | Riemannian distance to source mean | 14 | 0.519 | [-0.0343, 0.838] |
| EA-CSP | BNCI2014-001 | ESS/n_src [csp_ea] | 9 | -0.417 | [-0.897, 0.327] |
| EA-CSP | BNCI2014-001 | domain AUC [csp_ea] | 9 | 0.35 | [-0.461, 0.983] |
| EA-CSP | BNCI2014-001 | mean log w(x_test) [csp_ea] | 9 | 0.0833 | [-0.684, 0.826] |
| EA-CSP | BNCI2014-001 | Riemannian distance to source mean | 9 | -0.217 | [-0.892, 0.583] |
| EA-CSP | Cho2017 | ESS/n_src [csp_ea] | 49 | -0.186 | [-0.463, 0.113] |
| EA-CSP | Cho2017 | domain AUC [csp_ea] | 49 | 0.163 | [-0.125, 0.435] |
| EA-CSP | Cho2017 | mean log w(x_test) [csp_ea] | 49 | 0.205 | [-0.0626, 0.451] |
| EA-CSP | Cho2017 | Riemannian distance to source mean | 49 | -0.220 | [-0.465, 0.0481] |
| EA-CSP | ALL (pooled) | ESS/n_src [csp_ea] | 72 | -0.359 | [-0.574, -0.111] |
| EA-CSP | ALL (pooled) | domain AUC [csp_ea] | 72 | 0.319 | [0.0661, 0.539] |
| EA-CSP | ALL (pooled) | mean log w(x_test) [csp_ea] | 72 | 0.363 | [0.129, 0.564] |
| EA-CSP | ALL (pooled) | Riemannian distance to source mean | 72 | -0.336 | [-0.525, -0.129] |
| EA-CSP | ALL (pooled, within-dataset ranks) | ESS/n_src [csp_ea] | 72 | -0.243 | [-0.475, 0.00159] |
| EA-CSP | ALL (pooled, within-dataset ranks) | domain AUC [csp_ea] | 72 | 0.252 | [0.0122, 0.475] |
| EA-CSP | ALL (pooled, within-dataset ranks) | mean log w(x_test) [csp_ea] | 72 | 0.243 | [0.0124, 0.451] |
| EA-CSP | ALL (pooled, within-dataset ranks) | Riemannian distance to source mean | 72 | -0.0821 | [-0.308, 0.144] |
| TS | BNCI2014-002 | ESS/n_src [ts_raw] | 14 | -0.343 | [-0.643, 0.147] |
| TS | BNCI2014-002 | domain AUC [ts_raw] | 14 | 0.505 | [-0.0436, 0.797] |
| TS | BNCI2014-002 | mean log w(x_test) [ts_raw] | 14 | -0.35 | [-0.817, 0.220] |
| TS | BNCI2014-002 | Riemannian distance to source mean | 14 | 0.206 | [-0.365, 0.654] |
| TS | BNCI2014-001 | ESS/n_src [ts_raw] | 9 | 0.0672 | [-0.855, 0.932] |
| TS | BNCI2014-001 | domain AUC [ts_raw] | 9 | -0.655 | [-0.960, 0.105] |
| TS | BNCI2014-001 | mean log w(x_test) [ts_raw] | 9 | -0.445 | [-0.951, 0.493] |
| TS | BNCI2014-001 | Riemannian distance to source mean | 9 | -0.378 | [-0.849, 0.465] |
| TS | Cho2017 | ESS/n_src [ts_raw] | 49 | -0.0821 | [-0.353, 0.207] |
| TS | Cho2017 | domain AUC [ts_raw] | 49 | 0.0561 | [-0.236, 0.340] |
| TS | Cho2017 | mean log w(x_test) [ts_raw] | 49 | 0.0870 | [-0.202, 0.364] |
| TS | Cho2017 | Riemannian distance to source mean | 49 | 0.0725 | [-0.232, 0.369] |
| TS | ALL (pooled) | ESS/n_src [ts_raw] | 72 | 0.19 | [-0.0294, 0.393] |
| TS | ALL (pooled) | domain AUC [ts_raw] | 72 | -0.0767 | [-0.311, 0.157] |
| TS | ALL (pooled) | mean log w(x_test) [ts_raw] | 72 | -0.0313 | [-0.267, 0.208] |
| TS | ALL (pooled) | Riemannian distance to source mean | 72 | -0.202 | [-0.417, 0.0385] |
| TS | ALL (pooled, within-dataset ranks) | ESS/n_src [ts_raw] | 72 | -0.108 | [-0.324, 0.117] |
| TS | ALL (pooled, within-dataset ranks) | domain AUC [ts_raw] | 72 | 0.0587 | [-0.177, 0.292] |
| TS | ALL (pooled, within-dataset ranks) | mean log w(x_test) [ts_raw] | 72 | -0.0527 | [-0.289, 0.180] |
| TS | ALL (pooled, within-dataset ranks) | Riemannian distance to source mean | 72 | 0.0456 | [-0.196, 0.282] |


### T4.5 — Predicting the under-coverage indicator (Cov < 85%) from ONE unlabeled predictor: LOSO AUC

_Leave-one-subject-out logistic regression on a single standardised predictor, AUC on the held-out scores. Events are rare (e.g., 4/14, 1/9, 10/49 for CSP): exploratory; AUC < 0.5 = learned direction did not generalise._

| outcome pipeline | dataset | predictor | N | under-cov events (<85%) | LOSO AUC [95% bootstrap CI] |
|---|---|---|---|---|---|
| CSP | BNCI2014-002 | ESS/n_src [csp_raw] | 14 | 4/14 | 0.400 [0.0909, 0.697] |
| CSP | BNCI2014-002 | domain AUC [csp_raw] | 14 | 4/14 | 0.400 [0.111, 0.727] |
| CSP | BNCI2014-002 | mean log w(x_test) [csp_raw] | 14 | 4/14 | 0.675 [0.356, 0.952] |
| CSP | BNCI2014-002 | Riemannian distance to source mean | 14 | 4/14 | 0.450 [0.0909, 0.818] |
| CSP | BNCI2014-001 | ESS/n_src [csp_raw] | 9 | 2/9 | 0 [0, 0] |
| CSP | BNCI2014-001 | domain AUC [csp_raw] | 9 | 2/9 | 0 [0, 0] |
| CSP | BNCI2014-001 | mean log w(x_test) [csp_raw] | 9 | 2/9 | 0.0714 [0, 0.333] |
| CSP | BNCI2014-001 | Riemannian distance to source mean | 9 | 2/9 | 0.571 [0.167, 1.00] |
| CSP | Cho2017 | ESS/n_src [csp_raw] | 49 | 10/49 | 0.526 [0.344, 0.705] |
| CSP | Cho2017 | domain AUC [csp_raw] | 49 | 10/49 | 0.503 [0.312, 0.692] |
| CSP | Cho2017 | mean log w(x_test) [csp_raw] | 49 | 10/49 | 0.628 [0.409, 0.836] |
| CSP | Cho2017 | Riemannian distance to source mean | 49 | 10/49 | 0 [0, 0] |
| CSP | ALL (pooled) | ESS/n_src [csp_raw] | 72 | 16/72 | 0.542 [0.367, 0.694] |
| CSP | ALL (pooled) | domain AUC [csp_raw] | 72 | 16/72 | 0.411 [0.259, 0.557] |
| CSP | ALL (pooled) | mean log w(x_test) [csp_raw] | 72 | 16/72 | 0.604 [0.433, 0.753] |
| CSP | ALL (pooled) | Riemannian distance to source mean | 72 | 16/72 | 0.575 [0.421, 0.721] |
| EA-CSP | BNCI2014-002 | ESS/n_src [csp_ea] | 14 | 3/14 | 0.727 [0.275, 1.00] |
| EA-CSP | BNCI2014-002 | domain AUC [csp_ea] | 14 | 3/14 | 0.788 [0.25, 1.00] |
| EA-CSP | BNCI2014-002 | mean log w(x_test) [csp_ea] | 14 | 3/14 | 0.485 [0, 1.00] |
| EA-CSP | BNCI2014-002 | Riemannian distance to source mean | 14 | 3/14 | 0.273 [0, 0.625] |
| EA-CSP | BNCI2014-001 | ESS/n_src [csp_ea] | 9 | 2/9 | 0 [0, 0] |
| EA-CSP | BNCI2014-001 | domain AUC [csp_ea] | 9 | 2/9 | 0.214 [0, 0.571] |
| EA-CSP | BNCI2014-001 | mean log w(x_test) [csp_ea] | 9 | 2/9 | 0 [0, 0] |
| EA-CSP | BNCI2014-001 | Riemannian distance to source mean | 9 | 2/9 | 0.286 [0, 0.667] |
| EA-CSP | Cho2017 | ESS/n_src [csp_ea] | 49 | 10/49 | 0.269 [0.0308, 0.516] |
| EA-CSP | Cho2017 | domain AUC [csp_ea] | 49 | 10/49 | 0.164 [0.0457, 0.31] |
| EA-CSP | Cho2017 | mean log w(x_test) [csp_ea] | 49 | 10/49 | 0.156 [0, 0.377] |
| EA-CSP | Cho2017 | Riemannian distance to source mean | 49 | 10/49 | 0.59 [0.406, 0.768] |
| EA-CSP | ALL (pooled) | ESS/n_src [csp_ea] | 72 | 15/72 | 0.439 [0.269, 0.605] |
| EA-CSP | ALL (pooled) | domain AUC [csp_ea] | 72 | 15/72 | 0.490 [0.325, 0.651] |
| EA-CSP | ALL (pooled) | mean log w(x_test) [csp_ea] | 72 | 15/72 | 0.519 [0.336, 0.693] |
| EA-CSP | ALL (pooled) | Riemannian distance to source mean | 72 | 15/72 | 0.325 [0.192, 0.468] |
| TS | BNCI2014-002 | ESS/n_src [ts_raw] | 14 | 2/14 | 0.0833 [0, 0.273] |
| TS | BNCI2014-002 | domain AUC [ts_raw] | 14 | 2/14 | 0.75 [0.50, 1.00] |
| TS | BNCI2014-002 | mean log w(x_test) [ts_raw] | 14 | 2/14 | 0 [0, 0] |
| TS | BNCI2014-002 | Riemannian distance to source mean | 14 | 2/14 | 0 [0, 0] |
| TS | BNCI2014-001 | ESS/n_src [ts_raw] | 9 | 1/9 | NA (events or non-events < 2) |
| TS | BNCI2014-001 | domain AUC [ts_raw] | 9 | 1/9 | NA (events or non-events < 2) |
| TS | BNCI2014-001 | mean log w(x_test) [ts_raw] | 9 | 1/9 | NA (events or non-events < 2) |
| TS | BNCI2014-001 | Riemannian distance to source mean | 9 | 1/9 | NA (events or non-events < 2) |
| TS | Cho2017 | ESS/n_src [ts_raw] | 49 | 7/49 | 0 [0, 0] |
| TS | Cho2017 | domain AUC [ts_raw] | 49 | 7/49 | 0.269 [0.127, 0.427] |
| TS | Cho2017 | mean log w(x_test) [ts_raw] | 49 | 7/49 | 0.340 [0.167, 0.527] |
| TS | Cho2017 | Riemannian distance to source mean | 49 | 7/49 | 0.248 [0.0577, 0.461] |
| TS | ALL (pooled) | ESS/n_src [ts_raw] | 72 | 10/72 | 0.542 [0.365, 0.711] |
| TS | ALL (pooled) | domain AUC [ts_raw] | 72 | 10/72 | 0.382 [0.236, 0.525] |
| TS | ALL (pooled) | mean log w(x_test) [ts_raw] | 72 | 10/72 | 0 [0, 0] |
| TS | ALL (pooled) | Riemannian distance to source mean | 72 | 10/72 | 0.445 [0.251, 0.636] |


### T4.6 — Per-subject appendix (CSP pipeline, raw CSP feature space)

| dataset | subject (index) | \|Cov−0.90\| Standard CSP (pp) | under-cov (<85%) | ESS/n_src [csp_raw] | AUC [csp_raw] | mean log w [csp_raw] | Riemannian dist |
|---|---|---|---|---|---|---|---|
| BNCI2014-002 | 0 | 10.0 | 0 | 0.0574 | 0.999 | 0.739 | 3.12 |
| BNCI2014-002 | 1 | 4.4 | 0 | 0.0778 | 0.826 | 1.29 | 2.24 |
| BNCI2014-002 | 2 | 6.9 | 0 | 0.0327 | 0.980 | 3.51 | 2.89 |
| BNCI2014-002 | 3 | 9.4 | 0 | 0.0885 | 0.861 | 1.84 | 4.10 |
| BNCI2014-002 | 4 | 16.9 | 1 | 0.0655 | 0.969 | 2.39 | 3.90 |
| BNCI2014-002 | 5 | 9.4 | 0 | 0.0391 | 0.976 | 2.93 | 3.04 |
| BNCI2014-002 | 6 | 9.4 | 0 | 0.235 | 0.723 | 0.756 | 2.53 |
| BNCI2014-002 | 7 | 21.9 | 1 | 0.0443 | 0.954 | 4.27 | 3.84 |
| BNCI2014-002 | 8 | 7.5 | 0 | 0.0914 | 0.99 | 1.34 | 3.01 |
| BNCI2014-002 | 9 | 5.6 | 0 | 0.143 | 0.912 | 1.62 | 2.83 |
| BNCI2014-002 | 10 | 20.6 | 1 | 0.0437 | 0.931 | 3.96 | 3.46 |
| BNCI2014-002 | 11 | 8.8 | 0 | 0.0176 | 0.970 | 4.91 | 4.69 |
| BNCI2014-002 | 12 | 16.2 | 1 | 0.0574 | 0.963 | 2.58 | 3.43 |
| BNCI2014-002 | 13 | 7.5 | 0 | 0.114 | 0.827 | 0.975 | 4.19 |
| BNCI2014-001 | 0 | 1.0 | 0 | 0.0230 | 0.915 | 3.13 | 2.03 |
| BNCI2014-001 | 1 | 2.5 | 0 | 0.147 | 0.904 | 1.56 | 2.85 |
| BNCI2014-001 | 2 | 6.9 | 0 | 0.0425 | 0.964 | 3.30 | 2.23 |
| BNCI2014-001 | 3 | 4.1 | 0 | 0.103 | 0.803 | 1.50 | 2.02 |
| BNCI2014-001 | 4 | 6.7 | 1 | 0.165 | 0.754 | 0.976 | 3.05 |
| BNCI2014-001 | 5 | 14.0 | 1 | 0.0678 | 0.914 | 2.62 | 3.28 |
| BNCI2014-001 | 6 | 6.5 | 0 | 0.0918 | 0.859 | 1.74 | 2.31 |
| BNCI2014-001 | 7 | 6.5 | 0 | 0.0275 | 0.941 | 4.32 | 2.91 |
| BNCI2014-001 | 8 | 0.8 | 0 | 0.0609 | 0.911 | 3.41 | 3.16 |
| Cho2017 | 0 | 8.0 | 0 | 0.041 | 0.969 | 2.55 | 9.83 |
| Cho2017 | 1 | 8.5 | 1 | 0.131 | 0.865 | 1.17 | 8.02 |
| Cho2017 | 2 | 0.5 | 0 | 0.162 | 0.842 | 0.922 | 7.97 |
| Cho2017 | 3 | 6.5 | 0 | 0.0396 | 0.974 | 2.78 | 8.27 |
| Cho2017 | 4 | 2.0 | 0 | 0.145 | 0.911 | 1.43 | 8.99 |
| Cho2017 | 5 | 8.0 | 0 | 0.0833 | 0.922 | 1.75 | 8.15 |
| Cho2017 | 6 | 3.3 | 0 | 0.27 | 0.764 | 0.481 | 4.90 |
| Cho2017 | 7 | 9.0 | 0 | 0.107 | 0.916 | 1.65 | 6.01 |
| Cho2017 | 8 | 5.8 | 0 | 0.260 | 0.862 | 0.975 | 7.85 |
| Cho2017 | 9 | 10.0 | 0 | 0.184 | 0.901 | 1.34 | 7.82 |
| Cho2017 | 10 | 10.0 | 0 | 0.0985 | 0.957 | 1.94 | 8.27 |
| Cho2017 | 11 | 8.0 | 1 | 0.0265 | 0.981 | 3.19 | 10.1 |
| Cho2017 | 12 | 8.5 | 0 | 0.0728 | 0.964 | 2.18 | 11.5 |
| Cho2017 | 13 | 10.0 | 0 | 0.0523 | 0.966 | 2.38 | 10.4 |
| Cho2017 | 14 | 4.0 | 0 | 0.0182 | 0.979 | 3.82 | 9.99 |
| Cho2017 | 15 | 9.0 | 0 | 0.109 | 0.952 | 1.82 | 9.83 |
| Cho2017 | 16 | 24.5 | 1 | 0.0649 | 0.968 | 2.42 | 8.90 |
| Cho2017 | 17 | 8.5 | 1 | 0.240 | 0.858 | 0.986 | 6.15 |
| Cho2017 | 18 | 24.5 | 1 | 0.0226 | 0.995 | 2.76 | 9.64 |
| Cho2017 | 19 | 7.0 | 1 | 0.126 | 0.925 | 1.62 | 9.08 |
| Cho2017 | 20 | 7.0 | 0 | 0.0951 | 0.931 | 1.77 | 9.02 |
| Cho2017 | 21 | 8.5 | 0 | 0.107 | 0.925 | 1.72 | 7.44 |
| Cho2017 | 22 | 8.5 | 0 | 0.541 | 0.714 | 0.403 | 5.96 |
| Cho2017 | 23 | 2.0 | 0 | 0.0934 | 0.961 | 1.85 | 9.59 |
| Cho2017 | 24 | 7.5 | 0 | 0.0865 | 0.948 | 1.91 | 11.7 |
| Cho2017 | 25 | 2.5 | 0 | 0.143 | 0.877 | 1.25 | 6.96 |
| Cho2017 | 26 | 36.5 | 1 | 0.0122 | 0.995 | 5.58 | 9.68 |
| Cho2017 | 27 | 39.5 | 1 | 0.0319 | 0.99 | 2.45 | 8.51 |
| Cho2017 | 28 | 3.0 | 0 | 0.433 | 0.773 | 0.563 | 6.06 |
| Cho2017 | 29 | 2.5 | 0 | 0.118 | 0.919 | 1.64 | 8.11 |
| Cho2017 | 30 | 10.0 | 0 | 0.0229 | 1.00 | 0.04 | 13.6 |
| Cho2017 | 31 | 5.0 | 0 | 0.0221 | 0.999 | 0.429 | 11.2 |
| Cho2017 | 32 | 7.5 | 0 | 0.385 | 0.865 | 0.688 | 6.05 |
| Cho2017 | 33 | 8.5 | 1 | 0.0810 | 0.902 | 1.61 | 7.02 |
| Cho2017 | 34 | 0.5 | 0 | 0.114 | 0.905 | 1.49 | 5.94 |
| Cho2017 | 35 | 9.5 | 0 | 0.0333 | 0.996 | 1.90 | 10.2 |
| Cho2017 | 36 | 27.5 | 1 | 0.0241 | 0.994 | 2.84 | 10.6 |
| Cho2017 | 37 | 4.5 | 0 | 0.0287 | 0.999 | 0.983 | 16.2 |
| Cho2017 | 38 | 3.5 | 0 | 0.119 | 0.904 | 1.55 | 6.75 |
| Cho2017 | 39 | 10.0 | 0 | 0.199 | 0.866 | 1.06 | 7.21 |
| Cho2017 | 40 | 9.5 | 0 | 0.172 | 0.899 | 1.32 | 5.92 |
| Cho2017 | 41 | 10.0 | 0 | 0.239 | 0.771 | 0.632 | 7.61 |
| Cho2017 | 42 | 1.0 | 0 | 0.197 | 0.842 | 0.910 | 8.32 |
| Cho2017 | 43 | 1.5 | 0 | 0.0357 | 0.984 | 2.86 | 7.85 |
| Cho2017 | 44 | 2.0 | 0 | 0.0355 | 0.975 | 2.76 | 12.4 |
| Cho2017 | 45 | 5.5 | 0 | 0.0360 | 0.955 | 3.17 | 13.2 |
| Cho2017 | 46 | 8.0 | 0 | 0.242 | 0.866 | 0.992 | 8.06 |
| Cho2017 | 47 | 1.5 | 0 | 0.0630 | 0.892 | 1.50 | 7.89 |
| Cho2017 | 48 | 6.0 | 0 | 0.0464 | 0.981 | 2.67 | 8.55 |


## ۵. EEGNet / EA-EEGNet و Temperature Scaling (Section 5)

_Section 5 data not found in cache (run --section 5 on a GPU)._


## ۶. فهرست فایل‌های خروجی

Figures (PNG + vector PDF): figures/fig_s1_coverage_distribution.pdf, figures/fig_s1_coverage_distribution.png, figures/fig_s2_beta_theory_vs_empirical.pdf, figures/fig_s2_beta_theory_vs_empirical.png, figures/fig_s3_risk_coverage.pdf, figures/fig_s3_risk_coverage.png, figures/fig_s4_ess_auc_vs_deviation.pdf, figures/fig_s4_ess_auc_vs_deviation.png

Cache (resume points): cache/core/: 660 files, 40.1 MB; cache/data/: 3 files, 123.1 MB; cache/s1/: 72 files, 0.0 MB; cache/s2/: 144 files, 0.5 MB; cache/s3/: 216 files, 0.4 MB; cache/s4/: 72 files, 0.1 MB; cache/s5/: 0 files, 0.0 MB

Report: extension_results_report.md


## Run diagnostics (this invocation)

Stages: 

Warnings:
```
SECTION 5 SKIPPED: no GPU detected (CPU would take tens of hours). Colab: Runtime > Change runtime type > GPU, then re-run with --section 5 (finished work is cached). Use --allow-cpu to override.
```
