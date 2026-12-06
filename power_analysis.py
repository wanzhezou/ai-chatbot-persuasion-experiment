"""
Power analysis for the proposed AI persuasion survey experiment.

Design: three arms (control, static AI text, AI conversation), outcome = policy
support index on a 0-100 scale, analyzed with OLS adjusting for baseline support:

    Post = b0 + b1*Static + b2*Chat + b3*Pre + e

Two checks:
  1. Analytic: smallest difference detectable between two arms (two-sided t-test,
     alpha = .05, power = .80, residual SD = 15) for a range of sample sizes.
  2. Simulation: power of the planned OLS model to detect H2 (Chat > Static)
     when the true chat advantage is 3 or 5 points.

All data here are simulated. No real respondents are involved.
"""

import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.power import TTestIndPower

ALPHA, POWER, RESID_SD = 0.05, 0.80, 15
FIG_DIR = "figures"
os.makedirs(FIG_DIR, exist_ok=True)


# 1. Analytic minimum detectable effect (MDE) ------------------------------------
def minimum_detectable_effect(n_per_arm, sd=RESID_SD, alpha=ALPHA, power=POWER):
    """Smallest true difference between two arms (in scale points) detectable with the given power."""
    d = TTestIndPower().solve_power(nobs1=n_per_arm, alpha=alpha, power=power, ratio=1.0)
    return float(np.ravel(d)[0]) * sd


sizes = np.arange(50, 801, 10)
mde = np.array([minimum_detectable_effect(n) for n in sizes])

print("Minimum detectable difference between two arms (alpha = .05, power = .80, SD = 15):")
for n in (150, 400):
    print(f"  {n} per arm (N = {3 * n:,}): {minimum_detectable_effect(n):.1f} points")


# 2. Simulation-based power for H2 under the planned OLS model -------------------
def simulate_power(n_per_arm, chat_advantage, static_effect=4.0, n_sims=1000, seed=42):
    """Share of simulated experiments in which OLS finds Chat > Static at p < .05 (two-sided)."""
    rng = np.random.default_rng(seed)
    arms = np.repeat(["control", "static", "chat"], n_per_arm)
    hits = 0
    for _ in range(n_sims):
        pre = np.clip(rng.normal(50, 20, len(arms)), 0, 100)
        effect = np.select([arms == "static", arms == "chat"],
                           [static_effect, static_effect + chat_advantage], 0.0)
        post = 50 + 0.7 * (pre - 50) + effect + rng.normal(0, RESID_SD, len(arms))
        df = pd.DataFrame({"post": post, "pre": pre, "arm": arms})
        # Use the static arm as reference, so the chat coefficient is the H2 contrast (b2 - b1)
        fit = smf.ols("post ~ C(arm, Treatment('static')) + pre", data=df).fit()
        term = "C(arm, Treatment('static'))[T.chat]"
        hits += (fit.params[term] > 0) and (fit.pvalues[term] < ALPHA)
    return hits / n_sims


print("\nSimulated power for H2 (Chat > Static), 1,000 simulated experiments each:")
for n in (150, 400):
    for gap in (3, 5):
        print(f"  {n} per arm, true chat advantage = {gap} points: power = {simulate_power(n, gap):.2f}")


# 3. Figure ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(sizes, mde, color="#257de0", lw=2.5)
for n, label in [(150, "Planned: 150 per arm"), (400, "With more funding: 400 per arm")]:
    m = minimum_detectable_effect(n)
    ax.scatter([n], [m], color="#191919", zorder=3)
    ax.annotate(f"{label}\ndetects ≈{m:.1f} points", (n, m), xytext=(12, 22),
                textcoords="offset points", fontsize=10)
ax.axhline(3, color="#f47230", ls="--", lw=1.2)
ax.text(800, 2.85, "≈3-point chat advantage in prior work", ha="right", va="top", color="#f47230", fontsize=9.5)
ax.set_xlabel("Respondents per arm")
ax.set_ylabel("Minimum detectable difference (0–100 scale)")
ax.set_title("How many respondents are needed to detect the chat advantage?", loc="left")
ax.spines[["top", "right"]].set_visible(False)
ax.grid(color="#e6e6e6", lw=0.8)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(os.path.join(FIG_DIR, "power_curve.png"), dpi=200)
print(f"\nSaved {FIG_DIR}/power_curve.png")
