"""
Step 4b: Battery-only EV on the UDDS city cycle.

Same car body as before. The battery is the only power source.
Sources: car body [1], drive cycle [2], drive efficiency from [3]
(drive_efficiency.py), battery loss from [4], battery size [10].
"""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

PROJECT = Path(__file__).resolve().parents[1]

# ---- Car data ----
m = 1928                        # weight, kg [1]
A, B, C = 143.8, 1.990, 0.4072  # road load [1]
drive_eff = 0.82                # battery to wheels (drive_efficiency.py)
regen_eff = 0.84                # wheels to battery (drive_efficiency.py)
P_accessories = 0.41            # kW, always on (drive_efficiency.py)
battery_eff = 0.99              # about 1% lost inside the battery [4]
battery_kWh = 60                # battery size [10]


def battery_power(t, v, m=m, A=A, B=B, C=C, P_hill=0):
    """Battery power in kW at every second. + = giving, - = charging.

    P_hill is only used when checking real trips; the city cycle is flat.
    """
    a = np.gradient(v, t)
    P_wheels = ((A + B * v + C * v**2) * (v > 0) + m * a) * v / 1000 + P_hill
    # Driving: the battery gives MORE than the wheels need (losses).
    # Braking: the battery gets back LESS than the wheels give (losses).
    P = np.where(P_wheels > 0, P_wheels / drive_eff, P_wheels * regen_eff)
    P = P + P_accessories
    return np.where(P > 0, P / battery_eff, P * battery_eff)


def load_udds():
    return np.loadtxt(PROJECT / "02_data/raw/drive_cycles/udds.csv",
                      delimiter=",", skiprows=1, unpack=True)


if __name__ == "__main__":
    t, v = load_udds()
    P = battery_power(t, v)

    distance = v.sum() / 1000                       # km
    energy_out = P[P > 0].sum() / 3600              # kWh
    energy_in = -P[P < 0].sum() / 3600              # kWh
    net = energy_out - energy_in
    use = net * 1000 / distance                     # Wh/km
    charge = 100 - np.cumsum(P) / 3600 / battery_kWh * 100   # %

    # ---- Save every second, so any result can be checked by hand ----
    table = np.column_stack([t, v, np.gradient(v, t), P, charge])
    np.savetxt(PROJECT / "04_results/tables/ev_city_cycle.csv", table, fmt="%.4f",
               delimiter=",", comments="",
               header="time_s,speed_mps,acceleration_mps2,battery_kW,battery_charge_pct")

    # ---- Results ----
    print(f"Distance                 : {distance:.2f} km")
    print(f"Highest battery power    : {P.max():.1f} kW")
    print(f"Highest charging power   : {-P.min():.1f} kW")
    print(f"Energy given             : {energy_out:.2f} kWh")
    print(f"Energy recovered         : {energy_in:.2f} kWh ({energy_in/energy_out*100:.0f}%)")
    print(f"Net energy used          : {net:.2f} kWh = {use:.0f} Wh/km")
    print(f"Battery charge at end    : {charge[-1]:.1f} %")
    print(f"City range, full battery : {battery_kWh * 1000 / use:.0f} km")

    # ---- Graph ----
    fig, ax = plt.subplots(3, 1, figsize=(9, 7), sharex=True, layout="constrained")
    ax[0].plot(t, v * 3.6, color="black", lw=1)
    ax[0].set_ylabel("Speed (km/h)")
    ax[0].set_title("Battery-only EV on the city cycle")
    ax[1].fill_between(t, P, 0, where=P > 0, step="mid", color="tab:blue", label="Giving power")
    ax[1].fill_between(t, P, 0, where=P < 0, step="mid", color="tab:orange", label="Charging (braking)")
    ax[1].set_ylabel("Battery power (kW)")
    ax[1].set_ylim(-35, 75)
    ax[1].legend(loc="upper right", ncols=2, frameon=False)
    ax[2].plot(t, charge, color="tab:blue")
    ax[2].set_ylabel("Battery charge (%)")
    ax[2].set_xlabel("Time (s)")
    for x in ax:
        x.grid(alpha=0.3)
        x.set_xlim(0, t[-1])
    fig.savefig(PROJECT / "04_results/figures/ev_city_cycle.png", dpi=200)
    plt.show()
