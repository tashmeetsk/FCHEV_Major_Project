# Mirai data: take one test out of the big zip and keep only the columns we need.
# Data: source [3], Argonne test 61712010 (city cycle driven twice, about 22 C).
# Run this once. The small file it makes is shared in the repo.
from pathlib import Path
from zipfile import ZipFile
import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]      # the main project folder
ZIP = PROJECT / "02_data/raw/fuel_cell_mirai/2016 Toyota Mirai.zip"
TEST = "2016 Toyota Mirai/Comprehensive Dataset/61712010 Test Data.txt"

# name in Argonne's file : short name we use
COLUMNS = {
    "Time__s_RawFacilities": "time_s",
    "Dyno_Spd__mph": "speed_mph",
    "Exhaust_Bag": "phase",
    "FC_Out_Power_Hioki_analog10hz__P2__kW": "fuel_cell_kW",
    "HVBatt_Power_Hioki_analog10hz__P1__kW": "battery_kW",
    "HVBatt_SOC_vsCAN3__per": "battery_charge_pct",
    "GaseousFuel_Low_Flow__gps": "hydrogen_gps",
}

with ZipFile(ZIP) as z:
    data = pd.read_csv(z.open(TEST), sep="\t", encoding="latin1",
                       usecols=list(COLUMNS), low_memory=False)

data = data[list(COLUMNS)].rename(columns=COLUMNS)
data.to_csv(PROJECT / "02_data/processed/mirai_city_test.csv", index=False)
print("Saved", len(data), "rows and", len(data.columns), "columns")
