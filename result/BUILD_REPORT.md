# BUILD REPORT (send me this file if anything looks wrong)

- source: /content/drive/MyDrive/bci_cp_results
- datasets: ['BNCI2014_002', 'BNCI2014_001', 'Cho2017']

## Built files
- figures/fig1_ws_vs_loso.pdf
- figures/fig1_ws_vs_loso.png
- figures/fig2_zeroshot_comparison.pdf
- figures/fig2_zeroshot_comparison.png
- figures/fig3_fewshot_recovery.pdf
- figures/fig3_fewshot_recovery.png
- figures/fig4_temporal_drift.pdf
- figures/fig4_temporal_drift.png
- figures/fig5_selective_risk_coverage.pdf
- figures/fig5_selective_risk_coverage.png
- paper_numbers_clean.md
- tables/table1_matched_baseline.csv
- tables/table1_matched_baseline.tex
- tables/table2_zeroshot_unified.csv
- tables/table2_zeroshot_unified.tex
- tables/table3_calibration_compact.csv
- tables/table3_calibration_compact.tex
- tables/table4_fewshot_compact.csv
- tables/table4_fewshot_compact.tex
- tables/table5_selective_compact.csv
- tables/table5_selective_compact.tex

## Log
[INFO] source : /content/drive/MyDrive/bci_cp_results
[INFO] output : /content/drive/MyDrive/for_journal
[INFO] datasets found: ['BNCI2014_002', 'BNCI2014_001', 'Cho2017']; subjects: BNCI2014_002=14, BNCI2014_001=9, Cho2017=49
[INFO] BNCI2014_002: share of subjects whose first 10 trials are single-class = 0 %
[INFO] BNCI2014_001: share of subjects whose first 10 trials are single-class = 0 %
[INFO] Cho2017: share of subjects whose first 10 trials are single-class = 100 %
[INFO] datasets with invalid chronological order: ['Cho2017']
[INFO] fig1 done
[INFO] fig2 done
[INFO] fig3 done
[INFO] fig4 done
[INFO] fig5 done
[INFO] table1 done
[INFO] table2 done
[INFO] table3 done
[INFO] table4 done
[INFO] table5 done
[INFO] CLAIM OK : BNCI2014-002: mean coverage stays within ±3 pp of 90 % under size-matched LOSO  [91.1 %]
[INFO] CLAIM OK : BNCI2014-002: under-coverage rate jumps by ≥10 pp from WS to size-matched LOSO  [0 % → 29 %]
[INFO] CLAIM OK : BNCI2014-002: size-matched LOSO under-coverage rate lies in 20–29 %  [29 %]
[INFO] CLAIM OK : BNCI2014-002: covariance weighting does not change coverage deviation materially (|Δdev|<1 pp and Holm p>0.05)  [Δdev=+0.31 pp, p_holm=1.000]
[WARN] CLAIM NOT SUPPORTED: BNCI2014-002: EA + Standard reduces coverage deviation vs Standard (Holm p<0.05)  [Δdev=+0.76 pp, under-cov 29→21 %, p_holm=1.000]
[WARN] CLAIM NOT SUPPORTED: BNCI2014-002: TS + Standard reduces coverage deviation vs Standard (Holm p<0.05)  [Δdev=+0.67 pp, under-cov 29→14 %, p_holm=1.000]
[INFO] CLAIM OK : BNCI2014-002: random few-shot restores mean coverage ≥ 0.90 already at n = 10  [90.8 %]
[INFO] CLAIM OK : BNCI2014-002: chronological few-shot is still worse than random at n = 80 (lower coverage or ≥10 pp more under-covered SINGLE RUNS; descriptive only - see Holm p-values)  [chrono 87.4 % cov / 28.6 % runs under-covered vs random 90.2 % / 9.5 % (per-run)]
[INFO] CLAIM OK : BNCI2014-001: mean coverage stays within ±3 pp of 90 % under size-matched LOSO  [91.9 %]
[INFO] CLAIM OK : BNCI2014-001: under-coverage rate jumps by ≥10 pp from WS to size-matched LOSO  [0 % → 11 %]
[WARN] CLAIM NOT SUPPORTED: BNCI2014-001: size-matched LOSO under-coverage rate lies in 20–29 %  [11 %]
[INFO] CLAIM OK : BNCI2014-001: covariance weighting does not change coverage deviation materially (|Δdev|<1 pp and Holm p>0.05)  [Δdev=+0.15 pp, p_holm=1.000]
[WARN] CLAIM NOT SUPPORTED: BNCI2014-001: EA + Standard reduces coverage deviation vs Standard (Holm p<0.05)  [Δdev=+0.54 pp, under-cov 22→22 %, p_holm=1.000]
[WARN] CLAIM NOT SUPPORTED: BNCI2014-001: TS + Standard reduces coverage deviation vs Standard (Holm p<0.05)  [Δdev=+1.94 pp, under-cov 22→11 %, p_holm=1.000]
[INFO] CLAIM OK : BNCI2014-001: random few-shot restores mean coverage ≥ 0.90 already at n = 10  [92.2 %]
[INFO] CLAIM OK : BNCI2014-001: chronological few-shot is still worse than random at n = 80 (lower coverage or ≥10 pp more under-covered SINGLE RUNS; descriptive only - see Holm p-values)  [chrono 89.7 % cov / 22.2 % runs under-covered vs random 90.1 % / 11.9 % (per-run)]
[INFO] CLAIM OK : Cho2017: mean coverage stays within ±3 pp of 90 % under size-matched LOSO  [90.2 %]
[INFO] CLAIM OK : Cho2017: under-coverage rate jumps by ≥10 pp from WS to size-matched LOSO  [0 % → 20 %]
[INFO] CLAIM OK : Cho2017: size-matched LOSO under-coverage rate lies in 20–29 %  [20 %]
[INFO] CLAIM OK : Cho2017: covariance weighting does not change coverage deviation materially (|Δdev|<1 pp and Holm p>0.05)  [Δdev=+0.08 pp, p_holm=0.771]
[INFO] CLAIM OK : Cho2017: EA + Standard reduces coverage deviation vs Standard (Holm p<0.05)  [Δdev=-3.50 pp, under-cov 20→20 %, p_holm=0.012]
[INFO] CLAIM OK : Cho2017: TS + Standard reduces coverage deviation vs Standard (Holm p<0.05)  [Δdev=-3.61 pp, under-cov 20→14 %, p_holm=0.005]
[INFO] CLAIM OK : Cho2017: random few-shot restores mean coverage ≥ 0.90 already at n = 10  [91.4 %]
[INFO] paper_numbers_clean.md done
[INFO] supplementary: 63 files copied
[INFO] LaTeX ASCII check table1_matched_baseline.tex: OK
[INFO] LaTeX ASCII check table2_zeroshot_unified.tex: OK
[INFO] LaTeX ASCII check table3_calibration_compact.tex: OK
[INFO] LaTeX ASCII check table4_fewshot_compact.tex: OK
[INFO] LaTeX ASCII check table5_selective_compact.tex: OK