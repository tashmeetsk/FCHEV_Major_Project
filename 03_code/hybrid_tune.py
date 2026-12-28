"""
Step 8a, tuning: which rule settings work best?

We try different settings on five PRACTICE drives (highway, WLTP, US06,
JC08, NEDC). The city cycle is our exam, so we never tune on it.
100% = the fuel-cell-only car on the same drive.
"""
import numpy as np
import pandas as pd
from ev_model import PROJECT
from fuel_cell_model import fuel_cell_power, hydrogen_kW
from hybrid_model import Rules, drive

data = pd.read_csv(PROJECT / "02_data/processed/practice_cycles.csv")
drives = [(d.time_s.values.astype(float), d.speed_mps.values)
          for _, d in data.groupby("cycle", sort=False)]
rises = lambda P: np.maximum(np.diff(P), 0).sum()

rows = []
for average_time in [10, 30, 60, 120]:
    for correction in [0.25, 0.5, 1, 2]:
        h2, load, low, high = [], [], [], []
        for t, v in drives:
            alone, _ = fuel_cell_power(t, v)
            _, P_fc, _, charge, _ = drive(t, v, lambda: Rules(average_time, correction))
            h2.append(hydrogen_kW(P_fc).sum() / hydrogen_kW(alone).sum() * 100)
            load.append(rises(P_fc) / rises(alone) * 100)
            low.append(charge.min())
            high.append(charge.max())
        rows.append([average_time, correction, np.mean(h2), np.mean(load), min(low), max(high)])

r = pd.DataFrame(rows, columns=["average_time_s", "correction", "hydrogen_pct",
                                "load_changes_pct", "lowest_charge", "highest_charge"])
r.round(1).to_csv(PROJECT / "04_results/tables/hybrid_tuning.csv", index=False)
print(r.round(1).to_string(index=False))
print("\nOur pick: 60 s and 0.5.")
