# Practice data for the hybrid. Takes two things out of the big Mirai zip:
#   1. speed of five other drives, to tune the hybrid without using our city test
#   2. how much the Mirai's small battery loses, and the most power it handles
# Data: source [3]. Run this once. The small file it makes is shared in the repo.
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]      # the main project folder
ZIP = PROJECT / "02_data/raw/fuel_cell_mirai/2016 Toyota Mirai.zip"
FILE = "2016 Toyota Mirai/Comprehensive Dataset/{} Test Data.txt"

PRACTICE = {"highway": 61712012, "wltp": 61712046, "us06": 61712018,
            "jc08": 61712041, "nedc": 61712043}
VOLT = "HVBatt_Volt_Hioki_analog10hz__U1__V"
AMP = "HVBatt_Curr_Hioki_analog10hz__I1__A"
CHARGE = "HVBatt_SOC_vsCAN3__per"
SPEED = "Dyno_Spd__mph"


def read(z, test, columns):
    return pd.read_csv(z.open(FILE.format(test)), sep="\t", encoding="latin1",
                       usecols=columns, low_memory=False)


with ZipFile(ZIP) as z:
    # ---- 1. Speeds, one value per second ----
    parts = []
    for name, test in PRACTICE.items():
        d = read(z, test, [SPEED])
        v = d[SPEED].groupby(d.index // 10).mean().values * 0.44704    # m/s
        v[v < 0.1] = 0
        parts.append(pd.DataFrame({"cycle": name, "time_s": range(len(v)), "speed_mps": v}))
    data = pd.concat(parts)
    data.round(3).to_csv(PROJECT / "02_data/processed/practice_cycles.csv", index=False)
    print("Saved", len(data), "seconds of driving from", len(PRACTICE), "tests")

    # ---- 2. Battery loss on the city test, and highest power in all tests ----
    # Voltage drops when current flows. The size of the drop gives the resistance.
    d = read(z, 61712010, [VOLT, AMP, CHARGE])
    d = d[d[VOLT] > 150]                            # skip moments when it is switched off
    X = np.column_stack([np.ones(len(d)), d[AMP], d[CHARGE]])
    fit = np.linalg.lstsq(X, d[VOLT], rcond=None)[0]
    ohm = abs(fit[1])
    volts = fit[0] + fit[2] * d[CHARGE].mean()      # voltage with no current flowing
    loss = (d[AMP]**2 * ohm).sum()                  # heat = current^2 x resistance
    moved = (d[VOLT] * d[AMP]).abs().sum()          # energy going in and out
    print(f"Battery voltage        : {volts:.0f} V")
    print(f"Battery resistance     : {ohm:.2f} ohm")
    print(f"Energy lost, each way  : {loss / moved * 100:.1f} %")

    high, low = 0, 0
    for test in [61712010, 61712038, 61712039, *PRACTICE.values()]:
        d = read(z, test, [VOLT, AMP])
        kW = (d[VOLT] * d[AMP] / 1000).rolling(10).mean()              # 1 s average
        high, low = max(high, kW.max()), min(low, kW.min())
    print(f"Most power given       : {high:.1f} kW")
    print(f"Most power taken       : {-low:.1f} kW")
