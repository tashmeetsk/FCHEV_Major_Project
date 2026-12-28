"""
Step 4d: Where does the battery-only EV struggle?

We make the battery bigger and see what happens to range, weight and
charging time. Battery weight: 435 kg for 60 kWh, source [10].
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from ev_model import PROJECT, battery_power, load_udds, m, A

kg_per_kWh = 435 / 60           # [10]
home_kW = 7                     # home charger [8]
fast_kW = 50                    # fast charger [8]

t, v = load_udds()
distance = v.sum() / 1000

rows = []
for size in range(20, 141, 10):
    # Our 1928 kg car already carries 60 kWh. A bigger battery adds weight,
    # and rolling resistance (mostly A) grows with weight.
    weight = m + (size - 60) * kg_per_kWh
    use = battery_power(t, v, m=weight, A=A * weight / m).sum() / 3.6 / distance
    rows.append([size, size * kg_per_kWh, weight, use, size * 1000 / use,
                 size / home_kW, 0.8 * size / fast_kW * 60])

r = pd.DataFrame(rows, columns=["battery_kWh", "battery_kg", "car_kg", "use_Wh_per_km",
                                "city_range_km", "home_charge_h", "fast_charge_80pct_min"])
r.round(1).to_csv(PROJECT / "04_results/tables/ev_battery_size.csv", index=False)
print(r.round(0).astype(int).to_string(index=False))

# ---- Battery needed to match the Mirai's city range ----
# 5 kg of hydrogen [7]; 78.1 g used in 11.98 km (mirai_trip.py)
mirai_range = 5000 / 78.1 * 11.98
need = np.interp(mirai_range, r.city_range_km, r.battery_kWh)
print(f"\nMirai city range, 5 kg hydrogen : {mirai_range:.0f} km")
print(f"Battery needed for that range   : {need:.0f} kWh, {need * kg_per_kWh:.0f} kg")
print(f"Home charging, 7 kW             : {need / home_kW:.0f} hours")
print(f"Fast charging to 80%, 50 kW     : {0.8 * need / fast_kW * 60:.0f} minutes")

# ---- Graph ----
fig, ax = plt.subplots(1, 2, figsize=(10, 4.4), layout="constrained")
ax[0].plot(r.city_range_km, r.battery_kg, "o-", color="tab:blue")
ax[0].set(ylabel="Battery weight (kg)", title="More range needs a heavier battery")
ax[1].plot(r.city_range_km, r.fast_charge_80pct_min, "o-", color="tab:orange", label="EV, 50 kW fast charger to 80%")
ax[1].axhline(5, color="tab:green", ls="--", label="Hydrogen refuelling (5 min) [9]")
ax[1].set(ylabel="Time to refill (min)", title="...and a longer stop to charge")
ax[1].legend(loc="upper left", frameon=False)
for x in ax:
    x.axvline(mirai_range, color="grey", ls=":")
    x.set_xlabel("City range (km)")
    x.set_ylim(0)
    x.grid(alpha=0.3)
ax[0].text(mirai_range - 12, 40, "Mirai range,\n5 kg hydrogen", ha="right", color="dimgrey")
fig.savefig(PROJECT / "04_results/figures/ev_battery_size.png", dpi=200)
plt.show()
