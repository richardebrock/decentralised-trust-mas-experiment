import random
from mesa import Model
from mesa.space import MultiGrid
from mesa.datacollection import DataCollector
import solara
from mesa.visualization import SolaraViz, make_space_component, make_plot_component
from agents import RobotAgent, StorageBinAgent, CollectionBinAgent, ChargingPointAgent, PassiveAgent
from model import WarehouseModel

def agent_portrayal(agent):
  if isinstance(agent, RobotAgent):
    if agent.waybill != None:
      return {"color": "#ff0000", "size": 30, "marker": "o"}
    else:
      return {"color": "#cccccc", "size": 30, "marker": "o"}

  if isinstance(agent, StorageBinAgent):
    return {"color": "#8e44ad", "size": 60, "marker": "s"}

  if isinstance(agent, CollectionBinAgent):
    if len(agent.inventory) > 0:
      return {"color": "#ff0000", "size": 60, "marker": "s"}
    else:
      return {"color": "#cccccc", "size": 60, "marker": "s"}

  if isinstance(agent, ChargingPointAgent):
    return {"color": "#f39c12", "size": 60, "marker": "s"}

  if isinstance(agent, PassiveAgent):
    return {"color": "#444444", "size": 60, "marker": "s"}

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
  chart2  = make_plot_component("Delivered")

  viz = SolaraViz(model, components=[space, chart, chart2, AgentStatusPanel], name="Warehouse Robot Simulation")
  viz  # noqa — SolaraViz serves itself when run via `solara run`
  print("Run with:  solara run view.py")


import solara
from mesa.visualization.utils import update_counter

@solara.component
def AgentStatusPanel(model):
    update_counter.get()  # triggers a re-render on every model.step()
    rows = "".join(
        f"<tr><td>{agent.unique_id}</td><td>{getattr(agent, 'battery_charge', '-')} </td><td> {agent.pos} </td><td>{getattr(agent, 'times_battery_charged', '-')}</td><td> {getattr(agent, 'packages_delivered', '-')} </td><td>{getattr(agent, 'state', '-')} </td></tr>"
        for agent in model.agents if isinstance(agent, RobotAgent)
    )
    solara.Markdown(f"<br><br><table><tr><td><b>ID</b></td><td><b>Battery</b></td><td><b>Position</b></td><td><b>Charge Count</b></td><td><b>Delivered</b></td><td><b>Status</b></td></tr>{rows}</table>")