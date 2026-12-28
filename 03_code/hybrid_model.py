"""
Step 8a: Hybrid car with a rule-based power management system.

Same body, same drive losses, same fuel cell. We add a small battery.
Every second the power management system decides how much power the fuel
cell makes. The battery covers the difference.

Rules:
  1. The fuel cell follows the AVERAGE power of about the last minute,
     so it changes slowly. The battery handles the quick changes.
  2. If the battery is below 60%, the fuel cell makes a bit more.
     If it is above 60%, a bit less.
  3. Safety: if the battery cannot give or take enough, the fuel cell
     (or the normal brakes) steps in at once.
  4. The fuel cell stays on for the whole trip.

Sources: battery size [1]. Battery loss and power limits from [3]
(practice_extract.py). Rule settings come from practice drives only
(hybrid_tune.py), not from the city cycle we test on here.
"""
import numpy as np
import matplotlib.pyplot as plt
from ev_model import (PROJECT, load_udds, m, A, B, C,
                      drive_eff, regen_eff, P_accessories)
from fuel_cell_model import fuel_cell_power, hydrogen_kW, H2_ENERGY, MAX_POWER
from failure_analysis import fuel_cell_wear

# ---- Battery ----
BATTERY = 1.6                   # kWh, same as the Mirai [1]
VOLTS, OHM = 277, 0.44          # battery voltage and resistance (practice_extract.py)
MAX_GIVE = 29                   # kW, most the Mirai battery gave [3]
MAX_TAKE = 31                   # kW, most it took [3]
LOW, TARGET, HIGH = 40, 60, 80  # % charge, our choice

# ---- Rule settings (hybrid_tune.py) ----
AVERAGE_TIME = 60               # seconds
CORRECTION = 0.25               # kW for every 1% away from the target


def power_needed(t, v):
    """Electric power the car needs (kW). Negative = braking energy coming in."""
    a = np.gradient(v, t)
    P_wheels = ((A + B * v + C * v**2) * (v > 0) + m * a) * v / 1000
    return np.where(P_wheels > 0, P_wheels / drive_eff, P_wheels * regen_eff) + P_accessories


class Rules:
    """Rules 1 and 2. Gives the fuel cell power we would like."""
    def __init__(self, average_time=AVERAGE_TIME, correction=CORRECTION):
        self.average_time, self.correction = average_time, correction
        self.average = None

    def choose(self, need, charge):
        if self.average is None:
            self.average = need
        self.average += (need - self.average) / self.average_time     # running average
        return self.average + self.correction * (TARGET - charge)


def drive_once(need, manager, charge):
    """Drive the trip once, second by second."""
    energy = BATTERY * charge / 100                     # kWh in the battery
    fuel_cell, battery, charges = [], [], []
    for P in need:
        wish = manager.choose(P, charge)
        # Rule 3: what can the battery do right now?
        give = MAX_GIVE if charge > LOW else 0
        take = MAX_TAKE if charge < HIGH else 0
        P_fc = min(max(wish, P - give), P + take)
        P_fc = min(max(P_fc, P_accessories), MAX_POWER)  # rule 4: always on
        P_bat = max(P - P_fc, -take)                     # the brakes waste any extra
        # Battery current from its power. Heat lost = current^2 x resistance,
        # so high power wastes more energy than low power.
        amps = (VOLTS - np.sqrt(VOLTS**2 - 4 * OHM * P_bat * 1000)) / (2 * OHM)
        energy -= VOLTS * amps / 1000 / 3600
        charge = energy / BATTERY * 100
        fuel_cell.append(P_fc)
        battery.append(P_bat)
        charges.append(charge)
    return np.array(fuel_cell), np.array(battery), np.array(charges)


def drive(t, v, make_manager=Rules):
    """Repeat the trip until the battery ends with the charge it started with.
    Then no energy is borrowed from the battery, and the comparison is fair."""
    need = power_needed(t, v)
    start = TARGET
    for _ in range(100):
        fuel_cell, battery, charges = drive_once(need, make_manager(), start)
        if abs(charges[-1] - start) < 0.01:
            break
        start = charges[-1]
    return need, fuel_cell, battery, charges, start


