# Clean numbers for the journal paper (auto-generated from the saved results)

Generated 2026-11-20T11:24.  Nominal level 1-α = 0.90; under-coverage = subject coverage < 0.85.  Values are subject-level means (± SD).  p-values: two-sided paired Wilcoxon across subjects; `p_holm` comes from `stats_all_tests.csv` (Holm within the family named in that file).  n = 5 is excluded everywhere in this file (degenerate at α = 0.10).  **Per-run under-coverage** = share of single runs (subject × seed; one run per subject for chronological protocols) with coverage < 0.85, which is the like-for-like comparison across protocols; 'subject-level (seed-mean)' averages coverage over the 30 seeds first and is therefore optimistic for multi-seed protocols.

## 0. Subjects analysed

| Dataset | N subjects | trials/subject (median) |
|---|---|---|
| BNCI2014-002 | 14 | 160 |
| BNCI2014-001 | 9 | 288 |
| Cho2017 | 49 | 200 |

## BNCI2014-002

### A. Within-subject vs LOSO (Table 1 / Fig. 1)
- Accuracy: WS 77.7 ± 12.9 %, LOSO-matched 64.0 ± 14.0 %, LOSO-full 64.0 ± 14.0 %  (WS vs LOSO-full: p_raw=<0.001, p_holm=0.003).
- ECE (raw): WS 0.067 ± 0.036, LOSO-matched 0.152 ± 0.076, LOSO-full 0.152 ± 0.076  (WS vs LOSO-full: p_raw=0.013, p_holm=0.027).
- Coverage: WS 90.9 ± 1.2 %, LOSO-matched 91.1 ± 11.1 %, LOSO-full 90.2 ± 12.7 %.  SD across subjects: 1.2 → 11.1 pp (WS → matched).
- Coverage difference WS vs matched: p_raw=0.903, p_holm=0.903;  |Cov−0.90|: p_raw=<0.001, p_holm=<0.001.
- Under-coverage rate (<85 %): WS 0 % (0/14), matched 29 % (4/14), full 29 % (4/14).
- Set size: WS 1.34 ± 0.25, matched 1.67 ± 0.25, full 1.63 ± 0.29.

### B. Probability calibration, LOSO-full (Table 3)
- Raw: ECE 0.152 ± 0.076, Brier 0.227 ± 0.058, LogLoss 0.654 ± 0.143
- Platt: ECE 0.151 ± 0.071, Brier 0.230 ± 0.049, LogLoss 0.663 ± 0.128
- Isotonic: ECE 0.148 ± 0.065, Brier 0.227 ± 0.054, LogLoss 0.649 ± 0.127
- Platt vs raw (ECE): p_raw=1.000, p_holm=1.000
- Isotonic vs raw (ECE): p_raw=0.808, p_holm=1.000
- Isotonic vs Platt (ECE): p_raw=0.903, p_holm=1.000

### C. Zero-shot CP variants, LOSO-full (Table 2 / Fig. 2)
- Standard: coverage 90.2 ± 12.7 %, |Cov−0.90| 11.0 ± 5.6 pp, class gap 20.6 ± 18.0 %, set size 1.63 ± 0.29, under-coverage 29 %
- Cov-weighted: coverage 89.9 ± 13.2 %, |Cov−0.90| 11.3 ± 6.0 pp, class gap 21.2 ± 19.1 %, set size 1.62 ± 0.31, under-coverage 29 %  [vs Standard on |Cov−0.90|: p_raw=0.610, p_holm=1.000]
- Mondrian: coverage 89.5 ± 14.4 %, |Cov−0.90| 12.2 ± 6.9 pp, class gap 22.4 ± 21.1 %, set size 1.62 ± 0.32, under-coverage 29 %  [vs Standard on |Cov−0.90|: p_raw=0.173, p_holm=0.693]
- EA + Standard: coverage 89.2 ± 17.0 %, |Cov−0.90| 11.8 ± 11.8 pp, class gap 20.3 ± 27.9 %, set size 1.54 ± 0.36, under-coverage 21 %  [vs Standard on |Cov−0.90|: p_raw=0.675, p_holm=1.000]
- TS + Standard: coverage 90.3 ± 17.3 %, |Cov−0.90| 11.7 ± 12.3 pp, class gap 21.2 ± 29.1 %, set size 1.67 ± 0.33, under-coverage 14 %  [vs Standard on |Cov−0.90|: p_raw=0.362, p_holm=1.000]

