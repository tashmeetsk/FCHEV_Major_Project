"""
Step 5b: Fuel-cell-only car on the UDDS city cycle.

Same car body, same drive losses and same electronics as the EV.
Only the power source changes. There is no battery, so:
  - the fuel cell must make exactly the power needed, every second
  - braking energy has nowhere to go and is lost as heat in the brakes
Sources: car body [1], drive cycle [2], hydrogen curve from [3] and [1]
(fuel_cell_efficiency.py), hydrogen tank [7].
"""
import numpy as np
import matplotlib.pyplot as plt
from ev_model import PROJECT, load_udds, m, A, B, C, drive_eff, P_accessories

# ---- Fuel cell data (from fuel_cell_efficiency.py) ----
IDLE_H2 = 0.146                 # kW of hydrogen when idling
B_H2 = 1.513                    # hydrogen curve
C_H2 = 0.00984
H2_ENERGY = 119.96              # kJ in 1 g of hydrogen [1]
MAX_POWER = 90                  # kW, most the system can give [1]
TANK = 5000                     # g of hydrogen [7]


def hydrogen_kW(P):
    return IDLE_H2 + B_H2 * P + C_H2 * P**2


def fuel_cell_power(t, v):
    """Fuel cell power (kW) and braking power lost at the wheels (kW)."""
    a = np.gradient(v, t)
    P_wheels = ((A + B * v + C * v**2) * (v > 0) + m * a) * v / 1000
    driving = np.maximum(P_wheels, 0)
    braking = np.maximum(-P_wheels, 0)              # all lost as heat
    return driving / drive_eff + P_accessories, braking


if __name__ == "__main__":
    t, v = load_udds()
    P, braking = fuel_cell_power(t, v)
    H = hydrogen_kW(P)

    distance = v.sum() / 1000                       # km
    h2 = H.sum() / H2_ENERGY                        # g
    electricity = P.sum() / 3600                    # kWh
    h2_energy = H.sum() / 3600                      # kWh
    jump = np.diff(P)                               # change in one second

    # ---- Save every second, so any result can be checked by hand ----
    table = np.column_stack([t, v, P, H / H2_ENERGY, braking])
    np.savetxt(PROJECT / "04_results/tables/fuel_cell_city_cycle.csv", table, fmt="%.5f",
               delimiter=",", comments="",
               header="time_s,speed_mps,fuel_cell_kW,hydrogen_gps,braking_lost_kW")

    # ---- Results ----
    print(f"Distance                    : {distance:.2f} km")
    print(f"Highest fuel cell power     : {P.max():.1f} kW (limit {MAX_POWER} kW)")
    print(f"Electricity made            : {electricity:.2f} kWh")
    print(f"Hydrogen used               : {h2:.1f} g = {h2_energy:.2f} kWh")
    print(f"Hydrogen use                : {h2 / distance / 10:.2f} kg/100 km = {h2_energy * 1000 / distance:.0f} Wh/km")
    print(f"Average efficiency          : {electricity / h2_energy * 100:.0f} %")
    print(f"Braking energy lost         : {braking.sum() / 3600:.2f} kWh at the wheels")
    print(f"City range, 5 kg hydrogen   : {TANK / (h2 / distance):.0f} km")
    print(f"Fastest rise in 1 second    : {jump.max():.1f} kW")
    print(f"Fastest drop in 1 second    : {-jump.min():.1f} kW")
    print(f"Only running electronics    : {(P < P_accessories + 0.01).mean() * 100:.0f} % of the time")

    # ---- Graph ----
    fig, ax = plt.subplots(3, 1, figsize=(9, 7), sharex=True, layout="constrained")
    ax[0].plot(t, v * 3.6, color="black", lw=1)
    ax[0].set_ylabel("Speed (km/h)")
    ax[0].set_title("Fuel-cell-only car on the city cycle")
    ax[1].fill_between(t, P, 0, step="mid", color="tab:green", label="Fuel cell power")
    ax[1].fill_between(t, -braking, 0, step="mid", color="tab:red", label="Braking power lost as heat")
    ax[1].set_ylabel("Power (kW)")
    ax[1].set_ylim(-45, 75)
    ax[1].legend(loc="upper right", ncols=2, frameon=False)
    ax[2].plot(t, np.cumsum(H) / H2_ENERGY, color="tab:green")
    ax[2].set_ylabel("Hydrogen used (g)")
    ax[2].set_xlabel("Time (s)")
    for x in ax:
        x.grid(alpha=0.3)
        x.set_xlim(0, t[-1])
    fig.savefig(PROJECT / "04_results/figures/fuel_cell_city_cycle.png", dpi=200)
    plt.show()
