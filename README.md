# Hydrogen-battery hybrid EV: Major Project-I

DTU, Electrical Engineering, VII semester, 2026-27

Team: Yash Prakash, Tashmeet Singh Katara, Vansh Aggarwal
Supervisor: Dr. Alka Singh. Co-supervisor: Prof. Kongan Aaryan

## What we are doing
We simulate three powertrains in the same car body: battery only, fuel cell only, and a hybrid with our own power management. We compare them on the same drive cycle.

## Folders
| Folder | What goes in it |
|---|---|
| 01_references | Source sheet, reference list, and paper PDFs in `papers` |
| 02_data/raw | Datasets exactly as downloaded. Never edit these. |
| 02_data/processed | Cleaned data made by our code |
| 03_code | Python scripts |
| 04_results | Graphs in `figures`, number tables in `tables` |
| 05_simulink | Simulink model of the hybrid |
| 06_blender | Blender file and rendered video |
| 07_report | Report outline and report |
| 08_presentation | Slides |

## Rules
1. No number goes into the code or report until it is in `01_references/sources_and_values.xlsx`.
2. Never edit a raw data file. Save cleaned data in `02_data/processed`.
3. Every graph in the report must come from a script in `03_code`.
4. File names use small letters and underscores, for example `ev_soc_udds.png`.

## First time here?
Follow `SETUP.md`. It covers installing Python packages and downloading the datasets and papers, which are not stored in this repo.

## How to run the code
    .venv\Scripts\python 03_code\car_power.py

## Progress
| Step | Status |
|---|---|
| 1. Setup | Done |
| 2. Problem statement | Draft ready in 07_report. Team to review. |
| 3. Data | Done. BMW i3 and Mirai graphs are in 04_results/figures. |
| 4. EV model | Done. Checked against 32 real BMW i3 trips. |
| 5. Fuel-cell-only model | Done. Checked against two real Mirai drives. |
| 6. Failure analysis | Done |
| 7. Hypothesis | Done. Written before any hybrid run, in 07_report/hypothesis.md. |
| 8. Hybrid and power management | Simple rules and first AI version done (03_code/ai_training.ipynb). Simulink to do. |
| 9. Comparison | To do |
| 10. Blender | To do |
| 11. Report and slides | BTP-1 report in 07_report/BTP1_report.docx. Slides are online. |
