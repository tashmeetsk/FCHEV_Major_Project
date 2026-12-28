"""
Step 4c: Can we trust the EV model? Test it on real BMW i3 trips.

We give the model the BMW's weight and road load, feed it the real speed
and road height of each summer trip, and compare its answer with the
energy the real battery gave.
Trips: source [4]. BMW weight and road load: source [14].
"""
import zipfile
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from ev_model import PROJECT, battery_power

# ---- BMW i3 data [14], changed from pounds and mph to kg, N and m/s ----
m = 3182 * 0.4536
A = 23.6021 * 4.448
B = 0.6633 * 4.448 / 0.44704
C = 0.01166 * 4.448 / 0.44704**2

rows = []
with zipfile.ZipFile(PROJECT / "02_data/raw/ev_bmw_i3/Measurement Data.zip") as z:
    for i in range(1, 33):                              # trips A01 to A32
        d = pd.read_csv(z.open(f"TripA{i:02d}.csv"), sep=";", encoding="latin1")
        d = d.groupby(d["Time [s]"] // 1).mean(numeric_only=True)   # 1 s steps
        t = d.index.values
        v = d["Velocity [km/h]"].values / 3.6
        measured = -(d["Battery Voltage [V]"] * d["Battery Current [A]"]).values / 1000

        # Hills: lifting the car needs extra power, m x g x climbing speed
        height = d["Elevation [m]"].rolling(9, center=True, min_periods=1).mean()
        P_hill = m * 9.81 * np.gradient(height, t) / 1000
        model = battery_power(t, v, m, A, B, C, P_hill)

        rows.append([f"A{i:02d}", v.sum() / 1000, measured.sum() / 3600, model.sum() / 3600])
        if i == 5:                                      # keep our usual trip
            trip = (t, measured, model)

r = pd.DataFrame(rows, columns=["trip", "distance_km", "measured_kWh", "model_kWh"])
r["error_pct"] = (r.model_kWh / r.measured_kWh - 1) * 100
r.round(2).to_csv(PROJECT / "04_results/tables/ev_check_bmw.csv", index=False)

# ---- Results ----
total = (r.model_kWh.sum() / r.measured_kWh.sum() - 1) * 100
print(f"Trips tested                : {len(r)}, {r.distance_km.sum():.0f} km")
print(f"Total energy, measured      : {r.measured_kWh.sum():.1f} kWh")
print(f"Total energy, model         : {r.model_kWh.sum():.1f} kWh ({total:+.0f}%)")
print(f"Typical error on one trip   : {r.error_pct.abs().median():.0f}%")
print(f"Largest error on one trip   : {r.error_pct.abs().max():.0f}%")

# ---- Graph ----
fig, ax = plt.subplots(1, 2, figsize=(11, 4.6), width_ratios=[1.7, 1], layout="constrained")
t, measured, model = trip
ax[0].plot(t, measured, color="black", lw=1.2, label="Measured")
ax[0].plot(t, model, color="tab:orange", lw=1, ls="--", label="Our model")
ax[0].set_xlim(0, 400)
ax[0].set_ylim(-35, 60)
ax[0].set(xlabel="Time (s)", ylabel="Battery power (kW)", title="First 400 s of trip A05")
ax[0].legend(loc="upper right", ncols=2, frameon=False)
top = r[["measured_kWh", "model_kWh"]].max().max() * 1.08
ax[1].plot([0, top], [0, top], color="grey", lw=1, label="Perfect match")
ax[1].plot(r.measured_kWh, r.model_kWh, "o", color="tab:blue", ms=5, label="One trip")
ax[1].set(xlabel="Measured energy (kWh)", ylabel="Model energy (kWh)", title="All 32 summer trips",
          xlim=(0, top), ylim=(0, top))
ax[1].legend(loc="upper left", frameon=False)
for x in ax:
    x.grid(alpha=0.3)
fig.savefig(PROJECT / "04_results/figures/ev_check_bmw.png", dpi=200)
plt.show()
