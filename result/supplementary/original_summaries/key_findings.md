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
- Standard: coverage 90.0%, class gap 17.9%, set size 1.69, under-coverage 20% of subjects.
- Mondrian: coverage 89.7%, class gap 17.9%, set size 1.68, under-coverage 22% of subjects.
- Cov-weighted: coverage 89.7%, class gap 18.2%, set size 1.68, under-coverage 22% of subjects.
- EA+Standard: coverage 90.1%, class gap 7.4%, set size 1.59, under-coverage 20% of subjects.
- TS+Standard: coverage 89.8%, class gap 13.7%, set size 1.65, under-coverage 14% of subjects.
- |coverage−0.90| vs Standard: Mondrian p=0.259, Cov-weighted p=0.771, EA p=0.004; class-gap: Mondrian p=0.575.

**D. Few-shot recovery (CSP)**
- random: n=5: 100.0% (size 2.00); n=10: 91.4% (size 1.68); n=20: 90.9% (size 1.65); n=40: 90.4% (size 1.64); n=80: 90.1% (size 1.63)
- chrono: n=5: 100.0% (size 2.00); n=10: 78.3% (size 1.40); n=20: 76.3% (size 1.36); n=40: 77.9% (size 1.42); n=80: 74.8% (size 1.41)
- src_ctrl_random: n=5: 100.0% (size 2.00); n=10: 91.2% (size 1.74); n=20: 90.5% (size 1.72); n=40: 90.2% (size 1.70); n=80: 90.1% (size 1.70)
- minimum n (≥10) with mean coverage ≥ 0.90 [random]: 10; with ≤10% under-covered subjects: 10
- minimum n (≥10) with mean coverage ≥ 0.90 [chrono]: not reached within the tested budgets; with ≤10% under-covered subjects: not reached within the tested budgets
- chrono − random coverage at n=20: p=n/a; random vs source-control |dev| p=n/a
- chrono − random coverage at n=40: p=n/a; random vs source-control |dev| p=n/a

**E. Selective classification (LOSO, CSP)**
- Error without abstention 39.5% → selective risk 31.6% (relative reduction 20%) at decisive rate 31.0% (p=<0.001).
- Plain confidence threshold (max p ≥ 0.90): decisive 0.3%, risk 32.4%. AURC 32.1% (oracle 10.1%).

- Spearman(WS accuracy, abstention rate) = -0.04 (p=0.792); 37 subject(s) below 70% WS accuracy.

## Draft sentence for the Abstract (edit freely)

on BNCI2014-002 the empirical coverage fell from 90.9% (within-subject) to 91.1% (size-matched LOSO) at a nominal 90%, with 29% of held-out subjects under-covered; on BNCI2014-001 the empirical coverage fell from 91.3% (within-subject) to 91.9% (size-matched LOSO) at a nominal 90%, with 22% of held-out subjects under-covered; on Cho2017 the empirical coverage fell from 90.3% (within-subject) to 90.2% (size-matched LOSO) at a nominal 90%, with 20% of held-out subjects under-covered.