### D. Few-shot recovery, CSP, n ∈ {10, 20, 40, 80} (Table 4 / Fig. 3)
- random: n=10: 90.8 % [90.0, 91.6], per-run under-cov 21.0 % [16.7, 25.7], subject-level (seed-mean) under-cov 0 %, size 1.59; n=20: 90.2 % [89.6, 90.7], per-run under-cov 16.4 % [13.8, 19.3], subject-level (seed-mean) under-cov 0 %, size 1.55; n=40: 90.8 % [90.4, 91.1], per-run under-cov 11.9 % [9.3, 14.5], subject-level (seed-mean) under-cov 0 %, size 1.55; n=80: 90.2 % [89.8, 90.6], per-run under-cov 9.5 % [6.9, 12.6], subject-level (seed-mean) under-cov 0 %, size 1.53
- chronological: n=10: 91.4 % [87.3, 94.8], per-run under-cov 14.3 % [0.0, 35.7], subject-level (seed-mean) under-cov 14 %, size 1.58; n=20: 92.2 % [88.2, 95.1], per-run under-cov 7.1 % [0.0, 21.4], subject-level (seed-mean) under-cov 7 %, size 1.59; n=40: 90.0 % [84.5, 94.3], per-run under-cov 21.4 % [0.0, 42.9], subject-level (seed-mean) under-cov 21 %, size 1.54; n=80: 87.4 % [81.3, 92.5], per-run under-cov 28.6 % [7.1, 50.0], subject-level (seed-mean) under-cov 29 %, size 1.47
- source control (random test): n=10: 90.3 % [84.6, 95.2], per-run under-cov 24.5 % [10.1, 40.8], subject-level (seed-mean) under-cov 21 %, size 1.68; n=20: 90.5 % [84.7, 95.7], per-run under-cov 25.2 % [8.0, 43.3], subject-level (seed-mean) under-cov 29 %, size 1.65; n=40: 90.8 % [84.7, 96.2], per-run under-cov 25.2 % [6.7, 44.8], subject-level (seed-mean) under-cov 29 %, size 1.65; n=80: 90.5 % [84.1, 96.1], per-run under-cov 25.5 % [5.7, 46.7], subject-level (seed-mean) under-cov 29 %, size 1.64
- source control (chrono test): n=10: 90.2 % [84.5, 95.2], per-run under-cov 24.5 % [10.1, 40.8], subject-level (seed-mean) under-cov 21 %, size 1.68; n=20: 90.6 % [84.7, 95.8], per-run under-cov 25.7 % [8.2, 44.2], subject-level (seed-mean) under-cov 29 %, size 1.65; n=40: 90.9 % [84.7, 96.2], per-run under-cov 25.0 % [6.4, 44.6], subject-level (seed-mean) under-cov 29 %, size 1.65; n=80: 90.8 % [83.8, 96.4], per-run under-cov 19.8 % [2.4, 38.9], subject-level (seed-mean) under-cov 21 %, size 1.63

**Per-run under-coverage** (fair across protocols): % of single runs (subject × seed; one run per subject for chronological protocols) with coverage < 85 %, [95 % cluster-bootstrap CI over subjects]

| n | random | source ctrl (random test) | chrono | source ctrl (chrono test) |
|---|---|---|---|---|
| 10 | 21.0 % [16.7, 25.7] (runs=420) | 24.5 % [10.1, 40.8] (runs=420) | 14.3 % [0.0, 35.7] (runs=14) | 24.5 % [10.1, 40.8] (runs=420) |
| 20 | 16.4 % [13.8, 19.3] (runs=420) | 25.2 % [8.0, 43.3] (runs=420) | 7.1 % [0.0, 21.4] (runs=14) | 25.7 % [8.2, 44.2] (runs=420) |
| 40 | 11.9 % [9.3, 14.5] (runs=420) | 25.2 % [6.7, 44.8] (runs=420) | 21.4 % [0.0, 42.9] (runs=14) | 25.0 % [6.4, 44.6] (runs=420) |
| 80 | 9.5 % [6.9, 12.6] (runs=420) | 25.5 % [5.7, 46.7] (runs=420) | 28.6 % [7.1, 50.0] (runs=14) | 19.8 % [2.4, 38.9] (runs=420) |