if __name__ == "__main__":
    t, v = load_udds()
    distance = v.sum() / 1000
    need, P_fc, P_bat, charge, start = drive(t, v)
    P_only, _ = fuel_cell_power(t, v)                   # fuel-cell-only car

    grams = lambda P: hydrogen_kW(P).sum() / H2_ENERGY
    h2, h2_only = grams(P_fc), grams(P_only)
    w, w_only = fuel_cell_wear(P_fc), fuel_cell_wear(P_only)

    table = np.column_stack([t, v, need, P_fc, P_bat, charge])
    np.savetxt(PROJECT / "04_results/tables/hybrid_rules_city_cycle.csv", table, fmt="%.4f",
               delimiter=",", comments="",
               header="time_s,speed_mps,power_needed_kW,fuel_cell_kW,battery_kW,battery_charge_pct")

    # ---- Results ----
    print("                               Fuel cell only    Hybrid")
    print(f"Hydrogen per trip (g)          {h2_only:14.1f} {h2:9.1f}   ({(h2 / h2_only - 1) * 100:.0f}%)")
    print(f"Hydrogen energy (Wh/km)        {h2_only * H2_ENERGY / 3.6 / distance:14.0f} {h2 * H2_ENERGY / 3.6 / distance:9.0f}")
    print(f"Highest fuel cell power (kW)   {P_only.max():14.1f} {P_fc.max():9.1f}")
    print(f"Fastest rise in 1 second (kW)  {np.diff(P_only).max():14.1f} {np.diff(P_fc).max():9.1f}")
    print(f"Full load changes              {w_only['load_changes']:14.1f} {w['load_changes']:9.1f}   ({(w['load_changes'] / w_only['load_changes'] - 1) * 100:.0f}%)")
    print(f"Wear while driving (0.001 %)   {(w_only['load'] + w_only['idle'] + w_only['high']) * 1000:14.2f} {(w['load'] + w['idle'] + w['high']) * 1000:9.2f}")
    total, total_only = [sum(x[k] for k in ("load", "idle", "high", "start")) * 1000 for x in (w, w_only)]
    print(f"Total wear with one start      {total_only:14.2f} {total:9.2f}   ({(total / total_only - 1) * 100:.0f}%)")
    print(f"City range, 5 kg (km)          {5000 / h2_only * distance:14.0f} {5000 / h2 * distance:9.0f}")
    print(f"\nBattery charge: start {start:.1f}%, end {charge[-1]:.1f}%, lowest {charge.min():.1f}%, highest {charge.max():.1f}%")
    print(f"Battery peak  : {P_bat.max():.1f} kW giving, {-P_bat.min():.1f} kW taking")
    print("\nHypothesis check")
    print(f"  1. At least 20% less hydrogen  : {'PASS' if h2 <= 0.8 * h2_only else 'FAIL'}")
    print(f"  2. At most half the load changes: {'PASS' if w['load_changes'] <= 0.5 * w_only['load_changes'] else 'FAIL'}")

    # ---- Graph ----
    fig, ax = plt.subplots(3, 1, figsize=(9, 7.5), sharex=True, layout="constrained")
    ax[0].plot(t, P_only, color="silver", lw=1, label="Fuel cell only")
    ax[0].plot(t, P_fc, color="tab:green", lw=2, label="Fuel cell in the hybrid")
    ax[0].set(ylabel="Fuel cell power (kW)", ylim=(0, 65),
              title="Hybrid with simple rules: the fuel cell runs smoothly")
    ax[0].legend(loc="upper right", ncols=2, frameon=False)
    ax[1].fill_between(t, P_bat, 0, where=P_bat > 0, step="mid", color="tab:blue", label="Giving power")
    ax[1].fill_between(t, P_bat, 0, where=P_bat < 0, step="mid", color="tab:orange", label="Charging")
    ax[1].set(ylabel="Battery power (kW)", ylim=(-42, 52))
    ax[1].legend(loc="upper right", ncols=2, frameon=False)
    ax[2].plot(t, charge, color="tab:blue")
    ax[2].axhline(LOW, color="grey", ls=":")
    ax[2].axhline(HIGH, color="grey", ls=":")
    ax[2].set(ylabel="Battery charge (%)", xlabel="Time (s)", ylim=(35, 85), xlim=(0, t[-1]))
    for x in ax:
        x.grid(alpha=0.3)
    fig.savefig(PROJECT / "04_results/figures/hybrid_rules_city_cycle.png", dpi=200)
    plt.show()
