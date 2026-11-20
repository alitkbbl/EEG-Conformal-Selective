# FEEDBACK REPORT  (send this whole file back)

- generated: 2026-11-19T14:50:30   total runtime: 152.9 min
- mode: **full**   datasets: ['BNCI2014_002', 'BNCI2014_001', 'Cho2017']
- environment: python 3.13.18 on Linux-6.6.159+-x86_64-with-glibc2.39, numpy 2.4.6, scipy 1.16.3, sklearn 1.6.1, pandas 2.2.3, matplotlib 3.10.0, mne 1.13.2, moabb 1.7.2
- colab: True   cpu count: 2

## 1. Stage summary
| stage | status | seconds |
|---|---|---|
| install / import packages | OK | 5.7 |
| self tests | OK | 0.0 |
| within-subject BNCI2014_002/CSP | OK | 24.1 |
| within-subject BNCI2014_002/TS | OK | 38.9 |
| LOSO BNCI2014_002/CSP | OK | 14.9 |
| LOSO BNCI2014_002/EA-CSP | OK | 14.3 |
| LOSO BNCI2014_002/TS | OK | 13.2 |
| DATASET BNCI2014_002 | OK | 106.4 |
| within-subject BNCI2014_001/CSP | OK | 12.3 |
| within-subject BNCI2014_001/TS | OK | 43.2 |
| LOSO BNCI2014_001/CSP | OK | 10.8 |
| LOSO BNCI2014_001/EA-CSP | OK | 11.1 |
| LOSO BNCI2014_001/TS | OK | 7.8 |
| DATASET BNCI2014_001 | OK | 87.0 |
| within-subject Cho2017/CSP | OK | 144.7 |
| within-subject Cho2017/TS | OK | 220.0 |
| LOSO Cho2017/CSP | OK | 688.9 |
| LOSO Cho2017/EA-CSP | OK | 735.8 |
| LOSO Cho2017/TS | OK | 6336.1 |
| DATASET Cho2017 | OK | 8914.4 |
| collect results + statistics | OK | 9.5 |
| tables | OK | 2.2 |
| sanity checks | OK | 0.1 |
| key findings | OK | 0.2 |
| figure fig_overview | OK | 3.7 |
| figure fig_paired_slopes | OK | 4.8 |
| figure fig_methods | OK | 4.4 |
| figure fig_reliability | OK | 2.6 |
| figure fig_calibration_bars | OK | 2.6 |
| figure fig_validity | OK | 2.7 |
| figure fig_class_cond | OK | 2.1 |
| figure fig_weighting | OK | 3.8 |
| figure fig_fewshot | OK | 4.8 |
| figure fig_fewshot_rates | OK | 3.7 |
| figure fig_drift | OK | 3.6 |
| figure fig_risk_coverage | OK | 1.8 |
| figure fig_selective_subjects | OK | 2.8 |
| figure fig_forest | OK | 1.8 |
| figure fig_caterpillar | OK | 1.4 |
| figure fig_acc_relations | OK | 3.1 |

**0 failed stage(s), 0 error(s), 1 warning(s)**

## 2. Automatic checks
| check | result | detail |
|---|---|---|
| conformal_q: n=9, alpha=.1 -> max score | PASS |  |
| conformal_q: n=5 -> +inf (vacuous) | PASS |  |
| conformal_q: n=10 -> max | PASS |  |
| conformal_q: n=40 -> 37th smallest score | PASS |  |
| conformal_q: n=20 -> 19th smallest score | PASS |  |
| weighted quantile with equal weights == split CP | PASS |  |
| riemann_mean of identical SPD matrices | PASS |  |
| tangent vectors have ~zero mean at the Riemannian mean | PASS |  |
| riemann_dist(A,A)=0 and symmetric | PASS |  |
| singleton set <=> confidence threshold (q=0.3) | PASS |  |
| singleton set <=> confidence threshold (q=0.7) | PASS |  |
| ECE/Brier/logloss are finite and in range | PASS |  |
| CSP returns 2 filters for n_pairs=1 | PASS |  |
| BNCI2014_002: covariances finite | PASS |  |
| BNCI2014_002: covariances SPD (min eig>0 on 200 random trials) | PASS |  |
| BNCI2014_002: every subject has both classes with >=20 trials | PASS | min count 80 |
| BNCI2014_001: covariances finite | PASS |  |
| BNCI2014_001: covariances SPD (min eig>0 on 200 random trials) | PASS |  |
| BNCI2014_001: every subject has both classes with >=20 trials | PASS | min count 144 |
| Cho2017: covariances finite | PASS |  |
| Cho2017: covariances SPD (min eig>0 on 200 random trials) | PASS |  |
| Cho2017: every subject has both classes with >=20 trials | PASS | min count 100 |
| BNCI2014_002: within-subject mean coverage >= 0.86 (exchangeable regime) | PASS | 0.909 |
| BNCI2014_002: LOSO mean accuracy > 0.5 | PASS | 0.640 |
| BNCI2014_002: no NaN in LOSO key metrics | PASS |  |
| BNCI2014_002: n=5 gives vacuous sets (cov=1, size=2) | PASS |  |
| BNCI2014_002: LOSO singleton rule == confidence threshold on real predictions | PASS | max mismatch 0.0000 |
| BNCI2014_001: within-subject mean coverage >= 0.86 (exchangeable regime) | PASS | 0.913 |
| BNCI2014_001: LOSO mean accuracy > 0.5 | PASS | 0.695 |
| BNCI2014_001: no NaN in LOSO key metrics | PASS |  |
| BNCI2014_001: n=5 gives vacuous sets (cov=1, size=2) | PASS |  |
| BNCI2014_001: LOSO singleton rule == confidence threshold on real predictions | PASS | max mismatch 0.0000 |
| Cho2017: within-subject mean coverage >= 0.86 (exchangeable regime) | PASS | 0.903 |
| Cho2017: LOSO mean accuracy > 0.5 | PASS | 0.605 |
| Cho2017: no NaN in LOSO key metrics | PASS |  |
| Cho2017: n=5 gives vacuous sets (cov=1, size=2) | PASS |  |
| Cho2017: LOSO singleton rule == confidence threshold on real predictions | PASS | max mismatch 0.0000 |