| n | contrast | metric | mean diff (A−B) | 95 % CI | p_raw | p_holm |
|---|---|---|---|---|---|---|
| 10 | chrono vs random | coverage | +0.60 pp | [-3.58, +3.84] | 0.326 | 0.977 |
| 10 | chrono vs random | abs. coverage deviation | -0.71 pp | [-2.98, +2.23] | 0.268 | 0.535 |
| 10 | random vs source-control | coverage | +0.56 pp | [-4.34, +6.38] | 0.583 | 1.000 |
| 10 | random vs source-control | abs. coverage deviation | -5.33 pp | [-8.32, -2.77] | <0.001 | <0.001 |
| 10 | chrono vs source-control | coverage | +1.19 pp | [-3.88, +7.03] | 0.903 | 1.000 |
| 10 | chrono vs source-control | abs. coverage deviation | -6.06 pp | [-9.25, -3.23] | <0.001 | <0.001 |
| 20 | chrono vs random | coverage | +2.05 pp | [-2.03, +4.99] | 0.028 | 0.111 |
| 20 | chrono vs random | abs. coverage deviation | -0.10 pp | [-2.67, +2.91] | 0.391 | 0.535 |
| 20 | random vs source-control | coverage | -0.35 pp | [-5.50, +5.53] | 0.855 | 1.000 |
| 20 | random vs source-control | abs. coverage deviation | -5.71 pp | [-8.56, -3.18] | <0.001 | <0.001 |
| 20 | chrono vs source-control | coverage | +1.60 pp | [-2.83, +6.78] | 0.952 | 1.000 |
| 20 | chrono vs source-control | abs. coverage deviation | -5.88 pp | [-8.72, -3.34] | 0.001 | 0.004 |
| 40 | chrono vs random | coverage | -0.78 pp | [-6.61, +3.91] | 0.583 | 1.000 |
| 40 | chrono vs random | abs. coverage deviation | +3.01 pp | [+0.09, +7.12] | 0.119 | 0.362 |
| 40 | random vs source-control | coverage | -0.00 pp | [-5.32, +6.25] | 0.903 | 1.000 |
| 40 | random vs source-control | abs. coverage deviation | -6.59 pp | [-9.30, -4.24] | <0.001 | <0.001 |
| 40 | chrono vs source-control | coverage | -0.85 pp | [-6.39, +5.28] | 0.391 | 1.000 |
| 40 | chrono vs source-control | abs. coverage deviation | -3.55 pp | [-6.36, -0.87] | 0.025 | 0.049 |
| 80 | chrono vs random | coverage | -2.84 pp | [-8.73, +2.59] | 0.855 | 1.000 |
| 80 | chrono vs random | abs. coverage deviation | +4.75 pp | [+1.10, +9.18] | 0.091 | 0.362 |
| 80 | random vs source-control | coverage | -0.27 pp | [-6.03, +6.15] | 0.903 | 1.000 |
| 80 | random vs source-control | abs. coverage deviation | -7.12 pp | [-9.96, -4.75] | <0.001 | <0.001 |
| 80 | chrono vs source-control | coverage | -3.37 pp | [-9.95, +3.24] | 0.463 | 1.000 |
| 80 | chrono vs source-control | abs. coverage deviation | -1.87 pp | [-6.00, +2.49] | 0.296 | 0.296 |
- minimum n [random]: mean coverage ≥ 0.90 at n = 10; ≤10 % under-covered subjects at n = 10
- minimum n [chrono]: mean coverage ≥ 0.90 at n = 10; ≤10 % under-covered subjects at n = 20

### E. Within-session drift of zero-shot coverage (Fig. 4)
- accuracy by block: 62.1, 65.0, 63.8, 65.6, 63.6 %;  last − first = +1.6 pp (Wilcoxon p=0.449)
- coverage by block: 88.8, 90.0, 89.1, 91.1, 92.2 %;  last − first = +3.3 pp (Wilcoxon p=0.395)

### F. Selective classification, LOSO-full (Table 5 / Fig. 5)
- Error without abstention 36.0 % → selective risk 23.3 % (relative change -35 %) at decisive rate 37.2 %;  test vs error: p_raw=0.004, p_holm=0.008.
- Confidence threshold (max p ≥ 0.90): decisive 2.8 %, selective risk 23.8 %.  CP vs threshold: decisive p_raw=<0.001, p_holm=<0.001; risk p_raw=0.312, p_holm=0.312.
- AURC 27.5 ± 16.1 % (oracle 8.9 ± 5.7 %).

## BNCI2014-001

### A. Within-subject vs LOSO (Table 1 / Fig. 1)
- Accuracy: WS 77.7 ± 15.5 %, LOSO-matched 69.5 ± 13.4 %, LOSO-full 69.5 ± 13.4 %  (WS vs LOSO-full: p_raw=0.008, p_holm=0.039).
- ECE (raw): WS 0.063 ± 0.046, LOSO-matched 0.089 ± 0.036, LOSO-full 0.089 ± 0.036  (WS vs LOSO-full: p_raw=0.250, p_holm=0.500).
- Coverage: WS 91.3 ± 1.3 %, LOSO-matched 91.9 ± 6.2 %, LOSO-full 90.1 ± 7.0 %.  SD across subjects: 1.3 → 6.2 pp (WS → matched).
- Coverage difference WS vs matched: p_raw=0.570, p_holm=0.570;  |Cov−0.90|: p_raw=0.020, p_holm=0.078.
- Under-coverage rate (<85 %): WS 0 % (0/9), matched 11 % (1/9), full 22 % (2/9).
- Set size: WS 1.34 ± 0.32, matched 1.55 ± 0.22, full 1.49 ± 0.21.

### B. Probability calibration, LOSO-full (Table 3)
- Raw: ECE 0.089 ± 0.036, Brier 0.195 ± 0.067, LogLoss 0.571 ± 0.162
- Platt: ECE 0.092 ± 0.033, Brier 0.195 ± 0.067, LogLoss 0.572 ± 0.161
- Isotonic: ECE 0.108 ± 0.040, Brier 0.201 ± 0.065, LogLoss 0.595 ± 0.165
- Platt vs raw (ECE): p_raw=0.652, p_holm=1.000
- Isotonic vs raw (ECE): p_raw=0.074, p_holm=0.223
- Isotonic vs Platt (ECE): p_raw=0.039, p_holm=0.082

