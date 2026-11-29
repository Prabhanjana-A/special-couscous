# PMA-MTJ Process-Variation Yield & Sensitivity Analysis

Monte Carlo study propagating wafer-level process variation (lithography/etch critical-dimension variation, MgO and free-layer deposition non-uniformity, and TMR variation) into device-level yield for a PMA-MTJ MRAM bit cell.

Builds on the device physics from Ohileshwari M. S. et al., "4T2M RAM and PMA MTJ MRAM as a memory element," IITCEE 2025, IEEE. DOI: 10.1109/IITCEE64140.2025.10915441.

## Project files

- `mtj_montecarlo.py` — Monte Carlo model (20,000 samples)
- `summary.md` — numerical yield and sensitivity summary
- `PMA_MTJ_Process_Variation_Report.md` — project report
- `mtj_mc_results.csv` — generated per-sample data (created when the script runs)
- `figs/` — distribution, sensitivity, and yield-versus-spec plots (created when the script runs)

## Modelled process variations

| Parameter | Process source | 1σ variation |
|---|---|---:|
| MTJ diameter (D) | Lithography / etch critical-dimension control | 2% |
| MgO barrier thickness (t_ox) | ALD / sputter deposition uniformity | 3% |
| Free-layer thickness (t_FL) | Deposition uniformity | 3% |
| TMR baseline | Variation stated in the source paper | 1% |

## Key results

For N = 20,000 samples:

| Metric | Result |
|---|---:|
| Retention yield (Δ ≥ 40) | 95.75% |
| Sense-margin yield (≥ 30%) | 100.00% |
| Overall yield | 95.75% |

Sense margin is dominated by TMR variation, whereas retention / thermal stability is dominated by MTJ diameter and free-layer thickness.

## Reproduce the analysis

Requirements: Python 3, NumPy, pandas, and Matplotlib.

```bash
pip install numpy pandas matplotlib
python mtj_montecarlo.py
```

The script regenerates `mtj_mc_results.csv`, `summary.md`, and three plots under `figs/`.

## Assumptions and limitations

Nominal dimensions and process spreads are representative study assumptions. In particular, K_u, RA0, and the RA-versus-oxide-thickness slope are literature-representative values, not values extracted from the original Cadence / Verilog-A model. Therefore, the reported yields are illustrative model results, not validated manufacturing-yield predictions. See the [project report](PMA_MTJ_Process_Variation_Report.md) for methodology, results, and next steps.

## Reference

Ohileshwari M. S. et al., "4T2M RAM and PMA MTJ MRAM as a memory element," 2025 International Conference on Intelligent and Innovative Technologies in Computing, Electrical and Electronics (IITCEE), IEEE. DOI: 10.1109/IITCEE64140.2025.10915441.

## Author

Prabhanjana Ananthamurthy — MSc Micro and Nano Systems, TU Chemnitz.
