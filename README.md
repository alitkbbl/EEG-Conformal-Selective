<div align="center">

# Statistical Evaluation of Uncertainty, Probability Calibration, and Conformal Selective Classification under Cross-Subject Distribution Shift in Motor Imagery EEG

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![MOABB](https://img.shields.io/badge/Data-MOABB-0A7BBB)](https://github.com/NeuroTechX/moabb)
[![MNE](https://img.shields.io/badge/MNE--Python-EEG-5B8DB8)](https://mne.tools/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-EEGNet-EE4C2C?logo=pytorch&logoColor=white)](https://pytorch.org/)
[![SciPy](https://img.shields.io/badge/SciPy-Wilcoxon%20%7C%20Bootstrap-8CAAE6?logo=scipy&logoColor=white)](https://scipy.org/)
[![Conformal Prediction](https://img.shields.io/badge/Uncertainty-Conformal%20Prediction%20%7C%20CRC-8A2BE2)](#conformal-prediction-strategies)
[![Calibration](https://img.shields.io/badge/Calibration-Platt%20%7C%20Isotonic%20%7C%20Temperature-2E8B57)](#classifier-and-post-hoc-calibration)
[![Features](https://img.shields.io/badge/Models-CSP%20%7C%20EA%20%7C%20Tangent%20Space%20%7C%20EEGNet-C0392B)](#feature-pipelines-and-models)
[![Statistics](https://img.shields.io/badge/Stats-Paired%20Wilcoxon%20%2B%20Holm-34495E)](#-metrics-and-statistical-testing)

**A leakage-free, subject-level audit of probability calibration, split conformal prediction, density-ratio weighting, conformal risk control, and selective classification across 72 subjects and 3 public MI-EEG benchmarks, from linear and Riemannian pipelines to EEGNet.**

[Paper (PDF)](result/papar.pdf) · [Proposal](proposal/Proposal_University.pdf) · [Results](#-results) · [Quick Start](#-quick-start)

</div>

---

## 📑 Table of Contents

- [Overview](#-overview)
- [Key Findings](#-key-findings)
- [Research Questions](#-research-questions)
- [Method](#-method)
  - [Feature Pipelines and Models](#feature-pipelines-and-models)
  - [Classifier and Post-Hoc Calibration](#classifier-and-post-hoc-calibration)
  - [Conformal Prediction Strategies](#conformal-prediction-strategies)
  - [Few-Shot Theory](#few-shot-theory)
  - [Selective Classification and CRC](#selective-classification-and-crc)
- [Datasets](#-datasets)
- [Validation Protocols](#-validation-protocols)
- [Metrics and Statistical Testing](#-metrics-and-statistical-testing)
- [Results](#-results)
- [Quick Start](#-quick-start)
- [Reproducing the Results](#-reproducing-the-results)
- [Known Caveats](#-known-caveats)
- [License](#-license)
- [Contact](#-contact)

---

## 🔍 Overview

Brain–computer interfaces (BCIs) based on EEG motor imagery (MI) suffer from strong **inter-subject distribution shift**. Cross-subject studies using Leave-One-Subject-Out (LOSO) evaluation mostly report *mean accuracy*, and rarely ask whether predicted probabilities are well calibrated or whether finite-sample uncertainty sets stay reliable for **each individual user**.

This repository contains the code, results, and paper for a systematic, leakage-free evaluation of:

- **Post-hoc probability calibration** (Platt scaling, isotonic regression, temperature scaling)
- **Split conformal prediction (CP)** and its variants (covariance-weighted, Mondrian/class-conditional, and five-fold cross-fitted Tibshirani density-ratio weighting)
- **Shift diagnostics** (out-of-fold domain AUC and Effective Sample Size)
- **Geometric feature-space alignment** (Euclidean Alignment and Riemannian tangent space)
- **Few-shot target recalibration** (random and chronological), with exact Beta-Binomial theory and a minimum target budget `n_min`
- **Conformal selective classification** (singleton abstention, fixed thresholding, source-matched thresholding, and unconditional Conformal Risk Control)
- **Deep-learning generalization** (five-seed EEGNet-8,2 and EA-EEGNet)

The main study uses transparent linear pipelines (CSP + L2-regularized logistic regression, EA-CSP, and Riemannian tangent space) so that the statistical behavior of calibration and conformal prediction is not confounded by over-parameterized networks. EEGNet is then added as a final check that the findings are not an artifact of linear decoders.

**Scale of the study:** 72 independent subjects · 14,712 trials · 3 public benchmarks · 5 conformal strategies · 3 feature pipelines · 2 deep decoders (5 seeds each).

---

## 🎯 Key Findings

1. **Mean coverage hides subject-level failure.** At nominal 90% coverage (α = 0.10), mean LOSO coverage stays close to 90%, but inter-subject coverage SD grows **five- to nine-fold** (from 1.2–1.3 pp within-subject to 6.2–12.7 pp under LOSO). Pooled across 72 subjects, **22.2% (16/72)** of unseen users are under-covered (< 85%), versus **0%** within-subject. The breakdown persists across thresholds (80%–88%) and nominal levels (α ∈ {0.05, 0.10, 0.20}).

2. **Zero-shot fixes do not help.** Platt scaling, isotonic regression, and temperature scaling do not significantly improve cross-subject ECE. Mondrian CP, heuristic covariance weighting, and cross-fitted density-ratio weighting do not stabilize coverage (p_holm ≥ 0.171 pooled). Density-ratio weighting even *worsens* coverage deviation on TS (p_holm = 0.003).

3. **Why they fail: support mismatch.** In raw CSP/TS spaces, target subjects are almost perfectly separable from the sources (domain AUC ≈ 0.92), and ESS collapses to **3.4%–10.9%** of the source size. EA restores overlap (ESS/n_src = **75.9%** for EA-CSP), yet ~21% of users stay under-covered, which points to residual conditional shift P(Y | X).

4. **Alignment helps, in a dataset-dependent way.** On the largest cohort (Cho2017, N = 49), EA and TS significantly reduce coverage deviation (p_holm = 0.012 and 0.005). EA also cuts the class-conditional coverage gap from **17.9% to 7.4%** and raises accuracy from 60.5% to 66.0%.

5. **A handful of target trials restores validity in expectation.** Recalibrating only the conformal threshold on **n = 10** labeled target trials (classifier frozen) eliminates seed-averaged subject under-coverage (0%). Single-run risk follows the exact Beta-Binomial theory (within 0.0–1.7 pp), and bounding it below δ = 0.10 or 0.05 needs **n ≥ 60** or **n ≥ 110** target trials. EA + few-shot yields significantly smaller sets at every budget (p_holm < 0.001 pooled).

6. **Conformal abstention is practical.** Singleton abstention lowers pooled LOSO selective risk from **37.7% to 28.9%** (p_holm < 0.001) at a **34.7%** decisive rate, while a fixed threshold (max p̂ ≥ 0.90) collapses to **1.7%**. Unconditional CRC hits its target false-decisive rate on average (4.9% / 10.0% / 14.6%), but **22.2%–37.5%** of users still exceed it.

7. **The findings generalize to deep decoders.** With EEGNet-8,2 and EA-EEGNet (5 seeds, BNCI cohorts), per-subject coverage dispersion persists (SD 5.7–8.2 pp; 11.1%–33.3% under-covered). EA significantly raises EEGNet accuracy (+5.2 to +5.9 pp, p_holm ≤ 0.023), and temperature scaling gives no significant cross-subject gain.

8. **Benchmark audit.** In Cho2017 as loaded through MOABB, trials are stored grouped by class (100% of subjects are single-class in the first 10–80 trials), so naive chronological slicing is invalid. Chronological analyses are therefore restricted to BNCI2014-001 and BNCI2014-002, where no significant group-level drift is found (p ≥ 0.395).

---

## ❓ Research Questions

| # | Question |
|---|----------|
| RQ1 | How much does moving from within-subject to LOSO degrade calibration and per-subject conformal coverage when calibration-set sizes are matched? |
| RQ2 | Do post-hoc calibrators (Platt, isotonic, temperature scaling) transfer reliably across subjects? |
| RQ3 | Is the instability caused by the *threshold* (weighted / Mondrian / density-ratio CP) or by *feature-space bias* (EA / TS alignment)? Do ESS and domain-AUC diagnostics explain it? |
| RQ4 | How many labeled target trials restore conformal validity without retraining, and does intra-session drift matter? |
| RQ5 | Does conformal singleton abstention beat fixed confidence thresholding, and does unconditional CRC control risk per user? |
| RQ6 | Do these findings persist in end-to-end deep decoders (EEGNet-8,2, EA-EEGNet)? |

---

## 🧪 Method

### Feature Pipelines and Models

The three linear/Riemannian pipelines share the same downstream classifier. EEGNet is trained end-to-end.

| Pipeline | Description |
|----------|-------------|
| **CSP** (primary) | Trial covariances (band-pass 8–30 Hz, resampled to 128 Hz, trace-normalized, ridge-regularized). CSP with M = 6 filters fitted strictly on training data; normalized log-variance features. |
| **EA-CSP** | Euclidean Alignment (He and Wu): each subject's covariances are whitened by that subject's mean covariance before CSP, classification, and CP. |
| **TS** | Riemannian tangent-space projection at a reference SPD matrix fitted on training data only. On 64-channel Cho2017, 24 sensorimotor channels are used and training trials are capped at 60 per source subject. |
| **EEGNet-8,2 / EA-EEGNet** | EEGNet (F₁ = 8, D = 2, F₂ = 16, temporal kernel 64, dropout 0.5) on preprocessed raw epochs, with and without per-subject raw-epoch EA. Hyperparameters locked upfront (80 epochs, AdamW, cosine schedule, batch size 64, no early stopping), averaged over 5 seeds (42–46) per subject. BNCI cohorts only. |

### Classifier and Post-Hoc Calibration

- **Classifier:** standardized features → L2-regularized logistic regression. The regularization strength is tuned by inner cross-validation strictly inside the training set.
- **Post-hoc calibrators:** Platt scaling and isotonic regression, fitted only on the calibration split. For EEGNet, scalar **temperature scaling** is fitted on cross-fitted source out-of-fold logits.
- **Conformal input:** split CP is applied to the *raw* probabilities, not the post-calibrated ones, to avoid data reuse. Since temperature scaling is strictly monotone, it leaves binary CP sets 100% identical (verified across all 230 fits).

### Conformal Prediction Strategies

At α = 0.10 with nonconformity score `s(x, y) = 1 - p̂_y(x)`, the following strategies are compared:

| Strategy | Idea | Formal guarantee under shift |
|----------|------|------------------------------|
| **Standard split CP** | Pooled source calibration scores, finite-sample quantile | Only under exchangeability |
| **Covariance-weighted CP** | Source trials weighted by Riemannian distance of their subject prototype to the unlabeled target prototype (γ = 2.0) | None (empirical heuristic) |
| **Mondrian (class-conditional) CP** | Separate quantile per class | Class-conditional, only under exchangeability |
| **Density-ratio weighted CP (Tibshirani)** | Five-fold cross-fitted domain classifier gives weights w = p̂(D=1\|z) / (1 − p̂(D=1\|z)), clipped at the 99th percentile; evaluated in `csp_raw`, `csp_ea`, `ts_raw`, `ts_ea` | Covariate shift only; weights are estimated |
| **Random few-shot target CP** | n ∈ {10, 20, 40, 80, 120, 160} class-stratified labeled target trials recalibrate the threshold (30 seeds), with size-matched source controls | Marginal, on the target distribution |
| **Chronological few-shot target CP** | First n trials in acquisition order recalibrate the threshold (BNCI only) | Marginal, sensitive to drift |

As shift diagnostics (not formal proofs), the study records out-of-fold domain AUC and `ESS = (Σw)² / Σw²`.

> 💡 **Transductive steps:** two steps use *unlabeled* target features, never labels: the per-subject mean covariance in EA, and the domain classifier in density-ratio weighted CP.

### Few-Shot Theory

Under exchangeability, the conditional coverage given the calibration set follows `Beta(k, n + 1 − k)` with `k = ceil((n+1)(1−α))`. For a finite test set of m trials, the exact single-run under-coverage probability follows a **Beta-Binomial** distribution. The study validates this against empirical runs and derives the stable minimum budget `n_min(α, ε = 0.05, δ)` that bounds `P(Cov < 1 − α − ε) ≤ δ`.

### Selective Classification and CRC

A prediction is *decisive* if and only if the conformal set is a singleton. Otherwise the system abstains. In the binary case, singleton acceptance is mathematically equivalent to thresholding `max p̂` (0 mismatches across all 216 subject–pipeline pairs), so the trial ranking, risk–coverage curve, and AURC coincide with confidence thresholding. Five rules are compared: no abstention, fixed threshold (≥ 0.90), source-matched threshold, CP-singleton, and **unconditional Conformal Risk Control (CRC)** for r ∈ {0.05, 0.10, 0.15}.

> 💡 CRC controls the *unconditional* false-decisive rate `E[1(decisive ∧ error)]` under pooled-source exchangeability, not the conditional selective risk `P(error | decisive)`. The practical benefit of CP is a **calibrated operating point** instead of an arbitrary fixed threshold.

---

## 📊 Datasets

All data are loaded through [MOABB](https://github.com/NeuroTechX/moabb). Class balance is exactly 50/50 per subject.

| Dataset | Subjects (N) | Channels | Task | Trials / subject | Total trials |
|---------|:-----------:|:--------:|------|:----------------:|:------------:|
| **BNCI2014-002** | 14 | 15 | Right hand vs. feet | 160 | 2,240 |
| **BNCI2014-001** | 9 | 22 | Left hand vs. right hand | 288 (2 sessions pooled) | 2,592 |
| **Cho2017** | 49 | 64 | Left hand vs. right hand | 200–240 | 9,880 |
| **Total** | **72** | | | | **14,712** |

Cho2017 excludes subjects 32, 46, and 49 (corrupted data per benchmark documentation). EEGNet experiments run on the two BNCI cohorts only.

---

## ✅ Validation Protocols

- **Within-Subject (WS):** 3 repeats of stratified 5-fold CV per subject (3 folds train, 1 fold calibration, 1 fold test).
- **LOSO with subject-level cross-fitting:** each source subject's nonconformity scores come from a model fitted on the remaining N − 2 source subjects (in the spirit of cross-conformal prediction). The pooled scores form the calibration set, and the deployed model is fitted on all N − 1 source subjects. For EEGNet, out-of-fold source logits use K = 4 subject-level folds.
- **Size-matched LOSO:** the LOSO calibration set is class-stratified subsampled to the WS calibration size over 100 repeated draws, which isolates the effect of distribution shift from calibration-set size.

---

## 📐 Metrics and Statistical Testing

**Metrics:** accuracy, ECE (10 equal-width bins), Brier score, log-loss, marginal coverage, absolute coverage deviation `|Cov − 0.90|`, class-conditional coverage gap, average set size, subject-level and single-run under-coverage rate (coverage < 85%), ESS and domain AUC, decisive rate, unconditional false-decisive rate, conditional selective risk, and AURC.

**Statistics:** subjects are the independent sampling units, and repeated seeds or draws are averaged per subject before any test. Pairwise comparisons use two-sided paired Wilcoxon signed-rank tests with Holm–Bonferroni correction within pre-defined families, plus 95% subject-level cluster-bootstrap confidence intervals (5,000 resamples) and exact Clopper–Pearson intervals for under-coverage proportions.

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
| **Pooled (72)** | Within-Subject | n/a | n/a | 90.6 ± 1.3 | 1.52 | **0** (0/72) |
| | LOSO (full cal.) | n/a | n/a | 90.0 ± 11.5 | 1.65 | **22.2** (16/72) |

### Zero-Shot Conformal Variants vs. Geometric Alignment (Cho2017, full-calibration LOSO)

| Method | Acc. (%) | \|Cov − 0.90\| (pp) | Class gap (%) | Set size | Under-cov. (%) | p (Holm) vs. Std |
|--------|:--------:|:-------------------:|:-------------:|:--------:|:--------------:|:----------------:|
| Standard CP | 60.5 | 8.7 | 17.9 | 1.69 | 20 | n/a |
| Covariance-weighted CP | 60.5 | 8.7 | 18.2 | 1.68 | 22 | 0.771 |
| Mondrian CP | 60.5 | 8.5 | 17.9 | 1.68 | 22 | 0.173 |
| Density-ratio weighted CP (CSP) | 60.5 | 8.1 | n/a | 1.66 | 24 | 0.672 |
| EA + Standard CP | 66.0 | 5.2 | 7.4 | 1.59 | 20 | **0.012** |
| EA + Density-ratio weighted CP | 66.0 | 4.7 | n/a | 1.58 | 18 | 0.672 (vs. EA + Std) |
| TS + Standard CP | 60.6 | 5.1 | 13.7 | 1.65 | 14 | **0.005** |

### Shift Diagnostics (pooled, 72 subjects)

| Feature space | ESS / n_src | OOF domain AUC |
|---------------|:-----------:|:--------------:|
| `csp_raw` | 0.109 | 0.916 |
| `csp_ea` | 0.759 | 0.614 |
| `ts_raw` | 0.034 | 0.915 |
| `ts_ea` | 0.355 | 0.732 |

### Few-Shot Recalibration (CSP, random target calibration)

| n | Mean coverage (%) | Single-run under-cov. (%) | Source-control single-run (%) | Subj. under-cov. (seed-avg, %) |
|:-:|:-----------------:|:-------------------------:|:-----------------------------:|:------------------------------:|
| 10 | 90.8–92.2 | 15.6–21.0 | 20.4–24.5 | 0 |
| 80 | 90.1–90.8 | 9.5–11.9 | 21.1–25.5 | 0 |

**Minimum target budget** `n_min` (ε = 0.05, m → ∞) at α = 0.10: **60** trials for δ = 0.10 and **110** trials for δ = 0.05.

### Selective Classification and CRC (full-calibration LOSO)

| Dataset | No abstention risk (%) | CP singleton risk (%) | CP decisive rate (%) | Threshold (≥ 0.90) decisive rate (%) |
|---------|:----------------------:|:---------------------:|:--------------------:|:------------------------------------:|
| BNCI2014-002 | 36.0 | 23.3 | 37.2 | 2.8 |
| BNCI2014-001 | 30.5 | 23.5 | 50.7 | 7.3 |
| Cho2017 | 39.5 | 31.6 | 31.0 | 0.3 |
| **Pooled** | 37.7 | 28.9 | 34.7 | 1.7 |

| CRC target r | Pooled decisive (%) | Pooled false-decisive rate (%) | Subjects above r (%) |
|:------------:|:-------------------:|:------------------------------:|:--------------------:|
| 0.05 | 18.2 | 4.9 | 22.2 |
| 0.10 | 34.6 | 10.0 | 36.1 |
| 0.15 | 47.8 | 14.6 | 37.5 |

### Deep Decoders (LOSO, α = 0.10, 5 seeds)

| Dataset (N) | Model | Acc. (%) | ECE (%) | Cov. (%) | \|Cov − 90\| (pp) | Set size | Under-cov. (%) |
|-------------|-------|:--------:|:-------:|:--------:|:-----------------:|:--------:|:--------------:|
| BNCI2014-002 (14) | CSP-LR | 64.0 | 15.2 | 90.2 ± 12.7 | 11.0 | 1.63 | 28.6 |
| | EA-CSP-LR | 70.8 | 14.9 | 89.2 ± 17.0 | 11.8 | 1.54 | 21.4 |
| | EEGNet-8,2 | 71.6 | 9.5 | 91.3 ± 8.2 | 7.2 | 1.47 | 14.3 |
| | EA-EEGNet | **77.6** | **8.0** | 91.1 ± 5.7 | **5.2** | **1.33** | 21.4 |
| BNCI2014-001 (9) | CSP-LR | 69.5 | 8.9 | 90.1 ± 7.0 | 5.4 | 1.49 | 22.2 |
| | EA-CSP-LR | 74.1 | 9.8 | 90.8 ± 6.7 | 6.0 | 1.44 | 22.2 |
| | EEGNet-8,2 | 69.3 | 10.5 | 90.1 ± 8.0 | 6.4 | 1.48 | 11.1 |
| | EA-EEGNet | **74.5** | **7.9** | 90.8 ± 6.0 | **5.2** | **1.39** | 33.3 |

Source temperature scaling (T = 1.40–2.06) changes neither coverage nor set size and gives no significant ECE or log-loss gain (p_holm ≥ 0.518).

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

### 5. Run the extension experiments

```bash
python src/run_extensions_part2.py --quick           # small test: 4 subjects per dataset
python src/run_extensions_part2.py --section 1,2,3,4 # CPU sections
python src/run_extensions_part2.py --section 5       # EEGNet (GPU)
```

> 🖥️ **Colab:** upload the script and prefix commands with `!`. Section 5 needs a GPU runtime (Runtime → Change runtime type → GPU). Results are written to Google Drive by default.

---

## 🔁 Reproducing the Results

| Step | Command | Output |
|------|---------|--------|
| Run the main experiments (WS, LOSO, calibration, CP variants, few-shot, selective) | `python src/bci_conformal_experiments.py` | Raw experiment outputs |
| Run the extensions (sections 1–4 on CPU, section 5 EEGNet on GPU) | `python src/run_extensions_part2.py` | `claude_ext_results/` |
| Build paper-ready tables and figures | `python src/make_for_journal.py` | `result/tables/`, `result/figures/` |
| Interactive run | open `src/run.ipynb` in Jupyter | Same pipeline in notebook form |

Every number in the paper is listed in [`result/paper_numbers_clean.md`](result/paper_numbers_clean.md), and build details are in [`result/BUILD_REPORT.md`](result/BUILD_REPORT.md).

### Extension script options

`run_extensions_part2.py` saves everything in one folder (`claude_ext_results`):

| Path | Content |
|------|---------|
| `extension_results_report.md` | The final report |
| `figures/` | PNG and PDF figures |
| `cache/` | Saved results; if a run stops, the same command resumes where it stopped |
| `logs/` | Run logs |

| Option | What it does |
|--------|--------------|
| `--quick` | Small version (4 subjects per dataset), saved in `claude_ext_results_quick` |
| `--section 1,2,3,4` / `--section 5` | Run only the listed sections (sections 1–4: CPU, section 5: EEGNet on GPU) |
| `--eegnet-seeds N` | Number of EEGNet seeds for section 5 (default 5: seeds 42–46) |
| `--datasets BNCI2014_002,Cho2017` | Run only these datasets |
| `--report-only` | Rebuild the report from the cache without recomputing |
| `--out PATH` | Choose the output folder |
| `--force` | Ignore the cache and recompute |
| `--no-drive` | Do not mount Google Drive |
| `--allow-cpu` | Run section 5 without a GPU (very slow) |

To reuse old section 5 results, copy your old `cache/sec5/*.pkl` files into `claude_ext_results/cache/sec5/`, then run `--section 5` or `--report-only`. The saved results are used instead of retraining.

### Leakage-free design

- CSP filters, tangent-space reference, scalers, and classifier hyperparameters are fitted **only** on training data.
- Calibrators and conformal quantiles are fitted **only** on the calibration split.
- LOSO calibration scores come from cross-fitted, out-of-subject models, and domain-classifier weights are out-of-fold (0 self-weighted points).
- EEGNet hyperparameters are locked upfront, with no early stopping or target-based validation.
- The covariance-weighting hyperparameter (γ = 2.0) is fixed a priori, with no test-set tuning.

---

## 🚧 Known Caveats

- **Cho2017 trial ordering.** MOABB returns Cho2017 trials grouped by class rather than by acquisition time. Chronological few-shot and drift analyses are therefore run only on BNCI2014-001 and BNCI2014-002. See [`NOTE_trial_order_invalid_chrono.md`](result/supplementary/NOTE_trial_order_invalid_chrono.md).
- **Chronological departures.** Although no group-level drift is significant (p ≥ 0.395), localized departures from exchangeability appear at n = 10 on BNCI2014-001 and n = 120 on BNCI2014-002.
- **Deep learning scope.** EEGNet experiments are limited to BNCI2014-001 and BNCI2014-002 due to computational budget. Cho2017 and multi-class MI are future work.
- **Statistical power.** BNCI2014-001 (N = 9) and BNCI2014-002 (N = 14) have wide confidence intervals after multiplicity correction. The strongest significance results are on Cho2017 (N = 49).
- **Covariance-weighted CP** is an empirical heuristic with no formal finite-sample guarantee under distribution shift, and density-ratio weights are estimated, not known.
- **CRC scope.** CRC controls the unconditional false-decisive rate on average, not per user and not the conditional selective risk.

---

## 📜 License

This project is released under the [MIT License](LICENSE).

---

## 📬 Contact

**Ali Taghizadeh** (first author)
Department of Mathematics and Computer Science, Amirkabir University of Technology (Tehran Polytechnic), Tehran, Iran

- GitHub: [@alitkbbl](https://github.com/alitkbbl)
- Email: [alitaghi8305@gmail.com](mailto:alitaghi8305@gmail.com)
