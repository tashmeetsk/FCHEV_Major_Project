"""
Step 5a: How much hydrogen does the fuel cell need for each power level?

We use Argonne's mapping tests, where the fuel cell was held at fixed
power levels, and fit one simple curve:

    hydrogen power in = IDLE + B x P + C x P^2      (all in kW)

P is the net electric power, after the fuel cell has fed its own air
compressor and pumps. Efficiency = P / hydrogen power in.
Data: source [3]. Idle hydrogen flow and hydrogen energy: source [1].
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

PROJECT = Path(__file__).resolve().parents[1]

H2_ENERGY = 119.96                      # kJ in 1 g of hydrogen [1]
IDLE = 4.39 / 3600 * H2_ENERGY          # 4.39 g/h when idling [1] -> kW

data = pd.read_csv(PROJECT / "02_data/processed/fuel_cell_map.csv")

# ---- Keep only the steady parts of the mapping tests (20 s blocks) ----
blocks = []
for test in [61712037, 61712049, 61712057]:
    d = data[data.test == test].reset_index(drop=True)
    g = d.groupby(d.index // 200)           # 10 readings per second x 20 s
    b = pd.DataFrame({"net_kW": g.net_kW.mean(), "spread": g.net_kW.std(),
                      "h2_kW": g.hydrogen_gps.mean() * H2_ENERGY, "n": g.size()})
    blocks.append(b[b.n == 200])
b = pd.concat(blocks)
b = b[(b.net_kW > 2) & (b.spread < 0.04 * b.net_kW + 0.2)]

# ---- Find B and C (least squares, every block has equal say) ----
P, H = b.net_kW.values, b.h2_kW.values
B, C = np.linalg.lstsq(np.column_stack([P, P**2]) / H[:, None],
                       (H - IDLE) / H, rcond=None)[0]


def hydrogen_kW(P):
    P = np.maximum(P, 0)
    return IDLE + B * P + C * P**2


# ---- Results ----
p = np.linspace(0.2, 90, 1000)
eff = p / hydrogen_kW(p) * 100
print(f"Steady blocks used        : {len(b)}")
print(f"IDLE, B, C                : {IDLE:.3f}, {B:.3f}, {C:.5f}")
print(f"Best efficiency           : {eff.max():.1f}% at {p[eff.argmax()]:.1f} kW   (Argonne: 63.7%)")
print(f"Efficiency at 22.5 kW     : {np.interp(22.5, p, eff):.1f}%   (Argonne: 58% at 25% of maximum)")
print(f"Efficiency at 0.41 kW     : {np.interp(0.41, p, eff):.1f}%")
print(f"Efficiency at 90 kW       : {eff[-1]:.1f}%")

# ---- Check on two real drives that were NOT used for the fit ----
for test, name in [(61712010, "City (UDDS x 2)"), (61712046, "WLTP")]:
    d = data[data.test == test]
    model = hydrogen_kW(d.net_kW.values).sum() * 0.1 / H2_ENERGY     # g
    real = d.hydrogen_gps.sum() * 0.1                                # g
    print(f"{name:<16}: model {model:.1f} g, measured {real:.1f} g ({(model/real-1)*100:+.1f}%)")

# ---- Graph ----
fig, ax = plt.subplots(figsize=(8, 4.6), layout="constrained")
ax.plot(P, P / H * 100, "o", color="tab:grey", alpha=0.45, ms=5, label="Argonne test, 20 s averages")
ax.plot(p, eff, color="tab:blue", lw=2, label="Our curve")
ax.set(xlabel="Net power from the fuel cell (kW)", ylabel="Efficiency (%)",
       title="Fuel cell efficiency drops at high power", xlim=(0, 92), ylim=(0, 80))
ax.legend(loc="lower center", frameon=False, ncols=2)
ax.grid(alpha=0.3)
fig.savefig(PROJECT / "04_results/figures/fuel_cell_efficiency.png", dpi=200)
plt.show()
