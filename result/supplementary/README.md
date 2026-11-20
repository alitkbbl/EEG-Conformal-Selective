# Supplementary material index

Everything produced by the full run is kept here; nothing was deleted.

| folder | file | content |
|---|---|---|
| tables | stats_all_tests.csv | ALL paired tests with CIs, raw and Holm p-values and family labels |
| tables | table1_matched_baseline.csv |  |
| tables | table1_matched_baseline.tex |  |
| tables | table1b_matched_baseline_extended.csv | Extended Table 1 (F1, Brier, log-loss, class gap, Platt/isotonic ECE, Mondrian coverage) |
| tables | table1b_matched_baseline_extended.tex | Extended Table 1 (F1, Brier, log-loss, class gap, Platt/isotonic ECE, Mondrian coverage) |
| tables | table2a_probability_calibration.csv | Full calibration table (mean ± SD) for WS and LOSO |
| tables | table2a_probability_calibration.tex | Full calibration table (mean ± SD) for WS and LOSO |
| tables | table2b_zero_shot_cp.csv | Original zero-shot CP table incl. TS+Mondrian and TS+Cov-weighted rows |
| tables | table2b_zero_shot_cp.tex | Original zero-shot CP table incl. TS+Mondrian and TS+Cov-weighted rows |
| tables | table3_fewshot.csv | FULL few-shot table including the degenerate n = 5 rows and all four strategies |
| tables | table3_fewshot.tex | FULL few-shot table including the degenerate n = 5 rows and all four strategies |
| tables | table4_selective_classification.csv | Selective classification incl. WS protocol and Mondrian/Cov-weighted rules |
| tables | table4_selective_classification.tex | Selective classification incl. WS protocol and Mondrian/Cov-weighted rules |
| tables | table5_bci_illiteracy.csv | BCI-illiteracy analysis (low vs high performers, Spearman correlations) |
| tables | table5_bci_illiteracy.tex | BCI-illiteracy analysis (low vs high performers, Spearman correlations) |
| tables | table6_gamma_sensitivity.csv | Sensitivity of covariance-weighted CP to the bandwidth gamma0 |
| tables | table6_gamma_sensitivity.tex | Sensitivity of covariance-weighted CP to the bandwidth gamma0 |
| tables | table7_min_n.csv | Minimum n to restore coverage (two definitions) |
| tables | table8_key_tests.csv | Key Wilcoxon tests (Holm-adjusted) |
| tables | table8_key_tests.tex | Key Wilcoxon tests (Holm-adjusted) |
| figures | fig00_subject_accuracy.pdf | Per-subject WS vs LOSO accuracy |
| figures | fig00_subject_accuracy.png | Per-subject WS vs LOSO accuracy |
| figures | fig01_within_vs_loso_paired.pdf | Original 3-row paired slope figure (coverage, accuracy, ECE) |
| figures | fig01_within_vs_loso_paired.png | Original 3-row paired slope figure (coverage, accuracy, ECE) |
| figures | fig02_zero_shot_cp_methods.pdf | Original zero-shot figure (incl. set size) |
| figures | fig02_zero_shot_cp_methods.png | Original zero-shot figure (incl. set size) |
| figures | fig03_reliability_diagrams.pdf | Reliability diagrams (raw / Platt / isotonic) |
| figures | fig03_reliability_diagrams.png | Reliability diagrams (raw / Platt / isotonic) |
| figures | fig04_calibration_metrics.pdf | Calibration metric bars |
| figures | fig04_calibration_metrics.png | Calibration metric bars |
| figures | fig05_coverage_vs_nominal.pdf | Empirical vs nominal coverage over alpha |
| figures | fig05_coverage_vs_nominal.png | Empirical vs nominal coverage over alpha |
| figures | fig06_class_conditional_coverage.pdf | Class-conditional coverage scatter (Standard vs Mondrian) |
| figures | fig06_class_conditional_coverage.png | Class-conditional coverage scatter (Standard vs Mondrian) |
| figures | fig07_covariance_weighting.pdf | Distance matrices, gamma sensitivity, effective sample size |
| figures | fig07_covariance_weighting.png | Distance matrices, gamma sensitivity, effective sample size |
| figures | fig08_fewshot_recovery.pdf | Original few-shot boxplots INCLUDING n = 5 |
| figures | fig08_fewshot_recovery.png | Original few-shot boxplots INCLUDING n = 5 |
| figures | fig08b_fewshot_validity_rates.pdf | Runs/subjects meeting nominal coverage vs n |
| figures | fig08b_fewshot_validity_rates.png | Runs/subjects meeting nominal coverage vs n |
| figures | fig09_temporal_drift.pdf | Original drift figure (+ chrono − random difference) |
| figures | fig09_temporal_drift.png | Original drift figure (+ chrono − random difference) |
| figures | fig10_risk_coverage.pdf | Per-dataset risk-coverage with operating points |
| figures | fig10_risk_coverage.png | Per-dataset risk-coverage with operating points |
| figures | fig11_selective_subject_level.pdf | Subject-level selective analysis (BCI illiteracy) |
| figures | fig11_selective_subject_level.png | Subject-level selective analysis (BCI illiteracy) |
| figures | fig12_forest_coverage.pdf | Forest plot of coverage across methods |
| figures | fig12_forest_coverage.png | Forest plot of coverage across methods |
| figures | fig13_per_subject_coverage.pdf | Per-subject coverage with Wilson CIs |
| figures | fig13_per_subject_coverage.png | Per-subject coverage with Wilson CIs |
| figures | fig14_reliability_vs_accuracy.pdf | Coverage / set size / ECE vs accuracy |
| figures | fig14_reliability_vs_accuracy.png | Coverage / set size / ECE vs accuracy |
| data | alpha_sweep.csv | alpha sweep per subject |
| data | fewshot_per_run.csv | every (subject, strategy, n, seed) run |
| data | fewshot_per_subject.csv | seed-averaged few-shot results per subject |
| data | gamma_sweep.csv | gamma sweep per subject |
| data | per_subject_results.csv | One row per (dataset, pipeline, protocol, subject) with all metrics |
| data | selective_per_subject.csv | abstention diagnostics per subject |
| data | subject_info.csv | trial counts per subject |
| data | temporal_drift.csv | block-wise drift per subject |
| original_summaries | key_findings.md |  |
| original_summaries | paper_numbers.json |  |
| original_summaries | FEEDBACK_send_me.md | run log, checks, config of the full run |

## Notes

- **WARNING:** `NOTE_trial_order_invalid_chrono.md` lists files whose chronological rows are invalid.
- `NOTE_degenerate_n5.md` explains why n = 5 is excluded from the main text.
- **SVM:** no SVM output exists in the full run (the pipeline only fitted L2 logistic regression), so there is no SVM table here. If an SVM accuracy reference is wanted it must be added to the main experiment script and re-run.