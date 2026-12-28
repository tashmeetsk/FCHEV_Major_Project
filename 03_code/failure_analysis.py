"""
Step 6: Where does each car fall short?

Same car body and same city cycle. Only the power source changes.
We compare energy, braking, refilling time, and fuel cell wear.
Wear formula: Pei et al. [12]. Hydrogen refilling time: [9].
Charger power: [8]. Use the wear numbers only to compare our own cars.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from ev_model import PROJECT, load_udds, battery_power
from fuel_cell_model import fuel_cell_power, hydrogen_kW, MAX_POWER

# ---- Pei et al. [12]: performance lost, in % ----
WEAR_LOAD = 0.0000593           # one full load change (idle to rated power)
WEAR_START = 0.00196            # one start and stop
WEAR_IDLE = 0.00126             # one hour of idling
WEAR_HIGH = 0.00147             # one hour near full power
IDLE_BELOW = 1                  # kW, about 1% of full power counts as idling (our choice)


def fuel_cell_wear(P):
    """Fuel cell wear in one trip (1 s steps). Returns each part, in %."""
    # Add up every rise in power. 90 kW of rises = one full load change.
    load_changes = np.maximum(np.diff(P), 0).sum() / MAX_POWER
    idle_hours = (P < IDLE_BELOW).sum() / 3600
    high_hours = (P > 0.9 * MAX_POWER).sum() / 3600
    return {"load_changes": load_changes,
            "load": load_changes * WEAR_LOAD,
            "start": 1 * WEAR_START,            # one start per trip
            "idle": idle_hours * WEAR_IDLE,
            "high": high_hours * WEAR_HIGH}


if __name__ == "__main__":
    t, v = load_udds()
    distance = v.sum() / 1000                       # km
    P_ev = battery_power(t, v)
    P_fc, braking = fuel_cell_power(t, v)

    # ---- Energy used and energy saved from braking ----
    ev_use = P_ev.sum() / 3.6 / distance            # Wh/km
    fc_use = hydrogen_kW(P_fc).sum() / 3.6 / distance
    brake_total = braking.sum() / 3600              # kWh at the wheels
    ev_saved = -P_ev[P_ev < 0].sum() / 3600         # kWh back in the battery

    # ---- Time to refill enough for 400 km in the city ----
    trip_km = 400
    ev_minutes = trip_km * ev_use / 1000 / 50 * 60  # 50 kW fast charger [8]
    fc_minutes = 5                                  # less than 5 minutes [9]

    # ---- Fuel cell wear ----
    w = fuel_cell_wear(P_fc)
    total = w["load"] + w["start"] + w["idle"] + w["high"]

    # ---- Results ----
    print("                                  EV      Fuel cell")
    print(f"Energy used (Wh/km)          {ev_use:7.0f}  {fc_use:9.0f}")
    print(f"Braking energy saved (kWh)   {ev_saved:7.2f}  {0:9.2f}   (of {brake_total:.2f} at the wheels)")
    print(f"Refill for {trip_km} km (min)      {ev_minutes:7.0f}  {'under 5':>9}")
    print()
    print("Fuel cell wear in one trip (fuel-cell-only car)")
    print(f"  Full load changes          : {w['load_changes']:.1f}")
    print(f"  Seconds idling             : {(P_fc < IDLE_BELOW).sum()}")
    for key, name in [("load", "Load changes"), ("start", "One start and stop"),
                      ("idle", "Idling"), ("high", "High power")]:
        print(f"  {name:<27}: {w[key]:.6f} %  ({w[key] / total * 100:.0f}% of the wear)")
    moving = w["load"] + w["idle"] + w["high"]
    print(f"  Wear while driving         : {moving:.6f} %, of which load changes are {w['load'] / moving * 100:.0f}%")

    pd.DataFrame([["Energy used (Wh/km)", ev_use, fc_use],
                  ["Braking energy saved (kWh)", ev_saved, 0],
                  [f"Refill for {trip_km} km (min)", ev_minutes, fc_minutes],
                  ["Full load changes", np.nan, w["load_changes"]],
                  ["Wear from load changes (%)", np.nan, w["load"]],
                  ["Wear from one start and stop (%)", np.nan, w["start"]],
                  ["Wear from idling (%)", np.nan, w["idle"]]],
                 columns=["measure", "battery_only_EV", "fuel_cell_only"]
                 ).to_csv(PROJECT / "04_results/tables/failure_analysis.csv", index=False)

    # ---- Graph ----
    fig, ax = plt.subplots(1, 4, figsize=(13, 4.2), layout="constrained")
    cars, colours = ["EV", "Fuel cell"], ["tab:blue", "tab:green"]
    panels = [([ev_use, fc_use], "Energy used (Wh/km)", "EV uses less energy", "{:.0f}"),
              ([ev_saved, 0], "Braking energy saved (kWh)", "Fuel cell car saves none", "{:.2f}"),
              ([ev_minutes, fc_minutes], f"Refill for {trip_km} km (min)", "EV is slow to refill", "{:.0f}")]
    for x, (values, label, title, form) in zip(ax, panels):
        bars = x.bar(cars, values, color=colours, width=0.6)
        x.bar_label(bars, [form.format(y) for y in values], padding=3)
        x.set(ylabel=label, title=title, ylim=(0, max(values) * 1.15))
    parts = [w["load"] * 1000, w["idle"] * 1000, w["start"] * 1000]
    bars = ax[3].bar(["Load\nchanges", "Idling", "One start\nand stop"], parts,
                     color=["tab:red", "tab:orange", "tab:grey"], width=0.6)
    ax[3].bar_label(bars, [f"{y:.2f}" for y in parts], padding=3)
    ax[3].set(ylabel="Wear in one trip (0.001 %)", title="What wears the fuel cell",
              ylim=(0, max(parts) * 1.15))
    fig.savefig(PROJECT / "04_results/figures/failure_analysis.png", dpi=200)
    plt.show()
