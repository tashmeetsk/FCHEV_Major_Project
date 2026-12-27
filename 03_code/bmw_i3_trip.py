# BMW i3: how does a real battery behave on a city drive?
# Data: source [4], TU Munich. Trip A05 is the closest match to our city cycle.
from pathlib import Path
from zipfile import ZipFile
import pandas as pd
import matplotlib.pyplot as plt

PROJECT = Path(__file__).resolve().parents[1]      # the main project folder
TRIP = "TripA05"

# ---------- Read the trip straight from the zip ----------
with ZipFile(PROJECT / "02_data/raw/ev_bmw_i3/Measurement Data.zip") as z:
    data = pd.read_csv(z.open(TRIP + ".csv"), sep=";", encoding="latin1")

t = data["Time [s]"]
speed = data["Velocity [km/h]"]
voltage = data["Battery Voltage [V]"]
current = data["Battery Current [A]"]              # negative = battery giving power
soc = data["SoC [%]"]                              # state of charge: how full it is

# ---------- Battery power ----------
P = -voltage * current / 1000                      # kW, positive = giving power

# ---------- Results (one reading every 0.1 s) ----------
dt = 0.1
distance = (speed / 3.6 * dt).sum() / 1000         # km
E_out = (P.clip(lower=0) * dt).sum() / 3600        # kWh taken from the battery
E_in = (-P.clip(upper=0) * dt).sum() / 3600        # kWh put back by braking

print("Distance          :", round(distance, 1), "km")
print("Time              :", round(t.max() / 60, 1), "min")
print("Peak power out    :", round(P.max(), 1), "kW")
print("Peak power in     :", round(-P.min(), 1), "kW")
print("Energy out        :", round(E_out, 2), "kWh")
print("Energy put back   :", round(E_in, 2), "kWh")
print("Put back / out    :", round(100 * E_in / E_out), "%")
print("Net energy used   :", round(1000 * (E_out - E_in) / distance), "Wh/km")
print("Battery charge    :", soc.iloc[0], "% to", soc.iloc[-1], "%")

# ---------- Graph ----------
fig, (ax1, ax2, ax3) = plt.subplots(3, 1, sharex=True, figsize=(10, 8))
ax1.plot(t, speed, color="black")
ax1.set_ylabel("Speed (km/h)")
ax1.set_title("Real BMW i3 city drive (" + TRIP + ")", loc="left")
ax2.fill_between(t, P.clip(lower=0), 0, color="tab:blue", label="Battery giving power")
ax2.fill_between(t, P.clip(upper=0), 0, color="tab:orange", label="Battery charging from braking")
ax2.set_ylabel("Battery power (kW)")
ax2.set_ylim(P.min() - 8, P.max() + 25)
ax2.legend(loc="upper right", ncols=2)
ax3.plot(t, soc, color="tab:green")
ax3.set_ylabel("Battery charge (%)")
ax3.set_xlabel("Time (s)")
plt.tight_layout()
plt.savefig(PROJECT / "04_results/figures/bmw_i3_city_trip.png", dpi=200)
plt.show()