### C. Zero-shot CP variants, LOSO-full (Table 2 / Fig. 2)
- Standard: coverage 90.1 ± 7.0 %, |Cov−0.90| 5.4 ± 4.0 pp, class gap 12.7 ± 9.8 %, set size 1.49 ± 0.21, under-coverage 22 %
- Cov-weighted: coverage 89.7 ± 7.1 %, |Cov−0.90| 5.6 ± 4.0 pp, class gap 13.0 ± 10.1 %, set size 1.48 ± 0.22, under-coverage 22 %  [vs Standard on |Cov−0.90|: p_raw=0.688, p_holm=1.000]
- Mondrian: coverage 90.0 ± 7.4 %, |Cov−0.90| 6.0 ± 3.7 pp, class gap 13.1 ± 8.9 %, set size 1.49 ± 0.22, under-coverage 22 %  [vs Standard on |Cov−0.90|: p_raw=0.312, p_holm=1.000]
- EA + Standard: coverage 90.8 ± 6.7 %, |Cov−0.90| 6.0 ± 2.2 pp, class gap 8.1 ± 1.3 %, set size 1.44 ± 0.15, under-coverage 22 %  [vs Standard on |Cov−0.90|: p_raw=0.359, p_holm=1.000]
- TS + Standard: coverage 90.6 ± 11.5 %, |Cov−0.90| 7.4 ± 8.4 pp, class gap 15.0 ± 19.5 %, set size 1.56 ± 0.22, under-coverage 11 %  [vs Standard on |Cov−0.90|: p_raw=0.570, p_holm=1.000]

### D. Few-shot recovery, CSP, n ∈ {10, 20, 40, 80} (Table 4 / Fig. 3)
- random: n=10: 92.2 % [91.0, 93.2], per-run under-cov 15.6 % [10.0, 21.1], subject-level (seed-mean) under-cov 0 %, size 1.55; n=20: 90.3 % [89.8, 90.9], per-run under-cov 19.3 % [14.1, 25.2], subject-level (seed-mean) under-cov 0 %, size 1.49; n=40: 90.3 % [89.6, 91.0], per-run under-cov 14.1 % [8.1, 21.1], subject-level (seed-mean) under-cov 0 %, size 1.48; n=80: 90.1 % [89.6, 90.5], per-run under-cov 11.9 % [9.3, 14.6], subject-level (seed-mean) under-cov 0 %, size 1.47
- chronological: n=10: 84.3 % [77.2, 90.8], per-run under-cov 66.7 % [33.3, 100.0], subject-level (seed-mean) under-cov 67 %, size 1.38; n=20: 88.0 % [83.5, 92.3], per-run under-cov 33.3 % [11.1, 66.7], subject-level (seed-mean) under-cov 33 %, size 1.44; n=40: 90.0 % [85.8, 93.7], per-run under-cov 22.2 % [0.0, 44.4], subject-level (seed-mean) under-cov 22 %, size 1.49; n=80: 89.7 % [86.3, 92.6], per-run under-cov 22.2 % [0.0, 55.6], subject-level (seed-mean) under-cov 22 %, size 1.48
- source control (random test): n=10: 91.6 % [88.0, 94.7], per-run under-cov 20.4 % [8.5, 34.3], subject-level (seed-mean) under-cov 11 %, size 1.57; n=20: 89.8 % [85.7, 93.4], per-run under-cov 28.1 % [14.8, 44.4], subject-level (seed-mean) under-cov 22 %, size 1.51; n=40: 90.4 % [86.5, 93.8], per-run under-cov 24.8 % [8.1, 45.4], subject-level (seed-mean) under-cov 22 %, size 1.50; n=80: 90.3 % [85.8, 94.2], per-run under-cov 24.4 % [4.4, 50.4], subject-level (seed-mean) under-cov 22 %, size 1.50
- source control (chrono test): n=10: 91.5 % [87.8, 94.6], per-run under-cov 20.0 % [8.5, 34.1], subject-level (seed-mean) under-cov 11 %, size 1.57; n=20: 89.7 % [85.6, 93.3], per-run under-cov 28.1 % [14.4, 45.2], subject-level (seed-mean) under-cov 22 %, size 1.51; n=40: 90.4 % [86.6, 93.6], per-run under-cov 22.6 % [7.0, 42.2], subject-level (seed-mean) under-cov 22 %, size 1.51; n=80: 90.3 % [85.9, 94.1], per-run under-cov 23.7 % [5.9, 47.8], subject-level (seed-mean) under-cov 22 %, size 1.51

**Per-run under-coverage** (fair across protocols): % of single runs (subject × seed; one run per subject for chronological protocols) with coverage < 85 %, [95 % cluster-bootstrap CI over subjects]

