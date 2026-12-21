# Uncertainty, Calibration, and Conformal Selective Classification under Cross-Subject Shift in Motor Imagery EEG

<p align="center">
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white" alt="Python"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License: MIT"></a>
  <a href="https://github.com/NeuroTechX/moabb"><img src="https://img.shields.io/badge/Data-MOABB-0A7BBB" alt="MOABB"></a>
  <a href="https://pytorch.org/"><img src="https://img.shields.io/badge/PyTorch-EEGNet-EE4C2C?logo=pytorch&logoColor=white" alt="PyTorch"></a>
  <img src="https://img.shields.io/badge/Uncertainty-Conformal%20Prediction-8A2BE2" alt="Conformal Prediction">
</p>


Code and results for the paper *"Statistical Evaluation of Uncertainty, Probability Calibration, and Conformal Selective Classification under Cross-Subject Distribution Shift in Motor Imagery EEG"*.

This is a leakage-free, subject-level audit of probability calibration, split conformal prediction, density-ratio weighting, conformal risk control (CRC), and selective classification. It covers 72 subjects from 3 public MI-EEG benchmarks and spans linear, Riemannian, and EEGNet pipelines.

> 📄 **Full methodology, results, and discussion:** **[Read the complete paper →](result/paper.pdf)**

## Overview

Cross-subject EEG decoders are usually judged by mean accuracy. This study asks a different question: when a decoder is applied to an unseen user, can its probabilities and conformal prediction sets be trusted for that individual?

We evaluate, under leave-one-subject-out (LOSO):

- Post-hoc calibration (Platt, isotonic, temperature scaling)
- Split conformal prediction and its variants (covariance-weighted, Mondrian, cross-fitted density-ratio weighting)
- Shift diagnostics (domain AUC, effective sample size)
- Feature-space alignment (Euclidean Alignment, Riemannian tangent space)
- Few-shot recalibration of the conformal threshold, with exact Beta-Binomial theory
- Conformal selective classification (singleton abstention, fixed and matched thresholds, unconditional CRC)
- Deep decoders (EEGNet-8,2 and EA-EEGNet, 5 seeds)

The main study uses transparent linear pipelines (CSP, EA-CSP, tangent space with logistic regression) so that results are not confounded by over-parameterized networks. EEGNet is added as a final check.

**Scale:** 72 subjects · 14,712 trials · 3 benchmarks · 5 conformal strategies · 3 feature pipelines · 2 deep decoders.

## Key Findings

