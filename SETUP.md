# Setup guide

Follow these steps once on your own PC.

## 1. Get the project
Install [Git](https://git-scm.com/downloads) and [Python](https://www.python.org/downloads/) (3.10 or newer). Then open a terminal and run the line below. Copy the repo address from the green **Code** button on GitHub.

    git clone <repo address>
    cd FCHEV_Major_Project

## 2. Install the Python packages (Windows)

    python -m venv .venv
    .venv\Scripts\python -m pip install -r 03_code\requirements.txt

## 3. Check that it works

    .venv\Scripts\python 03_code\car_power.py

It should print a peak power of **40.8 kW**. This script needs no dataset download.

## 4. Download the datasets
These are too large for GitHub (about 1.1 GB together). Keep the file names exactly as shown, and do not unzip or edit them.

| Data | Where to get it | Save in | File |
|---|---|---|---|
| Toyota Mirai lab tests (777 MB) | https://www.anl.gov/node/279866 (Data and Reports box) | `02_data/raw/fuel_cell_mirai/` | `2016 Toyota Mirai.zip` |
| BMW i3 real trips (37 MB) | https://ieee-dataport.org/open-access/battery-and-heating-data-real-driving-cycles (free account needed) | `02_data/raw/ev_bmw_i3/` | `Measurement Data.zip` |

`Simulation Data.zip` on the BMW page (315 MB) is optional. We do not use it at present.

The city drive cycle is already in the repo. So is `02_data/processed/mirai_city_test.csv`, the one Mirai test we use, so you only need the big Mirai zip if you want to run `mirai_extract.py` again.

## 5. Download the papers
Save them in `01_references/papers/`.

| No. | Link | Save as |
|---|---|---|
| [1] | https://www.osti.gov/servlets/purl/1606353 | `01_argonne_mirai_2020.pdf` |
| [1] journal version | https://doi.org/10.1016/j.ijhydene.2019.10.150 (may need DTU login) | `01_argonne_mirai_2020_journal.pdf` |
| [5] | https://hal.science/hal-03359956 | `05_pahon_fuel_cell_ageing_2021.pdf` |
| [6] | https://doi.org/10.1016/j.dib.2021.106775 | `06_zuo_durability_data_2021.pdf` |
| [7] | https://media.toyota.co.uk/wp-content/uploads/sites/5/pdf/210223M-Mirai-Tech-Spec.pdf | `07_toyota_mirai_specs.pdf` |
| [11] | https://pmc.ncbi.nlm.nih.gov/articles/PMC9763490/ | `11_chandran_ramp_rate_2022.pdf` |
| [12] | https://doi.org/10.1016/j.ijhydene.2008.04.048 (may need DTU login) | `12_pei_fuel_cell_lifetime_2008.pdf` |
| [13] | https://doi.org/10.3390/app132413057 | `13_ragab_fchev_review_2023.pdf` |

## 6. Other software
- MATLAB with Simulink, for `05_simulink`
- Blender, for `06_blender`

## Working together

    git pull                      (before you start)
    git add .
    git commit -m "what you changed"
    git push                      (when you finish)

Git cannot merge Word and Excel files. Only one person should edit `sources_and_values.xlsx` or a `.docx` file at a time, so tell the group first.
