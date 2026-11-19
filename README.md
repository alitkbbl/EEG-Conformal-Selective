<div align="center">

# Statistical Evaluation and Coverage Improvement of Conformal Prediction and Selective Classification under Cross-Subject Distribution Shift in EEG Time Series

*Bachelor's Project · Computer Science · Amirkabir University of Technology*

![Status](https://img.shields.io/badge/status-proposal%20%E2%86%92%20implementation-blue)
![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)

</div>

---

## 📌 Overview

EEG-based brain–computer interface (BCI) models are usually evaluated as if training and test data came from the same distribution. In practice, **every person's brain signal is different**, so a model trained on some people can be wrong *and* overconfident on a new person.

This project studies that problem on binary motor-imagery (MI) tasks and asks:

> **How much do cross-subject shift and within-session temporal drift hurt the reliability of predicted probabilities and conformal prediction sets, and how many labeled trials from the target person are needed to restore it?**

The study is an **empirical benchmark**, not a new-method paper. Research questions are posed as questions rather than pre-set hypotheses, and negative results will be reported as such.

## 🎯 Goals

1. **Matched within-subject vs. LOSO comparison** – Evaluate an L2-regularized Logistic Regression under within-subject CV and Leave-One-Subject-Out (LOSO) with **equal calibration-set sizes**, so the effect of distribution shift is not confounded with the amount of calibration data. (An SVM is reported only as a supplementary accuracy reference.)
2. **Calibration** – Measure probability quality (Brier, Log-Loss, ECE) and test Platt Scaling vs. Isotonic Regression. Calibration and conformal prediction pursue *complementary* goals, so they are reported side by side rather than ranked against each other.
3. **Zero-shot conformal prediction** (no target labels) – Compare:
   - standard Split CP,
   - **Mondrian** (class-conditional) CP,
   - **covariance-similarity-weighted CP** (a heuristic inspired by weighted conformal prediction; no formal guarantee is claimed),
   - a **Euclidean Alignment (EA)** baseline, to test whether re-weighting calibration data adds value beyond aligning the data itself.
4. **Few-shot recovery and temporal drift** – Recompute the conformal threshold with *n* ∈ {5, 10, 20, 40, 80} labeled target trials (30 random seeds) and contrast **random** vs. **chronological** (first-*n*) sampling, with a size-matched source-subsampling control. Note: at α = 0.10, *n* = 5 always yields vacuous full sets and *n* = 10 uses the maximum score, so small budgets are reported as degenerate references.
5. **Selective classification** – Abstain when the prediction set is not a singleton and report risk–coverage curves, **compared against a plain confidence-thresholding baseline** (in the binary setting the two induce the same ranking, so the value of CP lies in threshold selection and coverage stability under shift). Also analyze low-performing ("BCI-illiterate") users.

## 🧪 Method at a Glance

| Component | Choice |
|---|---|
| Preprocessing | 8–30 Hz band-pass, trial covariance matrices |
| Features | CSP log-variance (main); Riemannian tangent space (robustness check) |
| Classifier | L2-regularized Logistic Regression |
| Within-subject protocol | Stratified 5-fold (3 train / 1 cal / 1 test) |
| LOSO protocol | **Subject-level cross-fitting**: for each source subject, fit on the other *N*−2 source subjects and score that subject; pool scores from all *N*−1 source subjects as calibration set |
| Conformal score | *s*(x, y) = 1 − p̂ᵧ(x), α = 0.10 |
| Leakage control | CSP, scaling, model fitting and hyperparameters use training data only |

## 📊 Datasets

All loaded via [MOABB](https://moabb.neurotechx.com/) / [MNE-Python](https://mne.tools/):

| Dataset | Subjects | Channels / rate | Task | Role |
|---|---|---|---|---|
| **BNCI2014-002** | 14 | 15 ch · 512 Hz | Right hand vs. feet | Primary (in-depth analysis) |
| **BNCI2014-001** | 9 | 22 ch · 250 Hz | Left vs. right hand | Replication |
| **Cho2017** | 52 | 64 ch · 512 Hz | Left vs. right hand | Replication |

Up to ~75 subjects in total; the exact number analyzed (after any subject exclusions recommended in the MOABB documentation) will be reported. All three datasets are binary MI, so they test robustness across populations and recording setups, not across different motor tasks.

## 📏 Metrics and Statistics

- **Classification:** Accuracy, macro-F1
- **Calibration:** Brier Score, Log-Loss, ECE, reliability diagrams
- **Conformal validity:** empirical marginal coverage, class-conditional coverage gap, average set size, **per-subject coverage distribution and under-coverage rate** (share of subjects below 1 − α − 0.05)
- **Selective classification:** selective coverage, selective risk, risk–coverage curve, AURC
- **Testing:** subject-level paired Wilcoxon signed-rank tests with Holm correction, plus 95% subject-level bootstrap confidence intervals, reported per dataset

## 📁 Repository Structure

```
.
├── proposal/
│   └── proposal.tex        # Full proposal (Persian, XeLaTeX)
├── paper/
│   └── ieee_format.tex     # IEEE-format paper draft (results to be filled in)
├── src/                    # Experiment code (to be added)
├── requirements.txt        # Python dependencies
├── LICENSE
└── README.md
```

## ⚠️ Scope and Limitations

- This is an **empirical** study: no finite-sample coverage guarantee is claimed for cross-subject deployment. Exchangeability can be violated by inter-subject shift and temporal drift.
- The LOSO conformal procedure uses cross-fitted scores whose fold models differ slightly from the deployed model, and the covariance-weighted variant is a heuristic rather than a density-ratio estimator; both are evaluated purely empirically.
- Within-subject folds are small (~30–40 calibration trials), and LOSO training sets are larger than within-subject ones; the latter makes the estimated degradation conservative.
- Evaluation covers linear CSP and tangent-space pipelines; deep models (e.g., EEGNet) and online conformal updates (Adaptive Conformal Inference) are future work.
- Per-subject test sets are small (~100–200 trials), so per-subject coverage is noisy; results are summarized at the subject level with confidence intervals.

## 🗺️ Roadmap

- [x] Project proposal and paper draft
- [ ] Data loading and preprocessing (band-pass, CSP, covariances)
- [ ] Within-subject and LOSO baselines with cross-fitted calibration (Logistic Regression; SVM supplementary)
- [ ] Probability calibration (Platt, Isotonic)
- [ ] Zero-shot conformal: standard, Mondrian, covariance-weighted, EA baseline
- [ ] Few-shot conformal: random vs. chronological, size-matched control
- [ ] Selective classification and risk–coverage analysis (with confidence-threshold baseline)
- [ ] Robustness check: tangent-space features; replication on BNCI2014-001 and Cho2017
- [ ] Final report and paper

## 📚 Key References

1. Angelopoulos, A. N., & Bates, S. (2023). *Conformal Prediction: A Gentle Introduction.* Foundations and Trends in Machine Learning, 16(4), 494–591.
2. Shafer, G., & Vovk, V. (2008). *A Tutorial on Conformal Prediction.* JMLR, 9, 371–421.
3. Guo, C., Pleiss, G., Sun, Y., & Weinberger, K. Q. (2017). *On Calibration of Modern Neural Networks.* ICML, 1321–1330.
4. Barber, R. F., Candès, E. J., Ramdas, A., & Tibshirani, R. J. (2023). *Conformal Prediction Beyond Exchangeability.* Annals of Statistics, 51(2), 816–845.
5. Tibshirani, R. J., Barber, R. F., Candès, E. J., & Ramdas, A. (2019). *Conformal Prediction under Covariate Shift.* NeurIPS, 32.
6. Vovk, V., Gammerman, A., & Shafer, G. (2005). *Algorithmic Learning in a Random World.* Springer.
7. Vovk, V. (2015). *Cross-Conformal Predictors.* Annals of Mathematics and Artificial Intelligence, 74(1–2), 9–28.
8. He, H., & Wu, D. (2020). *Transfer Learning for Brain–Computer Interfaces: A Euclidean Space Data Alignment Approach.* IEEE TBME, 67(2), 399–410.
9. Barachant, A., Bonnet, S., Congedo, M., & Jutten, C. (2013). *Classification of Covariance Matrices Using a Riemannian-Based Kernel for BCI Applications.* Neurocomputing, 112, 172–178.
10. Jayaram, V., & Barachant, A. (2018). *MOABB: Trustworthy Algorithm Benchmarking for BCIs.* Journal of Neural Engineering, 15(6), 066011.

The full reference list is in the proposal and paper draft.

## 👤 Author

**Ali Taghizadeh**
B.Sc. Computer Science, Amirkabir University of Technology · Aban 1405 (Nov 2026)

## 📄 License

Released under the [MIT License](LICENSE).