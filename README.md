<div align="center">

# Statistical Evaluation of Uncertainty and Selective Classification under Cross-Subject Distribution Shift in EEG Time Series

*Bachelor's Project Proposal · Computer Science · Amirkabir University of Technology*

![Status](https://img.shields.io/badge/status-proposal-blue)
![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)
![LaTeX](https://img.shields.io/badge/proposal-XeLaTeX-008080?logo=latex&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)

</div>

---

## 📌 Overview

EEG-based brain–computer interface models are usually evaluated as if training and test data came from the same distribution. In practice, **every person's brain signal is different**, so a model trained on some people can be wrong *and* overconfident on a new person.

This project studies that problem on a binary motor-imagery task and asks:

> **How much does cross-subject shift hurt the reliability of predicted probabilities and conformal prediction sets, and can a handful of labeled trials from the target person fix it?**

## 🎯 Goals

1. **Generalization** – Compare an L2-regularized Logistic Regression with an SVM under Leave-One-Subject-Out (LOSO) evaluation.
2. **Calibration** – Measure probability quality (Brier, Log-Loss, ECE) and test Platt Scaling vs. Isotonic Regression.
3. **Conformal prediction** – Compare coverage and set size of Split Conformal Prediction in two settings:
   - **Zero-shot**: threshold calibrated on other subjects only
   - **Few-shot**: threshold calibrated with ~20 labeled trials from the target subject
4. **Selective classification** – Abstain when the prediction set is ambiguous; report the risk–coverage trade-off.

## 🧪 Method at a Glance

```mermaid
flowchart LR
    A[EEG signals] --> B[Band-pass 8-30 Hz]
    B --> C[CSP features]
    C --> D[Logistic Regression / SVM]
    D --> E[Calibration<br/>Platt / Isotonic]
    D --> F[Split Conformal<br/>Zero-shot vs Few-shot]
    F --> G[Selective prediction<br/>accept / abstain]
```

**Evaluation protocol (LOSO, 14 folds).** In each fold:

| Split | Subjects | Used for |
|---|---|---|
| `D_train` | 11 | Fitting CSP and the model |
| `D_cal` | 2 | Calibrators and conformal threshold |
| `D_test` | 1 (held out) | Final evaluation only |

CSP is fitted **only** on training data to avoid information leakage.

## 📊 Dataset

| | |
|---|---|
| **Name** | BNCI2014-002 (loaded via [MOABB](https://moabb.neurotechx.com/) / [MNE-Python](https://mne.tools/)) |
| **Subjects** | 14 |
| **Channels / rate** | 15 EEG channels · 512 Hz |
| **Task** | Motor imagery: right hand vs. feet |
| **Trials** | ~160 per subject |

## 📏 Metrics

- **Classification:** Accuracy, F1-score
- **Calibration:** Brier Score, Log-Loss, ECE, reliability diagrams
- **Conformal / selective:** empirical coverage, average set size, selective coverage, selective risk, risk–coverage curve

## 📁 Repository Structure

```
.
├── proposal/
│   └── proposal.tex     # Full proposal (Persian, XeLaTeX)
├── src/                 # Experiment code (to be added)
├── requirements.txt     # Python dependencies
├── LICENSE
└── README.md
```

## 🚀 Getting Started

**Install dependencies**

```bash
git clone https://github.com/<your-username>/eeg-conformal-selective.git
cd eeg-conformal-selective
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

**Build the proposal PDF**

The proposal is written in Persian and needs **XeLaTeX** plus the fonts *XB Niloofar* and *Times New Roman*.

```bash
cd proposal
xelatex proposal.tex
xelatex proposal.tex   # run twice for the table of contents
```

## ⚠️ Scope and Limitations

- Only 14 subjects: results are reported as **preliminary empirical evidence**, not claims about all EEG users.
- Conformal guarantees assume exchangeability, which cross-subject shift and temporal drift can violate, so coverage is **reported empirically**, not guaranteed.
- A 20-trial calibration set gives unstable, conservative thresholds; this is discussed in the analysis.
- A second dataset is an optional extension, not a requirement.

## 🗺️ Roadmap

- [x] Project proposal
- [ ] Data loading and preprocessing (band-pass + CSP)
- [ ] LOSO baselines (Logistic Regression, SVM)
- [ ] Probability calibration (Platt, Isotonic)
- [ ] Split Conformal: zero-shot vs. few-shot
- [ ] Selective classification and risk–coverage analysis
- [ ] Final report

## 📚 Key References

1. Angelopoulos, A. N., & Bates, S. (2023). *Conformal Prediction: A Gentle Introduction.* Foundations and Trends in Machine Learning, 16(4), 494–591.
2. Guo, C., Pleiss, G., Sun, Y., & Weinberger, K. Q. (2017). *On Calibration of Modern Neural Networks.* ICML, 1321–1330.
3. Shafer, G., & Vovk, V. (2008). *A Tutorial on Conformal Prediction.* JMLR, 9, 371–421.

## 👤 Author

**Ali Taghizadeh** (علی تقی‌زاده)
B.Sc. Computer Science, Amirkabir University of Technology · Aban 1405 (Nov 2026)

## 📄 License

Released under the [MIT License](LICENSE).
