import random
from mesa import Model
from mesa.space import MultiGrid
from mesa.datacollection import DataCollector
import solara
from mesa.visualization import SolaraViz, make_space_component, make_plot_component
from mesa.visualization.utils import update_counter
from agents import (
    RobotAgent,
    StorageBinAgent,
    CollectionBinAgent,
    ChargingStationAgent,
    PassiveAgent,
)
from model import WarehouseModel
from importlib.metadata import version


def agent_portrayal(agent):
    if isinstance(agent, RobotAgent):
        if agent.is_bad_robot:
            return {
                "color": "#C62828",
                "size": 30,
                "marker": "o",
                "edgecolors": "black",
                "linewidths": 1,
            }
        if agent.waybill != None:
            return {
                "color": "#F2A93B",
                "size": 30,
                "marker": "o",
                "edgecolors": "black",
                "linewidths": 1,
            }
        else:
            return {
                "color": "#DDDDDD",
                "size": 30,
                "marker": "o",
                "edgecolors": "black",
                "linewidths": 1,
            }

    if isinstance(agent, StorageBinAgent):
        return {
            "color": "#3378C5",
            "size": 60,
            "marker": "s",
            "edgecolors": "black",
            "linewidths": 0,
        }

    if isinstance(agent, CollectionBinAgent):
        if len(agent.inventory) > 0:
            return {
                "color": "#F2A93B",
                "size": 60,
                "marker": "s",
                "edgecolors": "black",
                "linewidths": 1,
            }
        else:
            return {
                "color": "#FFFFFF",
                "size": 60,
                "marker": "s",
                "edgecolors": "black",
                "linewidths": 1,
            }

    if isinstance(agent, ChargingStationAgent):
        if agent.health > 0:
            return {
                "color": "#2E7D32",
                "size": 80,
                "marker": "d",
                "edgecolors": "#2E7D32",
                "linewidths": 1,
            }
        return {
            "color": "#C62828",
            "size": 80,
            "marker": "d",
            "edgecolors": "#C62828",
            "linewidths": 1,
        }

    if isinstance(agent, PassiveAgent):
        return {
            "color": "#444444",
            "size": 60,
            "marker": "s",
            "edgecolors": "black",
            "linewidths": 0,
        }


@solara.component
def Page():
    solara.Title("My Mesa Model")

    model_params = {
        "consensus_threshold": {
            "type": "SliderInt",
            "value": 3,
            "label": "Consensus",
            "min": 0,
            "max": 5,
            "step": 1,
        },
        "strikes_max": {
            "type": "SliderInt",
            "value": 3,
            "label": "Strikes",
            "min": 0,
            "max": 5,
            "step": 1,
        },
        "max_steps": {
            "type": "SliderInt",
            "value": 1000,
            "label": "Sim steps",
            "min": 100,
            "max": 3000,
            "step": 10,
        },
        "seed": {
            "type": "InputText",
            "value": 21640,
            "label": "Random Seed",
        },
        "bad_robot": {"type": "Checkbox", "value": False, "label": "Bad robot"},
        "broken_charger": {
            "type": "Checkbox",
            "value": False,
            "label": "Broken charger",
        },
    }

    model = WarehouseModel()
    space = make_space_component(agent_portrayal)
    chart1 = make_plot_component("Delivered")
    chart2 = make_plot_component("Failed Charger Visits")
    viz = SolaraViz(
        model,
        model_params=model_params,
        components=[space, AgentStatusPanel, chart1, chart2, StatisticsPanel],
        name="Warehouse Robot Simulation",
    )
    viz  # noqa — SolaraViz serves itself when run via `solara run`
    print("Run with:  solara run view.py")
    print(version("mesa"))


@solara.component
def StatisticsPanel(model):
    update_counter.get()  # triggers a re-render on every model.step()
    table = f"<table style='margin-top:20px'><tr><td>Deliveries:</td><td>{model.delivered_count}</td></tr><tr><td>Failed charges:</td><td>{model.failed_charger_visits}</td></tr><tr><td>Falsely accused:</td><td>{model.falsely_accused}</td></tr></table>"
    solara.Markdown(table)


@solara.component
def AgentStatusPanel(model):
    update_counter.get()  # triggers a re-render on every model.step()

    rows = ""
    for agent in model.agents:
        if isinstance(agent, RobotAgent):
            agent.update_charger_report()
            rows += f"<tr>"
            rows += f"<td>{agent.unique_id}</td>"
            rows += f"<td>{getattr(agent, 'battery_charge', '-')} </td>"
            rows += f"<td>{agent.pos} </td>"            
            rows += f"<td>{getattr(agent, 'charger_failed_count', '-')}</td>"
            rows += f"<td>{getattr(agent, 'packages_delivered', '-')} </td>"
            rows += f"<td>{getattr(agent, 'charging_status_report', '-')} </td>"
            rows += f"<td>{getattr(agent, 'agent_trust_report', '-')} </td>"
            rows += f"<td>{getattr(agent, 'state', '-')} </td>"
            rows += f"</tr>"

    table = f"<table><tr>"
    table += f"<td><b>ID</b></td>"
    table += f"<td><b>Battery</b></td>"
    table += f"<td><b>Position</b></td>"
    table += f"<td><b>Failed</b></td>"
    table += f"<td><b>Delivered</b></td>"
    table += f"<td><b>Chargers</b></td>"
    table += f"<td><b>Trust Table</b></td>"
    table += f"<td><b>Status</b></td>"
    table += f"</tr>"
    table += f"{rows}"
    table += f"</table>"    

    solara.Markdown(table)