1. **Mean coverage hides subject-level failure.** At nominal 90% coverage, mean LOSO coverage stays near 90%, but inter-subject SD grows five- to nine-fold (1.2–1.3 pp within-subject vs. 6.2–12.7 pp under LOSO). Across 72 subjects, 22.2% (16/72) of unseen users are under-covered (< 85%), versus 0% within-subject.
2. **Zero-shot fixes do not help.** Platt, isotonic, and temperature scaling do not significantly improve cross-subject ECE. Mondrian, covariance-weighted, and density-ratio CP do not stabilize coverage (pooled p_holm ≥ 0.171).
3. **Support mismatch explains why.** In raw CSP/TS spaces, target subjects are almost perfectly separable from sources (domain AUC ≈ 0.92) and ESS collapses to 3.4%–10.9% of the source size. EA restores overlap (ESS/n_src = 75.9% for EA-CSP), yet about 21% of users stay under-covered, which points to residual conditional shift P(Y | X).
4. **Few target trials restore validity in expectation.** Recalibrating only the conformal threshold on n = 10 labeled target trials removes seed-averaged under-coverage. Bounding single-run risk below δ = 0.10 or 0.05 needs n ≥ 60 or n ≥ 110 trials.
5. **Conformal abstention is practical.** Singleton abstention lowers pooled selective risk from 37.7% to 28.9% (p_holm < 0.001) at a 34.7% decisive rate, whereas a fixed 0.90 threshold collapses to 1.7%. Unconditional CRC meets its target on average, but 22.2%–37.5% of users still exceed it.
6. **Findings generalize to EEGNet.** Per-subject coverage dispersion persists (SD 5.7–8.2 pp; 11.1%–33.3% under-covered), and EA raises EEGNet accuracy by 5.2–5.9 pp.
7. **Benchmark audit.** In Cho2017 as loaded through MOABB, trials are stored grouped by class, so naive chronological slicing is invalid (see [Known Caveats](#known-caveats)).

## Method

| Pipeline | Description |
|----------|-------------|
| **CSP** | Band-pass 8–30 Hz, 128 Hz, trace-normalized covariances; CSP with 6 filters fitted on training data only |
| **EA-CSP** | Euclidean Alignment of each subject's covariances before CSP |
| **TS** | Riemannian tangent-space features; 24 sensorimotor channels and ≤ 60 training trials per source subject on Cho2017 |
| **EEGNet-8,2 / EA-EEGNet** | End-to-end CNN, hyperparameters locked upfront (80 epochs, AdamW, no early stopping), 5 seeds; BNCI cohorts only |

**Classifier.** Standardized features and L2-regularized logistic regression, with regularization tuned by inner CV on the training set.

**Conformal prediction.** Nonconformity score `s(x, y) = 1 − p̂_y(x)` at α = 0.10, applied to raw (uncalibrated) probabilities. Compared strategies: standard split CP, covariance-weighted CP, Mondrian CP, density-ratio weighted CP (five-fold cross-fitted), and random or chronological few-shot target CP.

**Few-shot theory.** Under exchangeability, coverage given the calibration set follows `Beta(k, n + 1 − k)`. Single-run under-coverage on a finite test set follows a Beta-Binomial distribution, from which the minimum budget `n_min(α, ε, δ)` is derived.

**Selective classification.** A prediction is decisive iff the conformal set is a singleton. Five rules are compared: no abstention, fixed threshold, source-matched threshold, CP-singleton, and unconditional CRC. CRC controls the unconditional false-decisive rate, not the conditional selective risk.

**Validation.** Within-subject (3 × stratified 5-fold) and LOSO with subject-level cross-fitting, plus size-matched LOSO to separate the effect of shift from calibration-set size.

**Statistics.** Subjects are the sampling units. Paired Wilcoxon signed-rank tests with Holm–Bonferroni correction, 95% subject-level cluster-bootstrap CIs (5,000 resamples), and Clopper–Pearson intervals for proportions.

## Datasets

All data are loaded through [MOABB](https://github.com/NeuroTechX/moabb) with balanced classes.

| Dataset | Subjects | Channels | Task | Total trials |
|---------|:--------:|:--------:|------|:------------:|
| BNCI2014-002 | 14 | 15 | Right hand vs. feet | 2,240 |
| BNCI2014-001 | 9 | 22 | Left vs. right hand | 2,592 |
| Cho2017 | 49 | 64 | Left vs. right hand | 9,880 |
| **Total** | **72** | | | **14,712** |

Cho2017 excludes subjects 32, 46, and 49 (corrupted data per MOABB documentation).

## Quick Start

```bash
git clone https://github.com/alitkbbl/EEG-Conformal-Selective.git
cd EEG-Conformal-Selective

conda create -n eeg-conformal python=3.10 -y
conda activate eeg-conformal
pip install -r requirements.txt
```

MOABB downloads the datasets automatically on first run (internet connection and several GB of disk space required).

## Reproducing the Results

| Step | Command | Output |
|------|---------|--------|
| Main experiments (WS, LOSO, calibration, CP variants, few-shot, selective) | `python src/bci_conformal_experiments.py` | Raw experiment outputs |
| Extensions: sections 1–4 (CPU) | `python src/run_extensions_part2.py --section 1,2,3,4` | `claude_ext_results/` |
| Extensions: section 5, EEGNet (GPU) | `python src/run_extensions_part2.py --section 5` | `claude_ext_results/` |
| Paper tables and figures | `python src/make_for_journal.py` | `result/tables/`, `result/figures/` |

A notebook version of the pipeline is available at `src/run.ipynb`.

Useful flags for `run_extensions_part2.py`: `--quick` (4 subjects per dataset, for a smoke test), `--datasets`, `--eegnet-seeds N`, `--report-only` (rebuild the report from cache), `--force` (ignore cache), `--out PATH`. Interrupted runs resume from `cache/`. Run `--help` for the full list.

**Leakage-free design.** CSP filters, tangent-space references, scalers, and hyperparameters are fitted on training data only. Calibrators and conformal quantiles use the calibration split only. LOSO calibration scores come from cross-fitted, out-of-subject models, and the covariance-weighting hyperparameter (γ = 2.0) is fixed a priori. Two steps use *unlabeled* target features (never labels): the per-subject mean covariance in EA and the domain classifier in density-ratio CP.

## Known Caveats

- **Cho2017 trial ordering.** MOABB returns Cho2017 trials grouped by class, not by acquisition time. Chronological few-shot and drift analyses are therefore restricted to BNCI2014-001 and BNCI2014-002. Details: [`NOTE_trial_order_invalid_chrono.md`](result/supplementary/NOTE_trial_order_invalid_chrono.md).
- **Deep learning scope.** EEGNet experiments cover the two BNCI cohorts only; Cho2017 and multi-class MI are future work.
- **Statistical power.** BNCI2014-001 (N = 9) and BNCI2014-002 (N = 14) have wide confidence intervals after correction; the strongest results are on Cho2017 (N = 49).
- **Guarantees.** Covariance-weighted CP is a heuristic without a finite-sample guarantee under shift, density-ratio weights are estimated, and CRC controls risk on average rather than per user.

## License

Released under the [MIT License](LICENSE).

## Contact

**Ali Taghizadeh**, Department of Mathematics and Computer Science, Amirkabir University of Technology (Tehran Polytechnic)
GitHub: [@alitkbbl](https://github.com/alitkbbl) · Email: [alitaghi8305@gmail.com](mailto:alitaghi8305@gmail.com)
