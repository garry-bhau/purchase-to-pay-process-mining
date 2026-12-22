"""Run the whole project from the raw log to the dashboard, in the right order.

Before running: put BPI_Challenge_2019.xes in data/raw/ and install Graphviz.

Run from the project folder:  python src/run_all.py
"""
import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).parent

# Each step uses the results of the steps above it
STEPS = [
    "load_log.py",
    "check_totals.py",
    "make_data_dictionary.py",
    "clean_data.py",
    "data_quality_report.py",
    "build_model.py",
    "waiting_time_report.py",
    "process_mining_report.py",
    "process_maps.py",
    "run_compliance.py",
    "run_savings.py",
    "late_definition_report.py",
    "train_late_model.py",
    "export_powerbi.py",
    "dashboard_in_python.py",
]

for number, step in enumerate(STEPS, start=1):
    print(f"\n[{number}/{len(STEPS)}] {step}", flush=True)

    # check=True stops everything if a step fails, so no later step can use
    # wrong or missing data
    subprocess.run([sys.executable, str(SRC / step)], check=True)

print("\nEverything finished.")
