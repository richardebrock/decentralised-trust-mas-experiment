import argparse
import sys
import os
import subprocess

# Allow running from any directory
sys.path.insert(0, os.path.dirname(__file__))

from model import WarehouseModel


def run_headless(steps, consensus, strikes, badrobot, brokencharger, seed):
    model = WarehouseModel(
        consensus_threshold=consensus,
        strikes_max=strikes,
        bad_robot=badrobot,
        broken_charger=brokencharger,
        seed=seed,
    )

    print(f"\nWarehouse Simulation — Mesa 3.5.1")
    print(f"Seed: {seed}\n")
    print(f"{'Step':>6}  {'Delivered':>9}  {'Pending':>7}")
    print("-" * 30)

    for i in range(1, steps + 1):
        model.step()        

    print("-" * 30)
    print(f"Final: {model.delivered_count} packages delivered in {steps} steps.\n")


# -----------------------------------------------------------------------
# Entry point
# -----------------------------------------------------------------------

parser = argparse.ArgumentParser(description="Warehouse Robot Simulation (Mesa 3.5.1)")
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
    help="0 = no broken charger, 1 = broken charger",
)
parser.add_argument("--seed", type=int, default=21644, help="Random seed (default: 21644)")
parser.add_argument("--viz", action="store_true", help="Launch Solara browser UI")

args = parser.parse_args()

if args.viz:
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
    )
