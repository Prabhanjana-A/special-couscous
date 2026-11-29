"""
Process-Variation-Aware Yield & Sensitivity Analysis of a PMA-MTJ Bit Cell
----------------------------------------------------------------------------
Extends the device physics from the 4T2M/PMA-MTJ MRAM paper (Verilog-A
memristor + PMA-MTJ, 28nm node) into a statistical, wafer-level process
variation study.

Sources of variation modeled:
  1. MTJ diameter (D)      <- lithography / etch CD variation
  2. MgO barrier thickness <- ALD/sputter deposition non-uniformity
  3. Free layer thickness  <- deposition non-uniformity
  4. TMR baseline          <- +/-1% variation stated in the source paper

Outputs:
  - R_P, R_AP, TMR, sense margin, thermal stability factor (Delta),
    and estimated retention time distributions
  - Parametric yield vs. sense-margin and retention criteria
  - Sensitivity plots and yield-versus-spec plot
  - CSV sample results and Markdown summary
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

rng = np.random.default_rng(42)
FIG_DIR = Path("figs")
FIG_DIR.mkdir(exist_ok=True)

# 1. Nominal device parameters (representative literature values)
D0 = 40e-9
t_ox0 = 1.0e-9
t_FL0 = 1.2e-9
RA0 = 5.0
TMR0 = 1.50
Ku = 1.2e5
kB = 1.380649e-23
T = 300.0
t0 = 1e-9
RA_SLOPE = np.log(2) / 0.1e-9  # RA doubles every 0.1 nm of MgO thickness

# 2. Process variation (1-sigma fractional variation)
sigma_D = 0.02
sigma_tox = 0.03
sigma_tFL = 0.03
sigma_TMR = 0.01
N = 20000

# 3. Gaussian process samples truncated at +/-4 sigma
def sample(mean, sigma_frac, n):
    sigma = mean * sigma_frac
    x = rng.normal(mean, sigma, n)
    return np.clip(x, mean - 4 * sigma, mean + 4 * sigma)

D = sample(D0, sigma_D, N)
t_ox = sample(t_ox0, sigma_tox, N)
t_FL = sample(t_FL0, sigma_tFL, N)
TMR = np.clip(rng.normal(TMR0, sigma_TMR, N), 0, None)

# 4. Propagate process variation to device-level metrics
A_m2 = np.pi * (D / 2) ** 2
A_um2 = A_m2 * 1e12
RA = RA0 * np.exp(RA_SLOPE * (t_ox - t_ox0))
R_P = RA / A_um2
R_AP = R_P * (1 + TMR)
sense_margin = (R_AP - R_P) / (R_AP + R_P)

V = A_m2 * t_FL
E_A = Ku * V
Delta = E_A / (kB * T)
t_RET = t0 * np.exp(Delta)
t_RET_years = t_RET / (3600 * 24 * 365)

df = pd.DataFrame({
    "D_nm": D * 1e9,
    "t_ox_nm": t_ox * 1e9,
    "t_FL_nm": t_FL * 1e9,
    "TMR": TMR,
    "R_P_ohm": R_P,
    "R_AP_ohm": R_AP,
    "sense_margin": sense_margin,
    "Delta": Delta,
    "t_RET_years": t_RET_years,
})

# 5. Pass/fail criteria and yield
DELTA_SPEC = 40.0
MARGIN_SPEC = 0.30
pass_retention = df["Delta"] >= DELTA_SPEC
pass_margin = df["sense_margin"] >= MARGIN_SPEC
pass_both = pass_retention & pass_margin

yield_retention = pass_retention.mean() * 100
yield_margin = pass_margin.mean() * 100
yield_overall = pass_both.mean() * 100

print(f"Retention yield (Delta >= {DELTA_SPEC}): {yield_retention:.2f}%")
print(f"Sense-margin yield (>= {MARGIN_SPEC:.0%}): {yield_margin:.2f}%")
print(f"Overall yield (both specs): {yield_overall:.2f}%")

# 6. Sensitivity analysis using Pearson correlation
inputs = {"D": D, "t_ox": t_ox, "t_FL": t_FL, "TMR": TMR}
sens_margin = {k: np.corrcoef(v, sense_margin)[0, 1] for k, v in inputs.items()}
sens_delta = {k: np.corrcoef(v, Delta)[0, 1] for k, v in inputs.items()}

# 7. Distribution plots
plt.rcParams.update({"figure.dpi": 120, "font.size": 10})
fig, axes = plt.subplots(2, 2, figsize=(10, 8))
axes[0, 0].hist(df["sense_margin"] * 100, bins=60, color="#1f77b4")
axes[0, 0].axvline(MARGIN_SPEC * 100, color="red", ls="--", label="spec")
axes[0, 0].set_title("Sense margin distribution")
axes[0, 0].set_xlabel("Sense margin (%)")
axes[0, 0].legend()

axes[0, 1].hist(df["Delta"], bins=60, color="#ff7f0e")
axes[0, 1].axvline(DELTA_SPEC, color="red", ls="--", label="spec")
axes[0, 1].set_title("Thermal stability factor (Delta)")
axes[0, 1].set_xlabel("Delta")
axes[0, 1].legend()

axes[1, 0].hist(df["R_P_ohm"], bins=60, alpha=0.6, label="R_P")
axes[1, 0].hist(df["R_AP_ohm"], bins=60, alpha=0.6, label="R_AP")
axes[1, 0].set_title("MTJ resistance distributions")
axes[1, 0].set_xlabel("Resistance (Ohm)")
axes[1, 0].legend()

axes[1, 1].hist(np.log10(df["t_RET_years"].clip(lower=1e-3)), bins=60, color="#2ca02c")
axes[1, 1].set_title("log10(Retention time) [years]")
axes[1, 1].set_xlabel("log10(years)")
fig.tight_layout()
fig.savefig(FIG_DIR / "distributions.png")

# Tornado / correlation sensitivity plots
fig2, ax2 = plt.subplots(1, 2, figsize=(10, 4))
for ax, sens, title in [
    (ax2[0], sens_margin, "Sensitivity: Sense margin"),
    (ax2[1], sens_delta, "Sensitivity: Retention (Delta)"),
]:
    keys = sorted(sens, key=lambda k: abs(sens[k]))
    vals = [sens[k] for k in keys]
    ax.barh(keys, vals, color=["#d62728" if v < 0 else "#1f77b4" for v in vals])
    ax.axvline(0, color="black", lw=0.8)
    ax.set_title(title)
    ax.set_xlabel("Correlation coefficient")
fig2.tight_layout()
fig2.savefig(FIG_DIR / "tornado.png")

# Retention yield versus Delta specification threshold
delta_specs = np.linspace(20, 60, 30)
yield_vs_delta = [(df["Delta"] >= d).mean() * 100 for d in delta_specs]
fig3, ax3 = plt.subplots(figsize=(6, 4))
ax3.plot(delta_specs, yield_vs_delta)
ax3.axvline(DELTA_SPEC, color="red", ls="--", label=f"spec = {DELTA_SPEC}")
ax3.set_xlabel("Delta spec threshold")
ax3.set_ylabel("Retention yield (%)")
ax3.set_title("Retention yield sensitivity to spec threshold")
ax3.legend()
fig3.tight_layout()
fig3.savefig(FIG_DIR / "yield_vs_spec.png")

# Save raw results and numeric summary
df.to_csv("mtj_mc_results.csv", index=False)
with open("summary.md", "w", encoding="utf-8") as f:
    f.write("# PMA-MTJ Process-Variation Monte Carlo — Summary\n\n")
    f.write(f"N = {N} samples\n\n")
    f.write("## Yield\n")
    f.write(f"- Retention yield (Delta >= {DELTA_SPEC}): **{yield_retention:.2f}%**\n")
    f.write(f"- Sense-margin yield (>= {MARGIN_SPEC:.0%}): **{yield_margin:.2f}%**\n")
    f.write(f"- Overall yield: **{yield_overall:.2f}%**\n\n")
    f.write("## Sensitivity (Pearson correlation to sense margin)\n")
    for k, v in sorted(sens_margin.items(), key=lambda kv: -abs(kv[1])):
        f.write(f"- {k}: {v:+.3f}\n")
    f.write("\n## Sensitivity (Pearson correlation to Delta / retention)\n")
    for k, v in sorted(sens_delta.items(), key=lambda kv: -abs(kv[1])):
        f.write(f"- {k}: {v:+.3f}\n")

print("\nSaved: figs/distributions.png, figs/tornado.png, figs/yield_vs_spec.png")
print("Saved: mtj_mc_results.csv, summary.md")
