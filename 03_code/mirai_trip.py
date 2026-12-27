# Toyota Mirai: how does a real hybrid share power between fuel cell and battery?
# Data: source [3], Argonne test 61712010, second run (hot start) of the city cycle.
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

PROJECT = Path(__file__).resolve().parents[1]      # the main project folder

# ---------- Read the test (made by mirai_extract.py) ----------
data = pd.read_csv(PROJECT / "02_data/processed/mirai_city_test.csv")
run = data[data["phase"] == 2]                     # phase 2 = second run
t = run["time_s"] - run["time_s"].iloc[0]          # start the clock at zero
speed = run["speed_mph"] * 1.609344                # km/h
fuel_cell = run["fuel_cell_kW"]                    # kW
battery = run["battery_kW"]                        # kW, positive = giving, negative = charging
charge = run["battery_charge_pct"]

# ---------- Results (one reading every 0.1 s) ----------
dt = 0.1
distance = (speed / 3.6 * dt).sum() / 1000         # km
hydrogen = (run["hydrogen_gps"] * dt).sum()        # grams
H2_ENERGY = 119.96 / 3.6                           # Wh in 1 g of hydrogen, source [1]
starts = ((fuel_cell > 0.5).astype(int).diff() == 1).sum()   # times it rises past 0.5 kW

print("Distance                  :", round(distance, 2), "km")
print("Hydrogen used             :", round(hydrogen, 1), "g")
print("Hydrogen energy           :", round(hydrogen * H2_ENERGY / distance), "Wh/km")
print("Fuel cell peak            :", round(fuel_cell.max(), 1), "kW")
print("Battery peak, giving      :", round(battery.max(), 1), "kW")
print("Battery peak, charging    :", round(-battery.min(), 1), "kW")
print("Fuel cell giving no power :", round(100 * (fuel_cell < 0.5).mean()), "% of the time")
print("Fuel cell switched on     :", starts, "times")
print("Battery charge            :", charge.iloc[0], "% to", charge.iloc[-1], "%")

# ---------- Graph 1: the whole run ----------
fig, (ax1, ax2, ax3) = plt.subplots(3, 1, sharex=True, figsize=(10, 8))
ax1.plot(t, speed, color="black")
ax1.set_ylabel("Speed (km/h)")
ax1.set_title("Toyota Mirai on the city cycle", loc="left")
ax2.plot(t, fuel_cell, color="tab:blue", linewidth=1, label="Fuel cell")
ax2.plot(t, battery, color="tab:orange", linewidth=1, label="Battery")
ax2.axhline(0, color="gray", linewidth=0.8)
ax2.set_ylabel("Power (kW)")
ax2.legend(loc="upper right", ncols=2)
ax3.plot(t, charge, color="tab:green")
ax3.set_ylabel("Battery charge (%)")
ax3.set_xlabel("Time (s)")
plt.tight_layout()
plt.savefig(PROJECT / "04_results/figures/mirai_city_run.png", dpi=200)

# ---------- Graph 2: close-up of one drive, 160 s to 340 s ----------
part = (t >= 160) & (t <= 340)
fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True, figsize=(10, 6.5))
ax1.plot(t[part], speed[part], color="black")
ax1.set_ylabel("Speed (km/h)")
ax1.set_title("How the Mirai shares power: one drive, close up", loc="left")
ax2.plot(t[part], fuel_cell[part], color="tab:blue", label="Fuel cell")
ax2.plot(t[part], battery[part], color="tab:orange", linestyle="--", label="Battery")
ax2.axhline(0, color="gray", linewidth=0.8)
ax2.set_ylim(-38, 58)
for x, words in [(196, "Speeding up:\nboth give power"), (240, "Steady speed:\nmostly fuel cell"),
                 (314, "Slowing down:\nbattery charges")]:
    ax2.text(x, 43, words, ha="center", fontsize=10)
ax2.set_ylabel("Power (kW)")
ax2.set_xlabel("Time (s)")
ax2.legend(loc="lower left", ncols=2)
plt.tight_layout()
plt.savefig(PROJECT / "04_results/figures/mirai_power_sharing.png", dpi=200)
plt.show()
