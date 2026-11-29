# Process-Variation-Aware Yield & Sensitivity Analysis of a PMA-MTJ MRAM Bit Cell

**Author:** Prabhanjana Ananthamurthy  
**Programme:** MSc Micro and Nano Systems, TU Chemnitz

## 1. Motivation

The design and simulation work in “4T2M RAM and PMA MTJ MRAM as a memory element” (Ohileshwari et al., IITCEE 2025) established a 1T1MTJ Verilog-A/Cadence model and characterized read/write behaviour of PMA-MTJ MRAM. The source paper discusses a stated ±1% variation in tunnel magnetoresistance (TMR) arising from oxide-layer and free-layer thickness fluctuation. This project extends that device-level work by propagating wafer-level process variations statistically into device metrics and yield estimates.

The modelling approach is relevant to semiconductor process and device co-design: fabrication variations are mapped to MTJ electrical behaviour, thermal stability, and estimated retention.

## 2. Method

### 2.1 Device model

Each Monte Carlo sample represents one fabricated MTJ bit cell. The model varies:

- **MTJ diameter (D):** affected by lithography / etch critical-dimension control.
- **MgO barrier thickness (t_ox):** affected by deposition uniformity (ALD / sputtering); the resistance-area product (RA) is modelled as thickness-dependent.
- **Free-layer thickness (t_FL):** affected by deposition uniformity and contributes to the free-layer volume.
- **TMR baseline:** sampled with the ±1% variation window stated in the source paper.

The model calculates parallel and antiparallel resistance (R_P, R_AP), normalized sense margin, thermal stability factor Δ, and estimated retention time:

`Sense margin = (R_AP - R_P) / (R_AP + R_P)`

`Δ = E_A / (k_B T),  E_A = K_u × Volume`

`t_RET = t_0 × exp(Δ)`

### 2.2 Process-variation assumptions

| Parameter | Process source | 1σ variation |
|---|---|---:|
| MTJ diameter (D) | Lithography / etch critical dimension | 2% |
| MgO thickness (t_ox) | Deposition non-uniformity | 3% |
| Free-layer thickness (t_FL) | Deposition non-uniformity | 3% |
| TMR baseline | Variation stated in the source paper | 1% |

The analysis uses 20,000 Monte Carlo samples. The distributions are Gaussian and truncated at ±4σ.

Nominal values used in the model are D ≈ 40 nm, t_ox ≈ 1.0 nm, t_FL ≈ 1.2 nm, and TMR ≈ 150%. The anisotropy constant K_u is selected so that nominal thermal stability is near Δ = 40, exercising the retention-yield boundary.

### 2.3 Pass/fail criteria

| Criterion | Threshold |
|---|---:|
| Retention / thermal stability | Δ ≥ 40 |
| Read reliability / sense margin | ≥ 30% |

## 3. Results

### 3.1 Yield

| Criterion | Yield |
|---|---:|
| Retention (Δ ≥ 40) | 95.75% |
| Sense margin (≥ 30%) | 100.00% |
| Overall (both criteria) | 95.75% |

The sense-margin criterion is met by all simulated samples. The retention criterion determines the overall yield for the assumptions used.

### 3.2 Sensitivity analysis

Pearson correlation coefficients reported by the Monte Carlo analysis:

| Process variable | Sense-margin correlation | Δ / retention correlation |
|---|---:|---:|
| TMR | +1.000 | -0.011 |
| Free-layer thickness (t_FL) | -0.023 | +0.597 |
| MgO thickness (t_ox) | -0.015 | -0.003 |
| MTJ diameter (D) | +0.003 | +0.802 |

Sense margin is governed almost entirely by TMR variation, consistent with TMR appearing directly in the sense-margin definition. Retention / thermal stability is instead dominated by MTJ diameter and free-layer thickness, which are controlled by lithography/etch CD and deposition uniformity.

The practical implication is that TMR / barrier quality supports read reliability, while critical-dimension and film-thickness control support data retention. These process controls affect different figures of merit and cannot simply be traded against one another.

### 3.3 Plots

Running `mtj_montecarlo.py` generates:

- `figs/distributions.png` — distributions of sense margin, thermal stability factor, MTJ resistance states, and estimated retention time.
- `figs/tornado.png` — sensitivity correlations for sense margin and thermal stability.
- `figs/yield_vs_spec.png` — retention yield versus the Δ specification threshold.

## 4. Discussion and next steps

1. The current model uses literature-representative constants (K_u, RA0, and the RA-versus-thickness slope), rather than values extracted from the original Cadence / Verilog-A model. A natural next step is to extract device-matched values from that model so the yield estimates become specific to the studied device.
2. The retention-yield curve indicates sensitivity to the Δ specification threshold. A design-of-experiments study could jointly sweep K_u and the free-layer thickness target to identify a process window that improves yield under realistic fab tolerances.
3. The analytical RA(t_ox) relation could be replaced by a physically simulated deposition / diffusion profile using a suitable process-modelling solver.

## 5. Reference

Ohileshwari M. S., Smitha N., Namitha L., Neha R., Pranath S., Nishanth N., “4T2M RAM and PMA MTJ MRAM as a memory element,” 2025 International Conference on Intelligent and Innovative Technologies in Computing, Electrical and Electronics (IITCEE), IEEE. DOI: [10.1109/IITCEE64140.2025.10915441](https://doi.org/10.1109/IITCEE64140.2025.10915441).

## Model limitations

K_u, RA0, and the RA-versus-thickness slope are literature-representative assumptions, not parameters extracted from the original Cadence / Verilog-A model. Therefore, the reported yield figures are illustrative results for the stated model assumptions, not validated manufacturing-yield predictions. Recalibrate the model with device-matched parameters before using the results for engineering decisions.
