# Car power: how much power does the car need in city driving?
# Every input value is listed with its source in 01_references/sources_and_values.xlsx
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

PROJECT = Path(__file__).resolve().parents[1]      # the main project folder

# ---------- Car data: source [1], Argonne test of the 2016 Toyota Mirai ----------
m = 1928        # test weight (kg)
A = 143.8       # road load: constant part, mostly tyres (N)
B = 1.990       # road load: part that grows with speed (N per m/s)
C = 0.4072      # road load: part that grows with speed^2, mostly air (N per (m/s)^2)

# ---------- Drive cycle: source [2], EPA city cycle (UDDS), one speed per second ----------
t, v = np.loadtxt(PROJECT / "02_data/raw/drive_cycles/udds.csv",
                  delimiter=",", skiprows=1, unpack=True)

# ---------- Forces and power ----------
a = np.gradient(v, t)                          # acceleration (m/s^2)
F_road = (A + B * v + C * v**2) * (v > 0)      # tyres + air drag (N)
F_acc = m * a                                  # force to speed up or slow down (N)
P = (F_road + F_acc) * v / 1000                # power at the wheels (kW)

# ---------- Results ----------
distance = np.sum(v) / 1000                    # km (1 second steps)
E_drive = np.sum(P[P > 0]) / 3600              # kWh the car needs
E_brake = -np.sum(P[P < 0]) / 3600             # kWh available while braking

print("Distance            :", round(distance, 2), "km")
print("Peak power          :", round(P.max(), 1), "kW")
print("Average power       :", round(P.clip(0).mean(), 1), "kW")
print("Peak braking power  :", round(P.min(), 1), "kW")
print("Energy to drive     :", round(E_drive, 2), "kWh")
print("Energy in braking   :", round(E_brake, 2), "kWh")
print("Braking / driving   :", round(100 * E_brake / E_drive), "%")

# ---------- Graph ----------
fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True, figsize=(10, 6))
ax1.plot(t, v * 3.6, color="black")
ax1.set_ylabel("Speed (km/h)")
ax1.set_title("City drive cycle (UDDS) and the power the car needs", loc="left")
ax2.fill_between(t, P.clip(0), 0, color="tab:blue", label="Driving")
ax2.fill_between(t, P.clip(max=0), 0, color="tab:orange", label="Braking")
ax2.axhline(P.clip(0).mean(), color="black", linestyle="--", label="Average")
ax2.set_ylabel("Power at wheels (kW)")
ax2.set_xlabel("Time (s)")
ax2.legend(loc="upper right", ncols=3)
ax2.set_ylim(P.min() - 5, P.max() + 12)
plt.tight_layout()
plt.savefig(PROJECT / "04_results/figures/car_power_udds.png", dpi=200)
plt.show()
