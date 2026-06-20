import random
from mesa import Model
from mesa.space import MultiGrid
from mesa.datacollection import DataCollector
import solara
from mesa.visualization import SolaraViz, make_space_component, make_plot_component
from agents import RobotAgent, PackageAgent, StorageBinAgent, CollectionBinAgent
from model import WarehouseModel

def agent_portrayal(agent):
  if isinstance(agent, RobotAgent):
    color = {
        "idle":      "#4a90d9",   # blue
        "to_pickup": "#f5a623",   # orange
        "to_drop":   "#7ed321",   # green
    }.get(agent.state, "grey")
    return {"color": color, "size": 30, "marker": "o"}

  if isinstance(agent, PackageAgent):
    return {"color": "#000", "size": 20, "marker": "s"}

  if isinstance(agent, StorageBinAgent):
    color = {
        "fulfillment": "#8e44ad",  # purple
        "returns":     "#f39c12",  # yellow
    }.get(agent.bin_type, "grey")
    return {"color": color, "size": 25, "marker": "D"}

  if isinstance(agent, CollectionBinAgent):
    return {"color": "#202020", "size": 25, "marker": "s"}

@solara.component
def Page():
  solara.Title("My Mesa Model")
  width = 400
  height = 400
  n_robots = 12
  n_packages = 0

  model = WarehouseModel(width=width, height=height, n_robots=n_robots, n_packages=n_packages)

  space  = make_space_component(agent_portrayal)
  chart  = make_plot_component("Delivered")

  viz = SolaraViz(model, components=[space, chart], name="Warehouse Robot Simulation")
  viz  # noqa — SolaraViz serves itself when run via `solara run`
  print("Run with:  solara run view.py")