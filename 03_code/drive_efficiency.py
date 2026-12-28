"""
Step 4a: How efficient is an electric drive (motor + electronics)?

We compare two things on the same Mirai city test:
  - power needed at the wheels (our formula from car_power.py)
  - electricity actually used (measured by Argonne)

Data: Argonne test 61712010, source [3]. Weight and road load: source [1].
"""
from pathlib import Path
import numpy as np
import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]

# ---- Car data [1] ----
m = 1928                        # weight, kg
A, B, C = 143.8, 1.990, 0.4072  # road load

# ---- Measured data [3] ----
d = pd.read_csv(PROJECT / "02_data/processed/mirai_city_test.csv")
d = d[d.phase == 2].reset_index(drop=True)      # hot-start run
d = d.iloc[: len(d) // 10 * 10]
d = d.groupby(d.index // 10).mean()             # 10 readings per second -> 1

v = d.speed_mph.values * 0.44704                        # mph -> m/s
P_electric = (d.fuel_cell_kW + d.battery_kW).values     # kW, measured

# ---- Power at the wheels (same formula as car_power.py) ----
a = np.gradient(v)
P_wheels = ((A + B * v + C * v**2) * (v > 0.05) + m * a) * v / 1000

# ---- Split the trip into stopped, driving and braking ----
stopped = v < 0.05
driving = P_wheels > 0
braking = P_wheels < 0

P_accessories = P_electric[stopped].mean()      # lights, pumps, computers
drive_eff = P_wheels[driving].sum() / (P_electric[driving] - P_accessories).sum()
regen_eff = (P_electric[braking] - P_accessories).sum() / P_wheels[braking].sum()

# ---- Results ----
print(f"Electricity used when stopped    : {P_accessories:.2f} kW")
print(f"Efficiency, battery to wheels    : {drive_eff:.2f}")
print(f"Efficiency, wheels to battery    : {regen_eff:.2f}")
