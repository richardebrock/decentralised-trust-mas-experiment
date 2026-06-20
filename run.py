import argparse
import sys
import os

# Allow running from any directory
sys.path.insert(0, os.path.dirname(__file__))

from model import WarehouseModel

def run_headless(width, height, n_robots, n_packages, steps, seed):
    model = WarehouseModel(
        width=width,
        height=height,
        n_robots=n_robots,
        n_packages=n_packages,
        seed=seed,
    )

    print(f"\nWarehouse Simulation — Mesa 3.5.1")
    print(f"Grid: {width}x{height} | Robots: {n_robots} | Initial packages: {n_packages}")
    print(f"Seed: {seed}\n")
    print(f"{'Step':>6}  {'Delivered':>9}  {'Pending':>7}")
    print("-" * 30)

    for i in range(1, steps + 1):
        model.step()
        pending = len(model._unclaimed_packages)
        print(f"{i:>6}  {model.delivered_count:>9}  {pending:>7}")

    print("-" * 30)
    print(f"Final: {model.delivered_count} packages delivered in {steps} steps.\n")


def run_viz(width, height, n_robots, n_packages):
    try:
        from mesa.visualization import SolaraViz, make_space_component, make_plot_component
        from agents import RobotAgent, PackageAgent

        def agent_portrayal(agent):
            if isinstance(agent, RobotAgent):
                color = {
                    "idle":      "#4a90d9",   # blue
                    "to_pickup": "#f5a623",   # orange
                    "to_drop":   "#7ed321",   # green
                }.get(agent.state, "grey")
                return {"color": color, "size": 30, "marker": "o"}

            if isinstance(agent, PackageAgent):
                return {"color": "#e74c3c", "size": 20, "marker": "s"}

        model = WarehouseModel(
            width=width, height=height,
            n_robots=n_robots, n_packages=n_packages,
        )

        space  = make_space_component(agent_portrayal)
        chart  = make_plot_component("Delivered")

        viz = SolaraViz(
            model,
            components=[space, chart],
            name="Warehouse Robot Simulation",
        )
        viz  # noqa — SolaraViz serves itself when run via `solara run`
        print("Run with:  solara run run.py")

    except ImportError:
        print("Solara not found. Install it with:  pip install solara")
        print("Then run:  solara run run.py")
        sys.exit(1)


# -----------------------------------------------------------------------
# Entry point
# -----------------------------------------------------------------------

if __name__ != "__main__":
    page = _make_page()   # ← what solara run looks for

# parser = argparse.ArgumentParser(
#     description="Warehouse Robot Simulation (Mesa 3.5.1)"
# )
# parser.add_argument("--width",     type=int,  default=20,    help="Grid width  (default: 20)")
# parser.add_argument("--height",    type=int,  default=20,    help="Grid height (default: 20)")
# parser.add_argument("--robots",    type=int,  default=5,     help="Number of robots (default: 5)")
# parser.add_argument("--packages",  type=int,  default=10,    help="Initial packages (default: 10)")
# parser.add_argument("--steps",     type=int,  default=50,    help="Steps to simulate (default: 50)")
# parser.add_argument("--seed",      type=int,  default=42,    help="Random seed (default: 42)")
# parser.add_argument("--viz",       action="store_true",      help="Launch Solara browser UI")

# args = parser.parse_args()

# if args.viz:
#     run_viz(args.width, args.height, args.robots, args.packages)
# else:
#     run_headless(
#         args.width, args.height,
#         args.robots, args.packages,
#         args.steps, args.seed,
#     )