## 3. Errors (with tracebacks)
none

## 4. Warnings
- Cho2017: MOABB exposes no 'excluded_subjects'; using fallback exclusion [32, 46, 49] - verify in the MOABB docs

## 5. Data summaries and results
### Data summary: BNCI2014_002
```
MOABB BNCI2014_002, band 8.0-30.0 Hz, resample 128
classes=['feet', 'right_hand']  N=14  channels=15  total trials=2240
trials/subject: min=160 median=160 max=160
class balance (class1 share): min=0.50 max=0.50
sessions/subject: [1]
```
### Data summary: BNCI2014_001
```
MOABB BNCI2014_001, band 8.0-30.0 Hz, resample 128
classes=['left_hand', 'right_hand']  N=9  channels=22  total trials=2592
trials/subject: min=288 median=288 max=288
class balance (class1 share): min=0.50 max=0.50
sessions/subject: [2]
```
### Data summary: Cho2017
```
MOABB Cho2017, band 8.0-30.0 Hz, resample 128
classes=[np.str_('left_hand'), np.str_('right_hand')]  N=49  channels=64  total trials=9880
trials/subject: min=200 median=200 max=240
class balance (class1 share): min=0.50 max=0.50
sessions/subject: [1]
```
### table1_matched_baseline
```
Dataset                 Protocol    Acc. (%)           ECE    Cov. (%)    Set Size  N
BNCI2014-002             Within-Subj. 77.7 ± 12.9 0.067 ± 0.036  90.9 ± 1.2 1.34 ± 0.25 14
BNCI2014-002 LOSO (size-matched cal.) 64.0 ± 14.0 0.152 ± 0.076 91.1 ± 11.1 1.67 ± 0.25 14
BNCI2014-002         LOSO (full cal.) 64.0 ± 14.0 0.152 ± 0.076 90.2 ± 12.7 1.63 ± 0.29 14
BNCI2014-001             Within-Subj. 77.7 ± 15.5 0.063 ± 0.046  91.3 ± 1.3 1.34 ± 0.32  9
BNCI2014-001 LOSO (size-matched cal.) 69.5 ± 13.4 0.089 ± 0.036  91.9 ± 6.2 1.55 ± 0.22  9
BNCI2014-001         LOSO (full cal.) 69.5 ± 13.4 0.089 ± 0.036  90.1 ± 7.0 1.49 ± 0.21  9
     Cho2017             Within-Subj. 63.5 ± 11.6 0.155 ± 0.066  90.3 ± 1.3 1.61 ± 0.22 49
     Cho2017 LOSO (size-matched cal.) 60.5 ± 10.7 0.109 ± 0.078 90.2 ± 11.0 1.70 ± 0.22 49
     Cho2017         LOSO (full cal.) 60.5 ± 10.7 0.109 ± 0.078 90.0 ± 12.0 1.69 ± 0.24 49
```
### table2a_probability_calibration
```
Dataset  Protocol Probabilities           ECE         Brier       LogLoss
BNCI2014-002        WS           Raw 0.067 ± 0.036 0.150 ± 0.076 0.469 ± 0.215
BNCI2014-002        WS         Platt 0.053 ± 0.019 0.151 ± 0.072 0.489 ± 0.193
BNCI2014-002        WS      Isotonic 0.092 ± 0.033 0.161 ± 0.077 0.888 ± 0.337
BNCI2014-002 LOSO-full           Raw 0.152 ± 0.076 0.227 ± 0.058 0.654 ± 0.143
BNCI2014-002 LOSO-full         Platt 0.151 ± 0.071 0.230 ± 0.049 0.663 ± 0.128
BNCI2014-002 LOSO-full      Isotonic 0.148 ± 0.065 0.227 ± 0.054 0.649 ± 0.127
BNCI2014-001        WS           Raw 0.063 ± 0.046 0.145 ± 0.090 0.446 ± 0.250
BNCI2014-001        WS         Platt 0.041 ± 0.017 0.142 ± 0.084 0.442 ± 0.212
BNCI2014-001        WS      Isotonic 0.066 ± 0.026 0.150 ± 0.087 0.715 ± 0.312
BNCI2014-001 LOSO-full           Raw 0.089 ± 0.036 0.195 ± 0.067 0.571 ± 0.162
BNCI2014-001 LOSO-full         Platt 0.092 ± 0.033 0.195 ± 0.067 0.572 ± 0.161
BNCI2014-001 LOSO-full      Isotonic 0.108 ± 0.040 0.201 ± 0.065 0.595 ± 0.165
     Cho2017        WS           Raw 0.155 ± 0.066 0.245 ± 0.072 0.769 ± 0.216
     Cho2017        WS         Platt 0.057 ± 0.014 0.218 ± 0.050 0.629 ± 0.112
     Cho2017        WS      Isotonic 0.093 ± 0.016 0.229 ± 0.053 0.982 ± 0.171
     Cho2017 LOSO-full           Raw 0.109 ± 0.078 0.237 ± 0.034 0.670 ± 0.075
     Cho2017 LOSO-full         Platt 0.107 ± 0.076 0.238 ± 0.025 0.669 ± 0.054
     Cho2017 LOSO-full      Isotonic 0.100 ± 0.074 0.238 ± 0.030 0.671 ± 0.064
```
### table2b_zero_shot_cp
```
Dataset                 Method    Acc. (%)    Cov. (%) Class gap (%)    Set size  Under-cov. (%)
BNCI2014-002            Standard CP 64.0 ± 14.0 90.2 ± 12.7   20.6 ± 18.0 1.63 ± 0.29              29
BNCI2014-002 Covariance-weighted CP 64.0 ± 14.0 89.9 ± 13.2   21.2 ± 19.1 1.62 ± 0.31              29
BNCI2014-002            Mondrian CP 64.0 ± 14.0 89.5 ± 14.4   22.4 ± 21.1 1.62 ± 0.32              29
BNCI2014-002       EA + Standard CP 70.8 ± 14.9 89.2 ± 17.0   20.3 ± 27.9 1.54 ± 0.36              21
BNCI2014-002       TS + Standard CP  61.2 ± 9.3 90.3 ± 17.3   21.2 ± 29.1 1.67 ± 0.33              14
BNCI2014-002       TS + Mondrian CP  61.2 ± 9.3 88.9 ± 16.3   22.1 ± 27.0 1.64 ± 0.34              21
BNCI2014-002   TS + Cov-weighted CP  61.2 ± 9.3 89.6 ± 17.1   21.2 ± 29.1 1.65 ± 0.32              14
BNCI2014-001            Standard CP 69.5 ± 13.4  90.1 ± 7.0    12.7 ± 9.8 1.49 ± 0.21              22
BNCI2014-001 Covariance-weighted CP 69.5 ± 13.4  89.7 ± 7.1   13.0 ± 10.1 1.48 ± 0.22              22
BNCI2014-001            Mondrian CP 69.5 ± 13.4  90.0 ± 7.4    13.1 ± 8.9 1.49 ± 0.22              22
BNCI2014-001       EA + Standard CP 74.1 ± 14.1  90.8 ± 6.7     8.1 ± 1.3 1.44 ± 0.15              22
BNCI2014-001       TS + Standard CP 67.5 ± 12.4 90.6 ± 11.5   15.0 ± 19.5 1.56 ± 0.22              11
BNCI2014-001       TS + Mondrian CP 67.5 ± 12.4 91.6 ± 10.0   14.8 ± 15.6 1.58 ± 0.21              11
BNCI2014-001   TS + Cov-weighted CP 67.5 ± 12.4 90.1 ± 12.0   16.1 ± 20.3 1.53 ± 0.23              11
     Cho2017            Standard CP 60.5 ± 10.7 90.0 ± 12.0   17.9 ± 19.2 1.69 ± 0.24              20
     Cho2017 Covariance-weighted CP 60.5 ± 10.7 89.7 ± 12.1   18.2 ± 19.3 1.68 ± 0.25              22
     Cho2017            Mondrian CP 60.5 ± 10.7 89.7 ± 12.3   17.9 ± 20.1 1.68 ± 0.25              22
     Cho2017       EA + Standard CP 66.0 ± 11.6  90.1 ± 6.8     7.4 ± 5.1 1.59 ± 0.15              20
     Cho2017       TS + Standard CP  60.6 ± 8.7  89.8 ± 6.9   13.7 ± 10.9 1.65 ± 0.14              14
     Cho2017       TS + Mondrian CP  60.6 ± 8.7  89.9 ± 7.0   13.5 ± 11.1 1.65 ± 0.14              14
     Cho2017   TS + Cov-weighted CP  60.6 ± 8.7  89.6 ± 7.0   13.7 ± 11.1 1.64 ± 0.14              14
```
### table4_selective_classification
```
Dataset  Protocol                                   Rule Decisive rate (%)               Selective risk (%)
BNCI2014-002 LOSO-full                          No abstention       100.0 ± 0.0                      36.0 ± 14.0
BNCI2014-002 LOSO-full   Confidence threshold (max p >= 0.90)         2.8 ± 8.1                      23.8 ± 26.2
BNCI2014-002 LOSO-full                CP singleton (Standard)       37.2 ± 29.2                      23.3 ± 20.8
BNCI2014-002 LOSO-full                CP singleton (Mondrian)       37.5 ± 32.4                      23.8 ± 23.7
BNCI2014-002 LOSO-full            CP singleton (Cov-weighted)       37.7 ± 31.1                      25.9 ± 20.3
BNCI2014-002 LOSO-full AURC (confidence ranking = CP ranking)                --  27.5 ± 16.1  (oracle 8.9 ± 5.7)
BNCI2014-002        WS                          No abstention       100.0 ± 0.0                      22.3 ± 12.9
BNCI2014-002        WS   Confidence threshold (max p >= 0.90)       42.6 ± 26.1                      12.2 ± 12.6
BNCI2014-002        WS                CP singleton (Standard)       64.4 ± 22.5                      16.0 ± 11.2
BNCI2014-002        WS                CP singleton (Mondrian)       51.0 ± 23.2                      15.4 ± 12.0
BNCI2014-002        WS AURC (confidence ranking = CP ranking)                --  14.7 ± 13.1  (oracle 3.8 ± 3.9)
BNCI2014-001 LOSO-full                          No abstention       100.0 ± 0.0                      30.5 ± 13.4
BNCI2014-001 LOSO-full   Confidence threshold (max p >= 0.90)         7.3 ± 7.2                      14.3 ± 25.9
BNCI2014-001 LOSO-full                CP singleton (Standard)       50.7 ± 21.2                      23.5 ± 18.3
BNCI2014-001 LOSO-full                CP singleton (Mondrian)       51.2 ± 21.9                      23.4 ± 18.5
BNCI2014-001 LOSO-full            CP singleton (Cov-weighted)       52.1 ± 21.5                      23.3 ± 17.2
BNCI2014-001 LOSO-full AURC (confidence ranking = CP ranking)                --  22.4 ± 17.5  (oracle 6.4 ± 4.7)
BNCI2014-001        WS                          No abstention       100.0 ± 0.0                      22.3 ± 15.5
BNCI2014-001        WS   Confidence threshold (max p >= 0.90)       46.5 ± 30.9                      13.7 ± 14.6
BNCI2014-001        WS                CP singleton (Standard)       62.5 ± 27.6                      16.7 ± 15.3
BNCI2014-001        WS                CP singleton (Mondrian)       64.7 ± 26.6                      17.1 ± 14.6
BNCI2014-001        WS AURC (confidence ranking = CP ranking)                --  15.3 ± 16.5  (oracle 4.2 ± 5.0)
     Cho2017 LOSO-full                          No abstention       100.0 ± 0.0                      39.5 ± 10.7
     Cho2017 LOSO-full   Confidence threshold (max p >= 0.90)         0.3 ± 0.9                      32.4 ± 38.3
     Cho2017 LOSO-full                CP singleton (Standard)       31.0 ± 24.3                      31.6 ± 22.7
     Cho2017 LOSO-full                CP singleton (Mondrian)       31.5 ± 24.5                      30.7 ± 20.6
     Cho2017 LOSO-full            CP singleton (Cov-weighted)       31.9 ± 24.5                      30.6 ± 21.3
     Cho2017 LOSO-full AURC (confidence ranking = CP ranking)                -- 32.1 ± 13.4  (oracle 10.1 ± 4.5)
     Cho2017        WS                          No abstention       100.0 ± 0.0                      36.5 ± 11.6
     Cho2017        WS   Confidence threshold (max p >= 0.90)       30.9 ± 17.5                      28.3 ± 14.5
     Cho2017        WS                CP singleton (Standard)       38.7 ± 20.4                      30.5 ± 13.5
     Cho2017        WS                CP singleton (Mondrian)       38.2 ± 20.4                      30.7 ± 13.1
     Cho2017        WS AURC (confidence ranking = CP ranking)                --  30.6 ± 14.3  (oracle 8.8 ± 4.8)
```
### table5_bci_illiteracy
```
Dataset              Group  N WS acc (%) LOSO acc (%) Abstention (%) Sel. risk (%) Errors rejected (%) Correct retained (%) Spearman(WS acc, abst.) Spearman(LOSO acc, abst.)
BNCI2014-002 low (WS acc < 70%)  3 58.5 ± 4.3   55.6 ± 8.1    72.1 ± 31.2   44.7 ± 20.6         76.4 ± 25.9          31.5 ± 36.8         -0.50 (p=0.067)           -0.03 (p=0.923)
BNCI2014-002               high 11 83.0 ± 8.6  66.3 ± 14.7    60.2 ± 29.6   17.4 ± 17.3         77.1 ± 27.2          46.3 ± 32.7         -0.50 (p=0.067)           -0.03 (p=0.923)
BNCI2014-001 low (WS acc < 70%)  3 60.0 ± 9.2   55.9 ± 4.0    59.4 ± 20.5    46.2 ± 7.9         58.8 ± 17.5          39.9 ± 22.8         -0.72 (p=0.030)           -0.72 (p=0.030)
BNCI2014-001               high  6 86.5 ± 8.3  76.3 ± 10.7    44.3 ± 21.5    12.1 ± 6.4         72.6 ± 11.4          63.2 ± 20.5         -0.72 (p=0.030)           -0.72 (p=0.030)
     Cho2017 low (WS acc < 70%) 37 58.2 ± 6.5   58.2 ± 6.9    68.1 ± 26.7   35.1 ± 22.9         74.3 ± 26.2          36.1 ± 28.3         -0.04 (p=0.792)            0.21 (p=0.139)
     Cho2017               high 12 80.0 ± 7.7  67.6 ± 16.6    71.6 ± 15.6   20.7 ± 19.3         88.2 ± 12.8          33.1 ± 17.4         -0.04 (p=0.792)            0.21 (p=0.139)
```
### table7_min_n
```
dataset pipeline strategy  n_min_mean_cov  n_min_undercov_le10pct
BNCI2014_002      CSP   random            10.0                    10.0
BNCI2014_002      CSP   chrono            10.0                    20.0
BNCI2014_002   EA-CSP   random            10.0                    10.0
BNCI2014_002   EA-CSP   chrono            10.0                    10.0
BNCI2014_002       TS   random            10.0                    10.0
BNCI2014_002       TS   chrono             NaN                     NaN
BNCI2014_001      CSP   random            10.0                    10.0
BNCI2014_001      CSP   chrono             NaN                     NaN
BNCI2014_001   EA-CSP   random            10.0                    10.0
BNCI2014_001   EA-CSP   chrono             NaN                     NaN
BNCI2014_001       TS   random            10.0                    10.0
BNCI2014_001       TS   chrono            80.0                    80.0
     Cho2017      CSP   random            10.0                    10.0
     Cho2017      CSP   chrono             NaN                     NaN
     Cho2017   EA-CSP   random            10.0                    10.0
     Cho2017   EA-CSP   chrono             NaN                     NaN
     Cho2017       TS   random            10.0                    10.0
     Cho2017       TS   chrono             NaN                     NaN
```
### Significant Holm-adjusted tests (first 40)
```
dataset                                     family                      comparison    metric      diff   p_holm
BNCI2014_002                      F1 WS vs LOSO-matched              WS vs LOSO-matched       acc  0.137054 0.003418
BNCI2014_002                      F1 WS vs LOSO-matched              WS vs LOSO-matched   raw_ece -0.085378 0.026855
BNCI2014_002                      F1 WS vs LOSO-matched              WS vs LOSO-matched   std_dev -0.084942 0.000610
BNCI2014_002                      F1 WS vs LOSO-matched              WS vs LOSO-matched  std_size -0.336379 0.003418
BNCI2014_002         F1x exploratory WS vs LOSO-matched              WS vs LOSO-matched        f1  0.191603 0.000732
BNCI2014_002         F1x exploratory WS vs LOSO-matched              WS vs LOSO-matched raw_brier -0.077416 0.001709
BNCI2014_002         F1x exploratory WS vs LOSO-matched              WS vs LOSO-matched    raw_ll -0.185775 0.004028
BNCI2014_002         F1x exploratory WS vs LOSO-matched              WS vs LOSO-matched   std_gap -0.156494 0.000610
BNCI2014_002         F1x exploratory WS vs LOSO-matched              WS vs LOSO-matched   mon_gap -0.114756 0.000610
BNCI2014_002                         F1 WS vs LOSO-full                 WS vs LOSO-full       acc  0.137054 0.003418
BNCI2014_002                         F1 WS vs LOSO-full                 WS vs LOSO-full   raw_ece -0.085378 0.026855
BNCI2014_002                         F1 WS vs LOSO-full                 WS vs LOSO-full   std_dev -0.097768 0.000610
BNCI2014_002                         F1 WS vs LOSO-full                 WS vs LOSO-full  std_size -0.291518 0.020142
BNCI2014_002            F1x exploratory WS vs LOSO-full                 WS vs LOSO-full        f1  0.191603 0.001221
BNCI2014_002            F1x exploratory WS vs LOSO-full                 WS vs LOSO-full raw_brier -0.077416 0.003418
BNCI2014_002            F1x exploratory WS vs LOSO-full                 WS vs LOSO-full    raw_ll -0.185775 0.004028
BNCI2014_002            F1x exploratory WS vs LOSO-full                 WS vs LOSO-full   std_gap -0.166369 0.003418
BNCI2014_002            F1x exploratory WS vs LOSO-full                 WS vs LOSO-full   mon_gap -0.168452 0.003418
BNCI2014_002                     F2 WS: Isotonic vs raw                 Isotonic vs raw       ece  0.025521 0.002319
BNCI2014_002                   F2 WS: Isotonic vs Platt               Isotonic vs Platt       ece  0.038794 0.000366
BNCI2014_002                     F2 WS: Isotonic vs raw                 Isotonic vs raw     brier  0.011758 0.000732
BNCI2014_002                   F2 WS: Isotonic vs Platt               Isotonic vs Platt     brier  0.009991 0.001221
BNCI2014_002                     F2 WS: Isotonic vs raw                 Isotonic vs raw        ll  0.419756 0.000732
BNCI2014_002                   F2 WS: Isotonic vs Platt               Isotonic vs Platt        ll  0.399487 0.000488
BNCI2014_002    F4 [CSP] random vs source-control / dev random vs source-control (n=10)       dev -0.053254 0.000488
BNCI2014_002    F4 [CSP] chrono vs source-control / dev chrono vs source-control (n=10)       dev -0.060587 0.000977
BNCI2014_002    F4 [CSP] random vs source-control / dev random vs source-control (n=20)       dev -0.057075 0.000488
BNCI2014_002    F4 [CSP] chrono vs source-control / dev chrono vs source-control (n=20)       dev -0.058776 0.003662
BNCI2014_002    F4 [CSP] random vs source-control / dev random vs source-control (n=40)       dev -0.065893 0.000488
BNCI2014_002    F4 [CSP] chrono vs source-control / dev chrono vs source-control (n=40)       dev -0.035496 0.049072
BNCI2014_002    F4 [CSP] random vs source-control / dev random vs source-control (n=80)       dev -0.071161 0.000488
BNCI2014_002 F4 [EA-CSP] random vs source-control / dev random vs source-control (n=10)       dev -0.055317 0.005202
BNCI2014_002 F4 [EA-CSP] chrono vs source-control / dev chrono vs source-control (n=10)       dev -0.071492 0.004883
BNCI2014_002 F4 [EA-CSP] random vs source-control / dev random vs source-control (n=20)       dev -0.069694 0.001221
BNCI2014_002 F4 [EA-CSP] chrono vs source-control / dev chrono vs source-control (n=20)       dev -0.067415 0.005127
BNCI2014_002 F4 [EA-CSP] random vs source-control / dev random vs source-control (n=40)       dev -0.079028 0.000488
BNCI2014_002 F4 [EA-CSP] random vs source-control / dev random vs source-control (n=80)       dev -0.084256 0.000488
BNCI2014_002 F4 [EA-CSP] chrono vs source-control / dev chrono vs source-control (n=80)       dev -0.069137 0.033203
BNCI2014_002     F4 [TS] random vs source-control / dev random vs source-control (n=10)       dev -0.060730 0.000488
BNCI2014_002     F4 [TS] random vs source-control / dev random vs source-control (n=20)       dev -0.074779 0.000488
```
### Key findings (auto)
```
# Auto-generated key findings (numbers for the paper's \todo{} blocks)

Nominal level 1-α = 0.90.  All values are subject-level means (± SD unless stated). p-values are Holm-adjusted two-sided Wilcoxon signed-rank tests across subjects, per dataset, within small pre-defined families (see stats_all_tests.csv, column `family`).
These are *descriptions of the numbers*, not interpretations: check them against the figures before writing the Discussion.

## BNCI2014-002  (N = 14 subjects)

**A. Matched within-subject vs LOSO**
- Accuracy 77.7% (WS) → 64.0% (LOSO); ECE 0.067 → 0.152 (p_acc=0.003, p_ECE=0.027).
- Coverage at α=0.1: WS 90.9%, LOSO size-matched 91.1%, LOSO full 90.2% (p WS vs matched = 0.903).
- Average set size: 1.34 (WS) vs 1.67 (matched) vs 1.63 (full). Under-coverage rate (<85%): WS 0%, matched 29%, full 29% of subjects.

**B. Probability calibration (LOSO, CSP)**
- Raw: ECE 0.152, Brier 0.227, LL 0.654; Platt: ECE 0.151, Brier 0.230, LL 0.663; Isotonic: ECE 0.148, Brier 0.227, LL 0.649.
- Platt vs raw ECE p=1.000; Isotonic vs raw ECE p=1.000.

**C. Zero-shot conformal variants (LOSO-full)**
- Standard: coverage 90.2%, class gap 20.6%, set size 1.63, under-coverage 29% of subjects.
- Mondrian: coverage 89.5%, class gap 22.4%, set size 1.62, under-coverage 29% of subjects.
- Cov-weighted: coverage 89.9%, class gap 21.2%, set size 1.62, under-coverage 29% of subjects.
- EA+Standard: coverage 89.2%, class gap 20.3%, set size 1.54, under-coverage 21% of subjects.
- TS+Standard: coverage 90.3%, class gap 21.2%, set size 1.67, under-coverage 14% of subjects.
- |coverage−0.90| vs Standard: Mondrian p=0.520, Cov-weighted p=1.000, EA p=1.000; class-gap: Mondrian p=0.570.

**D. Few-shot recovery (CSP)**
- random: n=5: 100.0% (size 2.00); n=10: 90.8% (size 1.59); n=20: 90.2% (size 1.55); n=40: 90.8% (size 1.55); n=80: 90.2% (size 1.53)
- chrono: n=5: 100.0% (size 2.00); n=10: 91.4% (size 1.58); n=20: 92.2% (size 1.59); n=40: 90.0% (size 1.54); n=80: 87.4% (size 1.47)
- src_ctrl_random: n=5: 100.0% (size 2.00); n=10: 90.3% (size 1.68); n=20: 90.5% (size 1.65); n=40: 90.8% (size 1.65); n=80: 90.5% (size 1.64)
- minimum n (≥10) with mean coverage ≥ 0.90 [random]: 10; with ≤10% under-covered subjects: 10
- minimum n (≥10) with mean coverage ≥ 0.90 [chrono]: 10; with ≤10% under-covered subjects: 20
- chrono − random coverage at n=20: p=n/a; random vs source-control |dev| p=n/a
- chrono − random coverage at n=40: p=n/a; random vs source-control |dev| p=n/a

**E. Selective classification (LOSO, CSP)**
- Error without abstention 36.0% → selective risk 23.3% (relative reduction 35%) at decisive rate 37.2% (p=0.008).
- Plain confidence threshold (max p ≥ 0.90): decisive 2.8%, risk 23.8%. AURC 27.5% (oracle 8.9%).

- Spearman(WS accuracy, abstention rate) = -0.50 (p=0.067); 3 subject(s) below 70% WS accuracy.

## BNCI2014-001  (N = 9 subjects)

**A. Matched within-subject vs LOSO**
- Accuracy 77.7% (WS) → 69.5% (LOSO); ECE 0.063 → 0.089 (p_acc=0.039, p_ECE=0.500).
- Coverage at α=0.1: WS 91.3%, LOSO size-matched 91.9%, LOSO full 90.1% (p WS vs matched = 0.570).
- Average set size: 1.34 (WS) vs 1.55 (matched) vs 1.49 (full). Under-coverage rate (<85%): WS 0%, matched 11%, full 22% of subjects.

**B. Probability calibration (LOSO, CSP)**
- Raw: ECE 0.089, Brier 0.195, LL 0.571; Platt: ECE 0.092, Brier 0.195, LL 0.572; Isotonic: ECE 0.108, Brier 0.201, LL 0.595.
- Platt vs raw ECE p=1.000; Isotonic vs raw ECE p=0.223.

**C. Zero-shot conformal variants (LOSO-full)**
- Standard: coverage 90.1%, class gap 12.7%, set size 1.49, under-coverage 22% of subjects.
- Mondrian: coverage 90.0%, class gap 13.1%, set size 1.49, under-coverage 22% of subjects.
- Cov-weighted: coverage 89.7%, class gap 13.0%, set size 1.48, under-coverage 22% of subjects.
- EA+Standard: coverage 90.8%, class gap 8.1%, set size 1.44, under-coverage 22% of subjects.
- TS+Standard: coverage 90.6%, class gap 15.0%, set size 1.56, under-coverage 11% of subjects.
- |coverage−0.90| vs Standard: Mondrian p=0.938, Cov-weighted p=1.000, EA p=0.359; class-gap: Mondrian p=1.000.

**D. Few-shot recovery (CSP)**
- random: n=5: 100.0% (size 2.00); n=10: 92.2% (size 1.55); n=20: 90.3% (size 1.49); n=40: 90.3% (size 1.48); n=80: 90.1% (size 1.47)
- chrono: n=5: 100.0% (size 2.00); n=10: 84.3% (size 1.38); n=20: 88.0% (size 1.44); n=40: 90.0% (size 1.49); n=80: 89.7% (size 1.48)
- src_ctrl_random: n=5: 100.0% (size 2.00); n=10: 91.6% (size 1.57); n=20: 89.8% (size 1.51); n=40: 90.4% (size 1.50); n=80: 90.3% (size 1.50)
- minimum n (≥10) with mean coverage ≥ 0.90 [random]: 10; with ≤10% under-covered subjects: 10
- minimum n (≥10) with mean coverage ≥ 0.90 [chrono]: not reached within the tested budgets; with ≤10% under-covered subjects: not reached within the tested budgets
- chrono − random coverage at n=20: p=n/a; random vs source-control |dev| p=n/a
- chrono − random coverage at n=40: p=n/a; random vs source-control |dev| p=n/a

**E. Selective classification (LOSO, CSP)**
- Error without abstention 30.5% → selective risk 23.5% (relative reduction 23%) at decisive rate 50.7% (p=0.078).
- Plain confidence threshold (max p ≥ 0.90): decisive 7.3%, risk 14.3%. AURC 22.4% (oracle 6.4%).

- Spearman(WS accuracy, abstention rate) = -0.72 (p=0.030); 3 subject(s) below 70% WS accuracy.

## Cho2017  (N = 49 subjects)

**A. Matched within-subject vs LOSO**
- Accuracy 63.5% (WS) → 60.5% (LOSO); ECE 0.155 → 0.109 (p_acc=0.221, p_ECE=0.006).
- Coverage at α=0.1: WS 90.3%, LOSO size-matched 90.2%, LOSO full 90.0% (p WS vs matched = 0.219).
- Average set size: 1.61 (WS) vs 1.70 (matched) vs 1.69 (full). Under-coverage rate (<85%): WS 0%, matched 20%, full 20% of subjects.

**B. Probability calibration (LOSO, CSP)**
- Raw: ECE 0.109, Brier 0.237, LL 0.670; Platt: ECE 0.107, Brier 0.238, LL 0.669; Isotonic: ECE 0.100, Brier 0.238, LL 0.671.
- Platt vs raw ECE p=1.000; Isotonic vs raw ECE p=0.350.

**C. Zero-shot conformal variants (LOSO-full)**
- Standard: coverage 
```
### Main numbers (LOSO-full, CSP) per dataset
```
BNCI2014_002: acc=0.640, raw_ece=0.152, std_cov=0.902, mon_cov=0.895, w_cov=0.899, std_size=1.628, std_phi=0.372, std_selrisk=0.233
BNCI2014_001: acc=0.695, raw_ece=0.089, std_cov=0.901, mon_cov=0.900, w_cov=0.897, std_size=1.493, std_phi=0.507, std_selrisk=0.235
Cho2017: acc=0.605, raw_ece=0.109, std_cov=0.900, mon_cov=0.897, w_cov=0.897, std_size=1.690, std_phi=0.310, std_selrisk=0.316
```