| n | random | source ctrl (random test) | chrono | source ctrl (chrono test) |
|---|---|---|---|---|
| 10 | 15.6 % [10.0, 21.1] (runs=270) | 20.4 % [8.5, 34.3] (runs=270) | 66.7 % [33.3, 100.0] (runs=9) | 20.0 % [8.5, 34.1] (runs=270) |
| 20 | 19.3 % [14.1, 25.2] (runs=270) | 28.1 % [14.8, 44.4] (runs=270) | 33.3 % [11.1, 66.7] (runs=9) | 28.1 % [14.4, 45.2] (runs=270) |
| 40 | 14.1 % [8.1, 21.1] (runs=270) | 24.8 % [8.1, 45.4] (runs=270) | 22.2 % [0.0, 44.4] (runs=9) | 22.6 % [7.0, 42.2] (runs=270) |
| 80 | 11.9 % [9.3, 14.6] (runs=270) | 24.4 % [4.4, 50.4] (runs=270) | 22.2 % [0.0, 55.6] (runs=9) | 23.7 % [5.9, 47.8] (runs=270) |

| n | contrast | metric | mean diff (A−B) | 95 % CI | p_raw | p_holm |
|---|---|---|---|---|---|---|
| 10 | chrono vs random | coverage | -7.92 pp | [-14.70, -1.67] | 0.055 | 0.219 |
| 10 | chrono vs random | abs. coverage deviation | +4.12 pp | [+0.67, +8.76] | 0.039 | 0.156 |
| 10 | random vs source-control | coverage | +0.60 pp | [-3.00, +4.47] | 0.910 | 1.000 |
| 10 | random vs source-control | abs. coverage deviation | -2.09 pp | [-3.06, -1.35] | 0.004 | 0.016 |
| 10 | chrono vs source-control | coverage | -7.21 pp | [-15.81, +0.07] | 0.102 | 0.406 |
| 10 | chrono vs source-control | abs. coverage deviation | +1.95 pp | [-1.85, +7.18] | 0.820 | 1.000 |
| 20 | chrono vs random | coverage | -2.31 pp | [-6.95, +2.35] | 0.426 | 1.000 |
| 20 | chrono vs random | abs. coverage deviation | +0.93 pp | [-1.38, +3.48] | 0.652 | 1.000 |
| 20 | random vs source-control | coverage | +0.44 pp | [-3.14, +4.54] | 0.910 | 1.000 |
| 20 | random vs source-control | abs. coverage deviation | -2.72 pp | [-4.59, -1.05] | 0.020 | 0.023 |
| 20 | chrono vs source-control | coverage | -1.74 pp | [-9.12, +5.51] | 0.652 | 1.000 |
| 20 | chrono vs source-control | abs. coverage deviation | -1.80 pp | [-4.89, +1.23] | 0.203 | 0.812 |
| 40 | chrono vs random | coverage | -0.35 pp | [-4.40, +3.24] | 1.000 | 1.000 |
| 40 | chrono vs random | abs. coverage deviation | +1.45 pp | [-0.40, +3.42] | 0.359 | 1.000 |
| 40 | random vs source-control | coverage | -0.08 pp | [-3.65, +3.91] | 0.820 | 1.000 |
| 40 | random vs source-control | abs. coverage deviation | -2.45 pp | [-3.85, -1.20] | 0.008 | 0.023 |
| 40 | chrono vs source-control | coverage | -0.44 pp | [-7.03, +5.71] | 1.000 | 1.000 |
| 40 | chrono vs source-control | abs. coverage deviation | -0.90 pp | [-3.73, +1.66] | 1.000 | 1.000 |
| 80 | chrono vs random | coverage | -0.32 pp | [-4.05, +2.69] | 0.652 | 1.000 |
| 80 | chrono vs random | abs. coverage deviation | +0.50 pp | [-1.30, +2.60] | 1.000 | 1.000 |
| 80 | random vs source-control | coverage | -0.25 pp | [-4.18, +4.03] | 0.820 | 1.000 |
| 80 | random vs source-control | abs. coverage deviation | -3.00 pp | [-4.88, -1.42] | 0.012 | 0.023 |
| 80 | chrono vs source-control | coverage | -0.54 pp | [-5.87, +4.99] | 0.637 | 1.000 |
| 80 | chrono vs source-control | abs. coverage deviation | -2.24 pp | [-5.25, +0.70] | 0.426 | 1.000 |
- minimum n [random]: mean coverage ≥ 0.90 at n = 10; ≤10 % under-covered subjects at n = 10
- minimum n [chrono]: mean coverage ≥ 0.90 at n = not reached within tested budgets; ≤10 % under-covered subjects at n = not reached within tested budgets

### E. Within-session drift of zero-shot coverage (Fig. 4)
- accuracy by block: 69.9, 69.5, 70.1, 69.4, 68.6 %;  last − first = -1.3 pp (Wilcoxon p=0.734)
- coverage by block: 90.2, 90.0, 91.6, 88.3, 90.4 %;  last − first = +0.2 pp (Wilcoxon p=0.820)

