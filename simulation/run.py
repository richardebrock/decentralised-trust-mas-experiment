import argparse
import sys
import os
import csv
import subprocess
from importlib.metadata import version

# Allow running from any directory
sys.path.insert(0, os.path.dirname(__file__))

from model import WarehouseModel


def run_headless(
    steps, consensus, strikes, badrobot, brokencharger, seed, csvfilename
):
    model = WarehouseModel(
        consensus_threshold=consensus,
        strikes_max=strikes,
        bad_robot=badrobot,
        broken_charger=brokencharger,
        seed=seed
    )

    mesa_version = version("mesa")
    print("=" * 30)
    print(f"\nWarehouse Simulation — Mesa {mesa_version}\n")
    print("Parameters:")
    print(f"steps: {steps}")
    print(f"seed: {seed}")
    print(f"consensus: {consensus}")
    print(f"max strikes: {strikes}")
    print(f"bad robot: {badrobot}")
    print(f"broken charger: {brokencharger}\n")
    print(f"csvfilename: {csvfilename}")

    print("-" * 30)
    for i in range(1, steps + 1):
        model.step()
    print("-" * 30)    
    print(f"Final: {model.delivered_count} packages delivered in {steps} steps.\n")
    if badrobot == 1:
        print(f"Containment: {model.containment_step}")
        print(f"Falsely accused: {model.falsely_accused}")
        print(f"False report believed: {model.false_report_accepted}")
    output_dir = "../output"
    filename = os.path.join(output_dir, csvfilename)
    os.makedirs(output_dir, exist_ok=True)        
    file_exists = os.path.isfile(filename) and os.path.getsize(filename) > 0
    # Open in append mode ('a')
    with open(filename, mode="a", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        # Write header if file is newly created / empty
        if not file_exists:
            writer.writerow(
                ["steps","seed","consensus","max_strikes","bad_robot","bad_charger", "delivered_count", "containment_step", "falsely_accused", "false_report_accepted", "failed_charger_visits"]
            )
        # Append the current row
        writer.writerow(
            [steps, seed, consensus, strikes, badrobot, brokencharger, model.delivered_count, model.containment_step, model.falsely_accused, model.false_report_accepted, model.failed_charger_visits]
        )
    if model.bad_robot:
        print(f"Containment occurred at step {model.containment_step}.")
        filename = os.path.join(output_dir, f"containment_history.csv")
        file_exists = os.path.isfile(filename) and os.path.getsize(filename) > 0
        with open(filename, mode="a", newline="", encoding="utf-8") as csv_file:
            writer = csv.writer(csv_file)
            # Write header if file is newly created / empty
            if not file_exists:
                writer.writerow(
                    ["seed","consensus","max_strikes","first_step","last_step"]
                )
            first_entry = model.containment_history[0] if model.containment_history else None
            last_entry = model.containment_history[-1] if model.containment_history else None
            first_step = first_entry[0] if first_entry else 0
            last_step = last_entry[0] if last_entry else 0
            writer.writerow([model._seed,model.consensus_threshold, model.strikes_max, first_step, last_step])

# -----------------------------------------------------------------------
# Entry point
# -----------------------------------------------------------------------

mesa_version = version("mesa")
parser = argparse.ArgumentParser(
    description=f"Warehouse Robot Simulation (Mesa {mesa_version})"
)
parser.add_argument(
    "--steps", type=int, default=50, help="Steps to simulate (default: 50)"
)
parser.add_argument(
    "--consensus", type=int, default=3, help="Consensus threshold (default: 3)"
)
parser.add_argument(
    "--strikes", type=int, default=3, help="Maximum strikes (default: 3)"
)
parser.add_argument(
    "--badrobot", type=int, default=0, help="0 = no bad robot, 1 = bad robot"
)
parser.add_argument(
    "--brokencharger",
    type=int,
    default=0,
    help="0 = working, 1 = broken",
)
parser.add_argument(
    "--seed", type=int, default=21644, help="Random seed (default: 21644)"
)
parser.add_argument(
    "--csvfilename", type=str, default="results.csv", help="Output file name for csv (headless only)"
)
parser.add_argument("--viz", action="store_true", help="Launch Solara browser UI")

args = parser.parse_args()

if args.viz:
    print(args)
    print("Launching Solara visualization...")
    try:
        subprocess.run(["solara", "run", "view.py"], check=True)
    except FileNotFoundError:
        print(
            "Error: 'solara' command not found. Make sure solara is installed in your environment."
        )
    except subprocess.CalledProcessError as e:
        print(f"Solara server exited with error: {e}")
else:
    run_headless(
        args.steps,
        args.consensus,
        args.strikes,
        args.badrobot,
        args.brokencharger,
        args.seed,
        args.csvfilename
    )