## 6. Configuration
```
{
 "MODE": "full",
 "OUT_DIR": "bci_cp_results",
 "USE_DRIVE": true,
 "FORCE_RECOMPUTE": false,
 "CACHE_VERSION": "v1",
 "SHOW_FIGS": true,
 "SEED": 42,
 "ALPHA": 0.1,
 "DATASETS": [
  "BNCI2014_002",
  "BNCI2014_001",
  "Cho2017"
 ],
 "MAX_SUBJECTS": {},
 "EXCLUDE_SUBJECTS": {
  "Cho2017": "auto"
 },
 "FMIN": 8.0,
 "FMAX": 30.0,
 "RESAMPLE": 128,
 "TMIN": null,
 "TMAX": null,
 "COV_RIDGE": 0.001,
 "N_CSP_PAIRS": 3,
 "LR_CS": [
  0.001,
  0.01,
  0.1,
  1.0,
  10.0,
  100.0
 ],
 "LR_CS_TS": [
  0.0001,
  0.001,
  0.01,
  0.1,
  1.0
 ],
 "WS_REPEATS": 3,
 "SIZE_MATCH_DRAWS": 100,
 "ALPHA_SWEEP_DRAWS": 20,
 "FEWSHOT_N": [
  5,
  10,
  20,
  40,
  80
 ],
 "N_SEEDS": 30,
 "GAMMA_MAIN": 2.0,
 "GAMMA_SWEEP": [
  0.5,
  1.0,
  2.0,
  4.0,
  8.0
 ],
 "ALPHA_GRID": [
  0.02,
  0.05,
  0.1,
  0.15,
  0.2,
  0.3,
  0.4,
  0.5
 ],
 "DRIFT_BLOCKS": 5,
 "THR_BASELINE": 0.9,
 "TS_ENABLED": true,
 "TS_MAX_CHANNELS": 24,
 "TS_CAP_THRESHOLD_TRIALS": 6000,
 "TS_TRAIN_CAP_PER_SUBJ": 60,
 "PROTO_MAX_TRIALS": 100,
 "N_BOOT": 5000,
 "UNDER_COV_MARGIN": 0.05,
 "LOW_PERF_THRESH": 0.7,
 "DPI": 300
}
```