### F. Selective classification, LOSO-full (Table 5 / Fig. 5)
- Error without abstention 30.5 % → selective risk 23.5 % (relative change -23 %) at decisive rate 50.7 %;  test vs error: p_raw=0.039, p_holm=0.078.
- Confidence threshold (max p ≥ 0.90): decisive 7.3 %, selective risk 14.3 %.  CP vs threshold: decisive p_raw=0.004, p_holm=0.012; risk p_raw=0.297, p_holm=0.297.
- AURC 22.4 ± 17.5 % (oracle 6.4 ± 4.7 %).

## Cho2017

### A. Within-subject vs LOSO (Table 1 / Fig. 1)
- Accuracy: WS 63.5 ± 11.6 %, LOSO-matched 60.5 ± 10.7 %, LOSO-full 60.5 ± 10.7 %  (WS vs LOSO-full: p_raw=0.110, p_holm=0.221).
- ECE (raw): WS 0.155 ± 0.066, LOSO-matched 0.109 ± 0.078, LOSO-full 0.109 ± 0.078  (WS vs LOSO-full: p_raw=0.001, p_holm=0.006).
- Coverage: WS 90.3 ± 1.3 %, LOSO-matched 90.2 ± 11.0 %, LOSO-full 90.0 ± 12.0 %.  SD across subjects: 1.3 → 11.0 pp (WS → matched).
- Coverage difference WS vs matched: p_raw=0.174, p_holm=0.219;  |Cov−0.90|: p_raw=<0.001, p_holm=<0.001.
- Under-coverage rate (<85 %): WS 0 % (0/49), matched 20 % (10/49), full 20 % (10/49).
- Set size: WS 1.61 ± 0.22, matched 1.70 ± 0.22, full 1.69 ± 0.24.

### B. Probability calibration, LOSO-full (Table 3)
- Raw: ECE 0.109 ± 0.078, Brier 0.237 ± 0.034, LogLoss 0.670 ± 0.075
- Platt: ECE 0.107 ± 0.076, Brier 0.238 ± 0.025, LogLoss 0.669 ± 0.054
- Isotonic: ECE 0.100 ± 0.074, Brier 0.238 ± 0.030, LogLoss 0.671 ± 0.064
- Platt vs raw (ECE): p_raw=0.760, p_holm=1.000
- Isotonic vs raw (ECE): p_raw=0.117, p_holm=0.350
- Isotonic vs Platt (ECE): p_raw=0.114, p_holm=0.343

### C. Zero-shot CP variants, LOSO-full (Table 2 / Fig. 2)
- Standard: coverage 90.0 ± 12.0 %, |Cov−0.90| 8.7 ± 8.3 pp, class gap 17.9 ± 19.2 %, set size 1.69 ± 0.24, under-coverage 20 %
- Cov-weighted: coverage 89.7 ± 12.1 %, |Cov−0.90| 8.7 ± 8.3 pp, class gap 18.2 ± 19.3 %, set size 1.68 ± 0.25, under-coverage 22 %  [vs Standard on |Cov−0.90|: p_raw=0.771, p_holm=0.771]
- Mondrian: coverage 89.7 ± 12.3 %, |Cov−0.90| 8.5 ± 8.7 pp, class gap 17.9 ± 20.1 %, set size 1.68 ± 0.25, under-coverage 22 %  [vs Standard on |Cov−0.90|: p_raw=0.086, p_holm=0.173]
- EA + Standard: coverage 90.1 ± 6.8 %, |Cov−0.90| 5.2 ± 4.3 pp, class gap 7.4 ± 5.1 %, set size 1.59 ± 0.15, under-coverage 20 %  [vs Standard on |Cov−0.90|: p_raw=0.004, p_holm=0.012]
- TS + Standard: coverage 89.8 ± 6.9 %, |Cov−0.90| 5.1 ± 4.7 pp, class gap 13.7 ± 10.9 %, set size 1.65 ± 0.14, under-coverage 14 %  [vs Standard on |Cov−0.90|: p_raw=0.001, p_holm=0.005]

### D. Few-shot recovery, CSP, n ∈ {10, 20, 40, 80} (Table 4 / Fig. 3)
> **Cho2017: chronological protocols and within-session drift are NOT reported.** Trials are stored grouped by class (the first stored trials are single-class for most subjects), so 'first-n' and 'time block' are class blocks, not time. Only random few-shot and the random source-subsample control are valid here.

- random: n=10: 91.4 % [91.0, 91.7], per-run under-cov 18.9 % [16.9, 20.9], subject-level (seed-mean) under-cov 0 %, size 1.68; n=20: 90.9 % [90.6, 91.2], per-run under-cov 15.3 % [13.7, 16.9], subject-level (seed-mean) under-cov 0 %, size 1.65; n=40: 90.4 % [90.1, 90.6], per-run under-cov 14.4 % [12.7, 16.0], subject-level (seed-mean) under-cov 0 %, size 1.64; n=80: 90.1 % [89.9, 90.3], per-run under-cov 10.7 % [9.2, 12.2], subject-level (seed-mean) under-cov 0 %, size 1.63
- source control (random test): n=10: 91.2 % [88.9, 93.3], per-run under-cov 22.2 % [15.9, 28.7], subject-level (seed-mean) under-cov 16 %, size 1.74; n=20: 90.5 % [87.7, 93.0], per-run under-cov 23.2 % [15.4, 31.1], subject-level (seed-mean) under-cov 18 %, size 1.72; n=40: 90.2 % [87.1, 93.0], per-run under-cov 22.6 % [13.8, 31.8], subject-level (seed-mean) under-cov 20 %, size 1.70; n=80: 90.1 % [86.9, 93.0], per-run under-cov 21.1 % [11.9, 30.4], subject-level (seed-mean) under-cov 20 %, size 1.70

