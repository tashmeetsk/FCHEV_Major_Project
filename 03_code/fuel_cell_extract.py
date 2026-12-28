# Fuel cell data: take Argonne's fuel cell mapping tests out of the big zip.
# In the mapping tests the fuel cell was held at fixed power levels.
# We also take two normal drives, only to check our result later.
# Data: source [3], all tests at about 21 to 25 C.
# Run this once. The small file it makes is shared in the repo.
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]      # the main project folder
ZIP = PROJECT / "02_data/raw/fuel_cell_mirai/2016 Toyota Mirai.zip"
TESTS = [61712037, 61712049, 61712057,     # fuel cell mapping
         61712010, 61712046]               # check drives: city (UDDS) and WLTP

# name in Argonne's file : short name we use
COLUMNS = {
    "Time__s_RawFacilities": "time_s",
    "FC_Out_Power_Hioki_analog10hz__P2__kW": "output_kW",
    "GaseousFuel_Low_Flow__gps": "hydrogen_gps",
    "FC_air_compressor_motor_torque_EV__Nm": "torque_Nm",
    "FC_air_compressor_revolution_vsCAN3__rpm": "speed_rpm",
    "Pumps_H2_Water_Power_Hioki_analog10hz__P4__W": "pumps_W",
}

parts = []
with ZipFile(ZIP) as z:
    for test in TESTS:
        name = f"2016 Toyota Mirai/Comprehensive Dataset/{test} Test Data.txt"
        d = pd.read_csv(z.open(name), sep="\t", encoding="latin1",
                        usecols=list(COLUMNS), low_memory=False)
        d = d[list(COLUMNS)].rename(columns=COLUMNS)
        # The air compressor and pumps are part of the fuel cell system,
        # so we subtract the power they use. Motor power = torque x speed.
        compressor_kW = d.torque_Nm * d.speed_rpm * 2 * np.pi / 60 / 1000
        d["net_kW"] = d.output_kW - compressor_kW - d.pumps_W / 1000
        d.insert(0, "test", test)
        parts.append(d[["test", "time_s", "output_kW", "net_kW", "hydrogen_gps"]])

data = pd.concat(parts)
data.round(4).to_csv(PROJECT / "02_data/processed/fuel_cell_map.csv", index=False)
print("Saved", len(data), "rows and", len(data.columns), "columns")