## 7. Output files (54)
data/alpha_sweep.csv, data/fewshot_per_run.csv, data/fewshot_per_subject.csv, data/gamma_sweep.csv, data/per_subject_results.csv, data/selective_per_subject.csv, data/subject_info.csv, data/temporal_drift.csv, figures/fig00_subject_accuracy.pdf, figures/fig00_subject_accuracy.png, figures/fig01_within_vs_loso_paired.pdf, figures/fig01_within_vs_loso_paired.png, figures/fig02_zero_shot_cp_methods.pdf, figures/fig02_zero_shot_cp_methods.png, figures/fig03_reliability_diagrams.pdf, figures/fig03_reliability_diagrams.png, figures/fig04_calibration_metrics.pdf, figures/fig04_calibration_metrics.png, figures/fig05_coverage_vs_nominal.pdf, figures/fig05_coverage_vs_nominal.png, figures/fig06_class_conditional_coverage.pdf, figures/fig06_class_conditional_coverage.png, figures/fig07_covariance_weighting.pdf, figures/fig07_covariance_weighting.png, figures/fig08_fewshot_recovery.pdf, figures/fig08_fewshot_recovery.png, figures/fig08b_fewshot_validity_rates.pdf, figures/fig08b_fewshot_validity_rates.png, figures/fig09_temporal_drift.pdf, figures/fig09_temporal_drift.png, figures/fig10_risk_coverage.pdf, figures/fig10_risk_coverage.png, figures/fig11_selective_subject_level.pdf, figures/fig11_selective_subject_level.png, figures/fig12_forest_coverage.pdf, figures/fig12_forest_coverage.png, figures/fig13_per_subject_coverage.pdf, figures/fig13_per_subject_coverage.png, figures/fig14_reliability_vs_accuracy.pdf, figures/fig14_reliability_vs_accuracy.png, paper/key_findings.md, paper/paper_numbers.json, tables/stats_all_tests.csv, tables/table1_matched_baseline.csv, tables/table1_matched_baseline.tex, tables/table1b_matched_baseline_extended.csv, tables/table2a_probability_calibration.csv, tables/table2b_zero_shot_cp.csv, tables/table3_fewshot.csv, tables/table4_selective_classification.csv, tables/table5_bci_illiteracy.csv, tables/table6_gamma_sensitivity.csv, tables/table7_min_n.csv, tables/table8_key_tests.csv