**Per-run under-coverage** (fair across protocols): % of single runs (subject × seed; one run per subject for chronological protocols) with coverage < 85 %, [95 % cluster-bootstrap CI over subjects]

| n | random | source ctrl (random test) | chrono | source ctrl (chrono test) |
|---|---|---|---|---|
| 10 | 18.9 % [16.9, 20.9] (runs=1470) | 22.2 % [15.9, 28.7] (runs=1470) | n/a | n/a |
| 20 | 15.3 % [13.7, 16.9] (runs=1470) | 23.2 % [15.4, 31.1] (runs=1470) | n/a | n/a |
| 40 | 14.4 % [12.7, 16.0] (runs=1470) | 22.6 % [13.8, 31.8] (runs=1470) | n/a | n/a |
| 80 | 10.7 % [9.2, 12.2] (runs=1470) | 21.1 % [11.9, 30.4] (runs=1470) | n/a | n/a |

| n | contrast | metric | mean diff (A−B) | 95 % CI | p_raw | p_holm |
|---|---|---|---|---|---|---|
| 10 | random vs source-control | coverage | +0.14 pp | [-1.94, +2.57] | 0.206 | 0.418 |
| 10 | random vs source-control | abs. coverage deviation | -3.59 pp | [-5.05, -2.42] | <0.001 | <0.001 |
| 20 | random vs source-control | coverage | +0.39 pp | [-2.15, +3.23] | 0.255 | 0.418 |
| 20 | random vs source-control | abs. coverage deviation | -4.72 pp | [-6.58, -3.31] | <0.001 | <0.001 |
| 40 | random vs source-control | coverage | +0.16 pp | [-2.64, +3.46] | 0.139 | 0.418 |
| 40 | random vs source-control | abs. coverage deviation | -5.23 pp | [-7.32, -3.53] | <0.001 | <0.001 |
| 80 | random vs source-control | coverage | +0.00 pp | [-3.01, +3.55] | 0.083 | 0.334 |
| 80 | random vs source-control | abs. coverage deviation | -5.63 pp | [-7.87, -3.77] | <0.001 | <0.001 |
- minimum n [random]: mean coverage ≥ 0.90 at n = 10; ≤10 % under-covered subjects at n = 10

### E. Within-session drift: not reported (trial order is class-sorted, see note in D)

### F. Selective classification, LOSO-full (Table 5 / Fig. 5)
- Error without abstention 39.5 % → selective risk 31.6 % (relative change -20 %) at decisive rate 31.0 %;  test vs error: p_raw=<0.001, p_holm=<0.001.
- Confidence threshold (max p ≥ 0.90): decisive 0.3 %, selective risk 32.4 %.  CP vs threshold: decisive p_raw=<0.001, p_holm=<0.001; risk p_raw=0.688, p_holm=0.688.
- AURC 32.1 ± 13.4 % (oracle 10.1 ± 4.5 %).

## Draft sentences for Abstract / Results (direction-aware; edit before use)

- **BNCI2014-002.** Mean empirical coverage was 90.9 % under within-subject calibration and 91.1 % under size-matched LOSO calibration (nominal 90 %), while the SD of subject-level coverage rose from 1.2 pp to 11.1 pp and the share of subjects below 85 % coverage rose from 0 % to 29 %.
- **BNCI2014-002 (zero-shot).** Under-coverage with Standard CP was 29 %; with EA it fell from 29 % to 21 %; with tangent-space features it fell from 29 % to 14 %.
- **BNCI2014-002 (few-shot).** With n = 10 random target trials the mean coverage was 90.8 % (21.0 % of single runs under-covered); the first-n chronological protocol gave 91.4 % at n = 10 (14.3 % of runs under-covered) and 87.4 % (28.6 % of runs under-covered) at n = 80.
- **BNCI2014-001.** Mean empirical coverage was 91.3 % under within-subject calibration and 91.9 % under size-matched LOSO calibration (nominal 90 %), while the SD of subject-level coverage rose from 1.3 pp to 6.2 pp and the share of subjects below 85 % coverage rose from 0 % to 11 %.
- **BNCI2014-001 (zero-shot).** Under-coverage with Standard CP was 22 %; with EA it remained at 22 %; with tangent-space features it fell from 22 % to 11 %.
- **BNCI2014-001 (few-shot).** With n = 10 random target trials the mean coverage was 92.2 % (15.6 % of single runs under-covered); the first-n chronological protocol gave 84.3 % at n = 10 (66.7 % of runs under-covered) and 89.7 % (22.2 % of runs under-covered) at n = 80.
- **Cho2017.** Mean empirical coverage was 90.3 % under within-subject calibration and 90.2 % under size-matched LOSO calibration (nominal 90 %), while the SD of subject-level coverage rose from 1.3 pp to 11.0 pp and the share of subjects below 85 % coverage rose from 0 % to 20 %.
- **Cho2017 (zero-shot).** Under-coverage with Standard CP was 20 %; with EA it remained at 20 %; with tangent-space features it fell from 20 % to 14 %.
- **Cho2017 (few-shot).** With n = 10 random target trials the mean coverage was 91.4 % (18.9 % of single runs and 0 % of subjects (seed-mean) under-covered); chronological protocols are not applicable to this dataset.

