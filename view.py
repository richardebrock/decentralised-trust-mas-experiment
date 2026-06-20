import random
from mesa import Model
from mesa.space import MultiGrid
from mesa.datacollection import DataCollector
import solara
from mesa.visualization import SolaraViz, make_space_component, make_plot_component
from agents import RobotAgent, StorageBinAgent, CollectionBinAgent, ChargingPointAgent
from model import WarehouseModel

def agent_portrayal(agent):
  if isinstance(agent, RobotAgent):
    color = {
        "idle":      "#cccccc",   # blue
        "to_pickup": "#cccccc",   # orange
        "to_drop":   "#ff0000",   # green
    }.get(agent.state, "#cccccc")
    return {"color": color, "size": 25, "marker": "o"}

  if isinstance(agent, StorageBinAgent):
    return {"color": "#8e44ad", "size": 60, "marker": "s"}

  if isinstance(agent, CollectionBinAgent):
    if len(agent.inventory) > 0:
      return {"color": "#ff0000", "size": 60, "marker": "s"}
    else:
      return {"color": "#cccccc", "size": 60, "marker": "s"}

  if isinstance(agent, ChargingPointAgent):
    return {"color": "#f39c12", "size": 60, "marker": "s"}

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