## 8. Last 60 log lines
```
[  9099.7s] INFO     LOSO analysis Cho2017/TS: 36/49  elapsed    38s  eta    14s
[  9113.2s] INFO     LOSO analysis Cho2017/TS: 48/49  elapsed    51s  eta     1s
[  9114.1s] INFO     LOSO analysis Cho2017/TS: 49/49  elapsed    52s  eta     0s
[  9114.1s] INFO  <<< LOSO Cho2017/TS [OK] 6336.1s
[  9114.1s] INFO  <<< DATASET Cho2017 [OK] 8914.4s
[  9114.1s] INFO  >>> collect results + statistics
[  9123.7s] INFO  <<< collect results + statistics [OK] 9.5s
[  9123.7s] INFO  >>> tables
[  9125.8s] INFO  <<< tables [OK] 2.2s
[  9125.8s] INFO  >>> sanity checks
[  9125.8s] INFO  CHECK PASS - BNCI2014_002: within-subject mean coverage >= 0.86 (exchangeable regime)  0.909
[  9125.8s] INFO  CHECK PASS - BNCI2014_002: LOSO mean accuracy > 0.5  0.640
[  9125.8s] INFO  CHECK PASS - BNCI2014_002: no NaN in LOSO key metrics  
[  9125.8s] INFO  CHECK PASS - BNCI2014_002: n=5 gives vacuous sets (cov=1, size=2)  
[  9125.8s] INFO  CHECK PASS - BNCI2014_002: LOSO singleton rule == confidence threshold on real predictions  max mismatch 0.0000
[  9125.9s] INFO  CHECK PASS - BNCI2014_001: within-subject mean coverage >= 0.86 (exchangeable regime)  0.913
[  9125.9s] INFO  CHECK PASS - BNCI2014_001: LOSO mean accuracy > 0.5  0.695
[  9125.9s] INFO  CHECK PASS - BNCI2014_001: no NaN in LOSO key metrics  
[  9125.9s] INFO  CHECK PASS - BNCI2014_001: n=5 gives vacuous sets (cov=1, size=2)  
[  9125.9s] INFO  CHECK PASS - BNCI2014_001: LOSO singleton rule == confidence threshold on real predictions  max mismatch 0.0000
[  9125.9s] INFO  CHECK PASS - Cho2017: within-subject mean coverage >= 0.86 (exchangeable regime)  0.903
[  9125.9s] INFO  CHECK PASS - Cho2017: LOSO mean accuracy > 0.5  0.605
[  9125.9s] INFO  CHECK PASS - Cho2017: no NaN in LOSO key metrics  
[  9125.9s] INFO  CHECK PASS - Cho2017: n=5 gives vacuous sets (cov=1, size=2)  
[  9125.9s] INFO  CHECK PASS - Cho2017: LOSO singleton rule == confidence threshold on real predictions  max mismatch 0.0000
[  9125.9s] INFO  <<< sanity checks [OK] 0.1s
[  9125.9s] INFO  >>> key findings
[  9126.1s] INFO  <<< key findings [OK] 0.2s
[  9126.1s] INFO  >>> figure fig_overview
[  9129.8s] INFO  <<< figure fig_overview [OK] 3.7s
[  9129.8s] INFO  >>> figure fig_paired_slopes
[  9134.6s] INFO  <<< figure fig_paired_slopes [OK] 4.8s
[  9134.6s] INFO  >>> figure fig_methods
[  9139.0s] INFO  <<< figure fig_methods [OK] 4.4s
[  9139.0s] INFO  >>> figure fig_reliability
[  9141.7s] INFO  <<< figure fig_reliability [OK] 2.6s
[  9141.7s] INFO  >>> figure fig_calibration_bars
[  9144.2s] INFO  <<< figure fig_calibration_bars [OK] 2.6s
[  9144.2s] INFO  >>> figure fig_validity
[  9147.0s] INFO  <<< figure fig_validity [OK] 2.7s
[  9147.0s] INFO  >>> figure fig_class_cond
[  9149.0s] INFO  <<< figure fig_class_cond [OK] 2.1s
[  9149.0s] INFO  >>> figure fig_weighting
[  9152.8s] INFO  <<< figure fig_weighting [OK] 3.8s
[  9152.8s] INFO  >>> figure fig_fewshot
[  9157.7s] INFO  <<< figure fig_fewshot [OK] 4.8s
[  9157.7s] INFO  >>> figure fig_fewshot_rates
[  9161.3s] INFO  <<< figure fig_fewshot_rates [OK] 3.7s
[  9161.3s] INFO  >>> figure fig_drift
[  9164.9s] INFO  <<< figure fig_drift [OK] 3.6s
[  9164.9s] INFO  >>> figure fig_risk_coverage
[  9166.7s] INFO  <<< figure fig_risk_coverage [OK] 1.8s
[  9166.7s] INFO  >>> figure fig_selective_subjects
[  9169.5s] INFO  <<< figure fig_selective_subjects [OK] 2.8s
[  9169.5s] INFO  >>> figure fig_forest
[  9171.2s] INFO  <<< figure fig_forest [OK] 1.8s
[  9171.2s] INFO  >>> figure fig_caterpillar
[  9172.7s] INFO  <<< figure fig_caterpillar [OK] 1.4s
[  9172.7s] INFO  >>> figure fig_acc_relations
[  9175.7s] INFO  <<< figure fig_acc_relations [OK] 3.1s
```