## Claim check: does the data support the planned messages?

These are the messages the paper is planned to make. A ✗ means: do NOT write that sentence as is - rephrase it to match the numbers.

| Dataset | planned message | supported? | evidence |
|---|---|---|---|
| BNCI2014-002 | mean coverage stays within ±3 pp of 90 % under size-matched LOSO | ✓ | 91.1 % |
| BNCI2014-002 | under-coverage rate jumps by ≥10 pp from WS to size-matched LOSO | ✓ | 0 % → 29 % |
| BNCI2014-002 | size-matched LOSO under-coverage rate lies in 20–29 % | ✓ | 29 % |
| BNCI2014-002 | covariance weighting does not change coverage deviation materially (|Δdev|<1 pp and Holm p>0.05) | ✓ | Δdev=+0.31 pp, p_holm=1.000 |
| BNCI2014-002 | EA + Standard reduces coverage deviation vs Standard (Holm p<0.05) | ✗ | Δdev=+0.76 pp, under-cov 29→21 %, p_holm=1.000 |
| BNCI2014-002 | TS + Standard reduces coverage deviation vs Standard (Holm p<0.05) | ✗ | Δdev=+0.67 pp, under-cov 29→14 %, p_holm=1.000 |
| BNCI2014-002 | random few-shot restores mean coverage ≥ 0.90 already at n = 10 | ✓ | 90.8 % |
| BNCI2014-002 | chronological few-shot is still worse than random at n = 80 (lower coverage or ≥10 pp more under-covered SINGLE RUNS; descriptive only - see Holm p-values) | ✓ | chrono 87.4 % cov / 28.6 % runs under-covered vs random 90.2 % / 9.5 % (per-run) |
| BNCI2014-001 | mean coverage stays within ±3 pp of 90 % under size-matched LOSO | ✓ | 91.9 % |
| BNCI2014-001 | under-coverage rate jumps by ≥10 pp from WS to size-matched LOSO | ✓ | 0 % → 11 % |
| BNCI2014-001 | size-matched LOSO under-coverage rate lies in 20–29 % | ✗ | 11 % |
| BNCI2014-001 | covariance weighting does not change coverage deviation materially (|Δdev|<1 pp and Holm p>0.05) | ✓ | Δdev=+0.15 pp, p_holm=1.000 |
| BNCI2014-001 | EA + Standard reduces coverage deviation vs Standard (Holm p<0.05) | ✗ | Δdev=+0.54 pp, under-cov 22→22 %, p_holm=1.000 |
| BNCI2014-001 | TS + Standard reduces coverage deviation vs Standard (Holm p<0.05) | ✗ | Δdev=+1.94 pp, under-cov 22→11 %, p_holm=1.000 |
| BNCI2014-001 | random few-shot restores mean coverage ≥ 0.90 already at n = 10 | ✓ | 92.2 % |
| BNCI2014-001 | chronological few-shot is still worse than random at n = 80 (lower coverage or ≥10 pp more under-covered SINGLE RUNS; descriptive only - see Holm p-values) | ✓ | chrono 89.7 % cov / 22.2 % runs under-covered vs random 90.1 % / 11.9 % (per-run) |
| Cho2017 | mean coverage stays within ±3 pp of 90 % under size-matched LOSO | ✓ | 90.2 % |
| Cho2017 | under-coverage rate jumps by ≥10 pp from WS to size-matched LOSO | ✓ | 0 % → 20 % |
| Cho2017 | size-matched LOSO under-coverage rate lies in 20–29 % | ✓ | 20 % |
| Cho2017 | covariance weighting does not change coverage deviation materially (|Δdev|<1 pp and Holm p>0.05) | ✓ | Δdev=+0.08 pp, p_holm=0.771 |
| Cho2017 | EA + Standard reduces coverage deviation vs Standard (Holm p<0.05) | ✓ | Δdev=-3.50 pp, under-cov 20→20 %, p_holm=0.012 |
| Cho2017 | TS + Standard reduces coverage deviation vs Standard (Holm p<0.05) | ✓ | Δdev=-3.61 pp, under-cov 20→14 %, p_holm=0.005 |
| Cho2017 | random few-shot restores mean coverage ≥ 0.90 already at n = 10 | ✓ | 91.4 % |