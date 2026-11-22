<div align="center">

# Statistical Evaluation of Uncertainty, Probability Calibration, and Conformal Selective Classification under Cross-Subject Distribution Shift in Motor Imagery EEG

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![MOABB](https://img.shields.io/badge/Data-MOABB-0A7BBB)](https://github.com/NeuroTechX/moabb)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
[![MNE](https://img.shields.io/badge/MNE--Python-EEG-5B8DB8)](https://mne.tools/)
[![Conformal Prediction](https://img.shields.io/badge/Uncertainty-Conformal%20Prediction-8A2BE2)](#conformal-prediction-strategies)
[![Paper](https://img.shields.io/badge/Paper-IEEEtran%20(LaTeX)-B31B1B)](result/papar.pdf)
[![Status](https://img.shields.io/badge/Status-Preprint%20v1-orange)](#-citation)
[![Reproducible](https://img.shields.io/badge/Reproducible-Yes-brightgreen)](#-reproducing-the-results)

**A leakage-free, subject-level audit of probability calibration, split conformal prediction, and selective classification across 72 subjects and 3 public MI-EEG benchmarks.**

[Paper (PDF)](result/papar.pdf) · [Proposal](proposal/Proposal_University.pdf) · [Results](#-results) · [Quick Start](#-quick-start) · [Citation](#-citation)

</div>

---

## 📑 Table of Contents

- [Overview](#-overview)
- [Key Findings](#-key-findings)
- [Research Questions](#-research-questions)
- [Method](#-method)
  - [Feature Pipelines](#feature-pipelines)
  - [Classifier and Post-Hoc Calibration](#classifier-and-post-hoc-calibration)
  - [Conformal Prediction Strategies](#conformal-prediction-strategies)
  - [Selective Classification](#selective-classification)
- [Datasets](#-datasets)
- [Validation Protocols](#-validation-protocols)
- [Metrics and Statistical Testing](#-metrics-and-statistical-testing)
- [Results](#-results)
- [Repository Structure](#-repository-structure)
- [Quick Start](#-quick-start)
- [Reproducing the Results](#-reproducing-the-results)
- [Known Caveats](#-known-caveats)
- [Limitations and Future Work](#-limitations-and-future-work)
- [Citation](#-citation)
- [License](#-license)
- [Contact](#-contact)

---

## 🔍 Overview

Brain–computer interfaces (BCIs) based on EEG motor imagery (MI) suffer from strong **inter-subject distribution shift**. Cross-subject studies using Leave-One-Subject-Out (LOSO) evaluation mostly report *mean accuracy*, and rarely ask whether predicted probabilities are well calibrated or whether finite-sample uncertainty sets stay reliable for **each individual user**.

This repository contains the code, results, and paper for a systematic, leakage-free evaluation of:

- **Post-hoc probability calibration** (Platt scaling, isotonic regression)
- **Split conformal prediction (CP)** and its variants (covariance-weighted, Mondrian/class-conditional)
- **Geometric feature-space alignment** (Euclidean Alignment and Riemannian tangent space)
- **Few-shot target recalibration** (random and chronological)
- **Conformal selective classification** (singleton abstention vs. fixed confidence thresholding)

The study uses transparent linear pipelines (CSP + L2-regularized logistic regression, EA-CSP, and Riemannian tangent space) so that the statistical behavior of calibration and conformal prediction is not confounded by over-parameterized neural networks.

**Scale of the study:** 72 independent subjects · 14,712 trials · 3 public benchmarks · 5 conformal strategies · 3 feature pipelines.

---

## 🎯 Key Findings

1. **Mean coverage hides subject-level failure.** At nominal 90% coverage (α = 0.10), mean LOSO coverage stays close to 90% (90.2%–91.9%), but inter-subject coverage SD grows **five- to nine-fold** (from 1.2–1.3 pp within-subject to 6.2–11.1 pp under size-matched LOSO). **11%–29%** of unseen subjects are severely under-covered (< 85%), compared with **0%** within-subject.

2. **Threshold-level fixes do not help.** Platt scaling and isotonic regression do not significantly improve cross-subject ECE (p_holm ≥ 0.223). Neither covariance-similarity weighting nor Mondrian CP reduces coverage deviation relative to standard split CP (p_holm ≥ 0.173).

3. **Geometric alignment helps, in a dataset-dependent way.** On the largest cohort (Cho2017, N = 49), EA and TS significantly reduce coverage deviation (p_holm = 0.012 and 0.005). EA also cuts the class-conditional coverage gap from **17.9% to 7.4%** and raises accuracy from 60.5% to 66.0%.

4. **A handful of target trials restores validity.** Recalibrating only the conformal threshold on as few as **n = 10** labeled target trials (classifier frozen) eliminates seed-averaged subject under-coverage (0%). Single-run under-coverage shrinks as n grows (about 15.6%–21.0% at n = 10 down to 9.5%–11.9% at n = 80).

5. **No significant within-session drift.** Chronological early-session calibration on the trial-order-valid cohorts shows no significant difference from random sampling (p_holm ≥ 0.111) and no group-level drift (p ≥ 0.395).

6. **Conformal abstention is practical.** Singleton abstention lowers LOSO selective risk by **20%–35%** while keeping **31.0%–50.7%** of trials decisive. A fixed threshold (max p̂ ≥ 0.90) collapses to **0.3%–7.3%** decisive rate.

7. **Benchmark audit.** In Cho2017 as loaded through MOABB, trials are stored grouped by class, so naive chronological slicing is invalid. Chronological analyses are therefore restricted to BNCI2014-001 and BNCI2014-002.

---

## ❓ Research Questions

| # | Question |
|---|----------|
| RQ1 | How much does moving from within-subject to LOSO degrade calibration and per-subject conformal coverage when calibration-set sizes are matched? |
| RQ2 | Do post-hoc calibrators (Platt, isotonic) transfer reliably across subjects? |
| RQ3 | Is the instability caused by the *threshold* (weighted / Mondrian CP) or by *feature-space bias* (EA / TS alignment)? |
| RQ4 | How many labeled target trials restore conformal validity without retraining, and does intra-session drift matter? |
| RQ5 | Does conformal singleton abstention beat fixed confidence thresholding for selective classification? |

---

## 🧪 Method

### Feature Pipelines

All pipelines share the same downstream classifier.

| Pipeline | Description |
|----------|-------------|
| **CSP** (primary) | Trial covariances (band-pass 8–30 Hz, resampled to 128 Hz, trace-normalized, ridge-regularized). CSP with M = 6 filters fitted strictly on training data; normalized log-variance features. |
| **EA-CSP** | Euclidean Alignment (He and Wu): each subject's covariances are whitened by that subject's mean covariance before CSP, classification, and CP. |
| **TS** | Riemannian tangent-space projection at a reference SPD matrix fitted on training data only. On 64-channel Cho2017, 24 sensorimotor channels are used and training trials are capped at 60 per source subject. |

### Classifier and Post-Hoc Calibration

- **Classifier:** standardized features → L2-regularized logistic regression. The regularization strength is tuned by inner cross-validation strictly inside the training set.
- **Post-hoc calibrators:** Platt scaling and isotonic regression, fitted only on the calibration split and evaluated on the test split.
- **Conformal input:** split CP is applied to the *raw* probabilities, not the post-calibrated ones, to avoid data reuse.

### Conformal Prediction Strategies

At α = 0.10 with nonconformity score `s(x, y) = 1 - p̂_y(x)`, five strategies are compared:

| Strategy | Idea | Formal guarantee under shift |
|----------|------|------------------------------|
| **Standard split CP** | Pooled source calibration scores, finite-sample quantile | Only under exchangeability |
| **Covariance-weighted CP** | Source trials weighted by Riemannian distance of their subject prototype to the unlabeled target prototype | None (empirical heuristic) |
| **Mondrian (class-conditional) CP** | Separate quantile per class | Class-conditional, only under exchangeability |
| **Random few-shot target CP** | n ∈ {10, 20, 40, 80} class-stratified labeled target trials recalibrate the threshold (30 seeds), with size-matched source controls | Marginal, on the target distribution |
| **Chronological few-shot target CP** | First n trials in acquisition order recalibrate the threshold | Marginal, sensitive to drift |

> 💡 **Note on n = 5:** at α = 0.10, `k = ceil((n+1)(1-α)) = 6 > 5`, so prediction sets are vacuous (100% coverage, set size 2.00). It is excluded from the main comparisons.

### Selective Classification

A prediction is *decisive* if and only if the conformal set is a singleton. Otherwise the system abstains. In the binary case, singleton acceptance is mathematically equivalent to thresholding `max p̂`, so the trial ranking, risk–coverage curve, and AURC coincide with confidence thresholding. The practical benefit of CP is a **calibrated operating point** instead of an arbitrary fixed threshold.

---

## 📊 Datasets

All data are loaded through [MOABB](https://github.com/NeuroTechX/moabb). Class balance is exactly 50/50 per subject.

| Dataset | Subjects (N) | Channels | Task | Trials / subject | Total trials |
|---------|:-----------:|:--------:|------|:----------------:|:------------:|
| **BNCI2014-002** | 14 | 15 | Right hand vs. feet | 160 | 2,240 |
| **BNCI2014-001** | 9 | 22 | Left hand vs. right hand | 288 (2 sessions pooled) | 2,592 |
| **Cho2017** | 49 | 64 | Left hand vs. right hand | 200–240 | 9,880 |
| **Total** | **72** | | | | **14,712** |

Cho2017 excludes subjects 32, 46, and 49 (corrupted data per benchmark documentation).

---

## ✅ Validation Protocols

- **Within-Subject (WS):** 3 repeats of stratified 5-fold CV per subject (3 folds train, 1 fold calibration, 1 fold test).
- **LOSO with subject-level cross-fitting:** each source subject's nonconformity scores come from a model fitted on the remaining N − 2 source subjects (in the spirit of cross-conformal prediction). The pooled scores form the calibration set, and the deployed model is fitted on all N − 1 source subjects.
- **Size-matched LOSO:** the LOSO calibration set is class-stratified subsampled to the WS calibration size over 100 repeated draws, which isolates the effect of distribution shift from calibration-set size.

---

## 📐 Metrics and Statistical Testing

**Metrics:** accuracy, ECE (10 equal-width bins), Brier score, log-loss, marginal coverage, absolute coverage deviation `|Cov − 0.90|`, class-conditional coverage gap, average set size, subject-level and single-run under-coverage rate (coverage < 85%), decisive rate, selective risk, and AURC.

**Statistics:** subjects are the independent sampling units. Pairwise comparisons use two-sided paired Wilcoxon signed-rank tests with Holm–Bonferroni correction within pre-defined families, plus 95% subject-level cluster-bootstrap confidence intervals (5,000 resamples).

---

## 📈 Results

### Within-Subject vs. LOSO (CSP, α = 0.10)

| Dataset (N) | Protocol | Acc. (%) | ECE | Cov. (%) | Set size | Under-cov. (%) |
|-------------|----------|:--------:|:---:|:--------:|:--------:|:--------------:|
| BNCI2014-002 (14) | Within-Subject | 77.7 | 0.067 | 90.9 ± 1.2 | 1.34 | 0 |
| | LOSO (size-matched) | 64.0 | 0.152 | 91.1 ± 11.1 | 1.67 | 29 |
| BNCI2014-001 (9) | Within-Subject | 77.7 | 0.063 | 91.3 ± 1.3 | 1.34 | 0 |
| | LOSO (size-matched) | 69.5 | 0.089 | 91.9 ± 6.2 | 1.55 | 11 |
| Cho2017 (49) | Within-Subject | 63.5 | 0.155 | 90.3 ± 1.3 | 1.61 | 0 |
| | LOSO (size-matched) | 60.5 | 0.109 | 90.2 ± 11.0 | 1.70 | 20 |

### Zero-Shot Conformal Variants vs. Geometric Alignment (Cho2017, full-calibration LOSO)

| Method | Acc. (%) | \|Cov − 0.90\| (pp) | Class gap (%) | Set size | Under-cov. (%) | p (Holm) vs. Std |
|--------|:--------:|:-------------------:|:-------------:|:--------:|:--------------:|:----------------:|
| Standard CP | 60.5 | 8.7 | 17.9 | 1.69 | 20 | n/a |
| Covariance-weighted CP | 60.5 | 8.7 | 18.2 | 1.68 | 22 | 0.771 |
| Mondrian CP | 60.5 | 8.5 | 17.9 | 1.68 | 22 | 0.173 |
| EA + Standard CP | 66.0 | 5.2 | 7.4 | 1.59 | 20 | **0.012** |
| TS + Standard CP | 60.6 | 5.1 | 13.7 | 1.65 | 14 | **0.005** |

### Selective Classification (full-calibration LOSO)

| Dataset | No abstention risk (%) | CP singleton risk (%) | CP decisive rate (%) | Threshold (≥ 0.90) decisive rate (%) |
|---------|:----------------------:|:---------------------:|:--------------------:|:------------------------------------:|
| BNCI2014-002 | 36.0 | 23.3 | 37.2 | 2.8 |
| BNCI2014-001 | 30.5 | 23.5 | 50.7 | 7.3 |
| Cho2017 | 39.5 | 31.6 | 31.0 | 0.3 |

### Figures

| | |
|---|---|
| ![Fig 1](result/figures/fig1_ws_vs_loso.png) | ![Fig 2](result/figures/fig2_zeroshot_comparison.png) |
| **Fig. 1.** Within-subject vs. LOSO coverage | **Fig. 2.** Zero-shot conformal strategies vs. alignment |
| ![Fig 3](result/figures/fig3_fewshot_recovery.png) | ![Fig 5](result/figures/fig5_selective_risk_coverage.png) |
| **Fig. 3.** Few-shot target recalibration | **Fig. 5.** Selective risk–coverage |

<p align="center">
  <img src="result/figures/fig4_temporal_drift.png" width="55%" alt="Temporal drift"/><br/>
  <b>Fig. 4.</b> Within-session temporal stability on trial-order-valid cohorts
</p>

All full tables (CSV and LaTeX) are in [`result/tables/`](result/tables/). Additional analyses are in [`result/supplementary/`](result/supplementary/).

---

## 📁 Repository Structure

```text
.
├── proposal/
│   ├── Proposal_University.pdf        # Bachelor project proposal (Persian)
│   └── Proposal_University.tex        # XeLaTeX source
├── result/
│   ├── figures/                       # Paper figures (PDF + PNG), fig1 to fig5
│   ├── tables/                        # Paper tables (CSV + LaTeX), table1 to table5
│   ├── supplementary/                 # Extra data, figures, tables, original summaries
│   │   ├── NOTE_degenerate_n5.md      # Why n = 5 is vacuous at alpha = 0.10
│   │   └── NOTE_trial_order_invalid_chrono.md  # Cho2017 class-ordering artifact
│   ├── BUILD_REPORT.md                # Build / run report
│   ├── paper_numbers_clean.md         # Clean list of every number used in the paper
│   ├── papar.tex                      # Paper source (IEEEtran)
│   └── papar.pdf                      # Compiled paper
├── src/
│   ├── bci_conformal_experiments.py   # Main experiment pipeline
│   ├── make_for_journal.py            # Builds paper-ready tables and figures
│   └── run.ipynb                      # Notebook runner
├── .gitignore
├── LICENSE                            # MIT
├── README.md
└── requirements.txt
```

---

## 🚀 Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/alitkbbl/EEG-Conformal-Selective.git
cd EEG-Conformal-Selective
```

### 2. Create an environment

Using `conda`:

```bash
conda create -n eeg-conformal python=3.10 -y
conda activate eeg-conformal
```

Or using `venv`:

```bash
python -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the main experiment

```bash
python src/bci_conformal_experiments.py
```

> 📥 **First run:** MOABB downloads the three datasets automatically (BNCI2014-001, BNCI2014-002, Cho2017). This needs an internet connection and several GB of disk space, and may take a while.

---

## 🔁 Reproducing the Results

| Step | Command | Output |
|------|---------|--------|
| Run all experiments (WS, LOSO, calibration, CP variants, few-shot, selective) | `python src/bci_conformal_experiments.py` | Raw experiment outputs |
| Build paper-ready tables and figures | `python src/make_for_journal.py` | `result/tables/`, `result/figures/` |
| Interactive run | open `src/run.ipynb` in Jupyter | Same pipeline in notebook form |

Every number in the paper is listed in [`result/paper_numbers_clean.md`](result/paper_numbers_clean.md), and build details are in [`result/BUILD_REPORT.md`](result/BUILD_REPORT.md).

Design choices that keep the evaluation **leakage-free**:

- CSP filters, tangent-space reference, scalers, and classifier hyperparameters are fitted **only** on training data.
- Calibrators and conformal quantiles are fitted **only** on the calibration split.
- LOSO calibration scores come from cross-fitted, out-of-subject models.
- The covariance-weighting hyperparameter (γ = 2.0) is fixed a priori, with no test-set tuning.

---


## 🚧 Known Caveats

- **Cho2017 trial ordering.** MOABB returns Cho2017 trials grouped by class rather than by acquisition time (100% of subjects are single-class in the first 10–80 trials). Chronological few-shot and drift analyses are therefore run only on BNCI2014-001 and BNCI2014-002. See [`NOTE_trial_order_invalid_chrono.md`](result/supplementary/NOTE_trial_order_invalid_chrono.md).
- **n = 5 is excluded.** At α = 0.10 it gives vacuous prediction sets. See [`NOTE_degenerate_n5.md`](result/supplementary/NOTE_degenerate_n5.md).
- **Statistical power.** BNCI2014-001 (N = 9) and BNCI2014-002 (N = 14) have limited power after multiplicity correction. The strongest significance results are on Cho2017 (N = 49).
- **Covariance-weighted CP** is an empirical heuristic with no formal finite-sample guarantee under distribution shift.

---

## 🔭 Limitations and Future Work

- Extend the audit to end-to-end deep architectures (e.g., EEGNet, transformers).
- Evaluate online **Adaptive Conformal Inference** on multi-session datasets with verified chronological timestamps.
- Explore principled density-ratio estimation for weighted conformal prediction on the nonconformity scores.
- Extend to multi-class MI paradigms and additional BCI datasets.

---

## 📚 Citation

This work is currently a first-version preprint and has not been submitted to a journal. If you use this code or findings, please cite:

```bibtex
@misc{taghizadeh2026conformalmi,
  author       = {Taghizadeh, Ali},
  title        = {Statistical Evaluation of Uncertainty, Probability Calibration, and Conformal Selective Classification under Cross-Subject Distribution Shift in Motor Imagery {EEG}},
  year         = {2026},
  howpublished = {\url{https://github.com/alitkbbl/EEG-Conformal-Selective}},
  note         = {Preprint, version 1}
}
```

---

## 📜 License

This project is released under the [MIT License](LICENSE).

---

## 📬 Contact

**Ali Taghizadeh**
Department of Mathematics and Computer Science, Amirkabir University of Technology (Tehran Polytechnic), Tehran, Iran

- GitHub: [@alitkbbl](https://github.com/alitkbbl)
- Email: [alitaghi8305@gmail.com](mailto:alitaghi8305@gmail.com)

