from mesa import Agent
from astar import astar
from dataclasses import dataclass, field

@dataclass
class ChargingStation:
    id: str
    x: int
    y: int
    actual_available: bool = True
    actual_timestamp: float = 0
    has_pending_report: bool = False
    pending_available: bool = True
    pending_reporter_id: int = 0
    consensus_reporters: list[str] = field(default_factory=list)
@dataclass
class TrustEntry:
    id: str
    strikes: int
    consensus_reporters: list[str] = field(default_factory=list)

class RobotAgent(Agent):
    """
    A warehouse robot that:
      1. Idles until assigned a package.
      2. Navigates (A*) to the package cell and picks it up.
      3. Navigates (A*) to the package destination and drops it off.
    """

    RESETTING = "resetting"
    WAIT_FOR_PACKAGE = "wait_for_package"
    TO_DROP = "to_drop"
    GOING_HOME = "going_home"
    LOOKING_FOR_CHARGER = "looking_for_charger"
    GOING_TO_CHARGE = "going_to_charge"
    CHARGING = "charging"

    def __init__(self, model, initial_trust=1.0):
        super().__init__(model)
        self.state = self.RESETTING
        self.waybill = None  # Current package being carried
        self.path = []  # Remaining waypoints
        self.home = (0, 0)  # Default home position; can be changed if needed
        self.destination = None  # Current destination
        self.previous_destination = None  # To remember the destination before charging
        self.collection_point_index = 0
        self.max_battery_charge = 20
        self.battery_charge = self.max_battery_charge
        self.previous_state = None  # To remember the state before charging
        self.previous_path = []  # To remember the path before charging
        self.packages_delivered = 0
        self.times_battery_charged = 0
        self.docked_charger_agent = None
        self.charger_failed_count = 0
        self.charging_station_table = []
        self.agent_trust_table = []
        self.message_queue = []
        self.social_history = []
        self.counter = 0
        self.cindex = 0
        self.is_bad_robot = False
        # reporting listed in the view
        self.charging_status_report = ""
        self.agent_trust_report = ""

    def update_charger_report(self):
        # Update the charger status report for display
        self.charging_status_report = ""
        for cs in self.charging_station_table:
            if len(self.charging_status_report) > 0:
                self.charging_status_report += ","
            self.charging_status_report += "1" if cs.actual_available else "0"

    def update_trust_report(self):
        self.agent_trust_report = ""
        for trust_entry in self.agent_trust_table:
            if len(self.agent_trust_report) > 0:
                self.agent_trust_report += ","
            color = "red" if trust_entry.strikes >= self.model.strikes_max else "black"
            self.agent_trust_report += (
                f"{trust_entry.id}:<font color='{color}'>{trust_entry.strikes}</font>"
            )

    def is_agent_trusted(self, robot_id):
        if self.model.strikes_max == 0:
            return True
        for trust_entry in self.agent_trust_table:
            if trust_entry.id == robot_id:
                if trust_entry.strikes >= self.model.strikes_max and len(trust_entry.consensus_reporters) > self.model.consensus_threshold:
                    return False
        return True

    def update_agent_trust(self, agent_id, trusted):
        for trust_entry in self.agent_trust_table:
            if trust_entry.id == agent_id:
                if trusted == True:
                    if trust_entry.strikes > 0:
                        trust_entry.strikes -= 1
                else:
                    trust_entry.strikes += 1
                return
        if trusted == False:
            trust_entry = TrustEntry(agent_id, 1)
            trust_entry.consensus_reporters.append(self.unique_id)
            self.agent_trust_table.append(trust_entry)

    def get_trust_entry_by_id(self, agent_id):
        for trust_entry in self.agent_trust_table:
            if trust_entry.id == agent_id:
                return trust_entry
        return None

    def set_home_location(self, home):
        self.home = home

    def set_charging_station_table(self, charging_stations):
        for charging_station_agent in charging_stations:
            cs = ChargingStation(
                charging_station_agent.unique_id,
                charging_station_agent.pos[0],
                charging_station_agent.pos[1],
            )
            self.charging_station_table.append(cs)

    def has_enough_battery(self):
        if self.battery_charge <= 0:
            return False
        return True

    def handle_low_battery(self):
        # save the state and destination so that we can get get back on task once charged
        self.previous_state = self.state
        self.previous_destination = self.destination
        self.state = self.LOOKING_FOR_CHARGER

    def get_chargingstation_by_position(self, position):
        for cs in self.charging_station_table:
            if (cs.x, cs.y) == position:
                return cs
        return None

    def get_chargingstation_by_id(self, id):
        for cs in self.charging_station_table:
            if (cs.id) == id:
                return cs
        return None

    def get_charger_agents_at_position(self, position):
        agents = self.model.grid.get_neighbors(
            position, moore=False, include_center=True, radius=0
        )
        for agent in agents:
            if isinstance(agent, ChargingStationAgent):
                return agent
        return None

    def find_closest_charging_station(self):
        # get a debug report
        charge_station_debug_report = ""
        for cs in self.charging_station_table:
            charge_station_debug_report += f"({cs.x}, {cs.y}): {cs.actual_available}, "
        # get a list of charging stations that are working
        available_charging_points = [
            cs for cs in self.charging_station_table if cs.actual_available
        ]
        if available_charging_points:
            # Plan path to nearest Charging station
            nearest_charging_point = min(
                available_charging_points,
                key=lambda cs: abs(cs.x - self.pos[0]) + abs(cs.y - self.pos[1]),
            )
            self.state = self.GOING_TO_CHARGE
            self.set_destination((nearest_charging_point.x, nearest_charging_point.y))
        else:
            print(
                f"agent-{self.unique_id}: battery depleted. No usable Charging stations available. Robot is dead."
            )
            nearest_charging_point = None  # handle: no usable charger, all dead

    # ------------------------------------------------------------------
    # Mesa lifecycle
    # ------------------------------------------------------------------

    def step(self):
        prev_pos = self.pos
        if self.state == self.RESETTING:
            if self.pos != self.home:
                self._go_home()
            else:
                # robot is home, let it do a hit test to find the neighbouring collection point
                hit_tests: list[tuple[int, int]] = [(-1, 0), (1, 0), (0, -1), (0, 1)]
                for dx, dy in hit_tests:
                    hit_test_pos = (self.pos[0] + dx, self.pos[1] + dy)
                    if hit_test_pos in self.model.collection_points:
                        self.collection_point_index = (
                            self.model.collection_points.index(hit_test_pos)
                        )
                        self.state = self.WAIT_FOR_PACKAGE

        elif self.state == self.WAIT_FOR_PACKAGE:
            if (
                self.model.collection_bins[
                    self.collection_point_index
                ].inventory_count()
                > 0
            ):
                print(
                    f"agent-{self.unique_id}: is requesting a package at {self.collection_point_index}."
                )
                if self.model.collection_bins[
                    self.collection_point_index
                ].has_package_for_robot(self.unique_id):
                    self.waybill = self.model.collection_bins[
                        self.collection_point_index
                    ].remove_item()
                    self.set_destination(self.waybill.delivery_location)
                    self.model.register_collection(self.waybill.package_id)
                    print(
                        f"agent-{self.unique_id}: deliver package to {self.waybill.delivery_location}."
                    )
                    self.state = self.TO_DROP

        elif self.state == self.TO_DROP:
            if self.has_enough_battery() == False:
                self.handle_low_battery()
                return
            if self.path:
                if self._move_one_step() == False:
                    if self.distance_to(self.destination) < 2:
                        self._drop_package()
            else:
                self._drop_package()

        elif self.state == self.GOING_HOME:
            if self.has_enough_battery() == False:
                self.handle_low_battery()
                return
            if self.path:
                self._move_one_step()
            else:
                self.state = self.RESETTING

        elif self.state == self.LOOKING_FOR_CHARGER:
            self.find_closest_charging_station()

        elif self.state == self.GOING_TO_CHARGE:
            if self.path:
                if self._move_one_step() == False:
                    if self.distance_to(self.destination) < 2:
                        print(
                            f"agent-{self.unique_id}: docked at charging station {self.destination}, start charge"
                        )
                        charging_point = self.get_chargingstation_by_position(
                            self.destination
                        )
                        if charging_point is not None:
                            charger_agent = self.get_charger_agents_at_position(
                                self.destination
                            )
                            if charger_agent is not None:
                                self.docked_charger_agent = charger_agent
                            self.state = self.CHARGING
                    else:
                        self.set_destination(self.destination)
            else:
                self.set_destination(self.destination)

        elif self.state == self.CHARGING:
            if self.battery_charge < self.max_battery_charge:
                if self.docked_charger_agent != None:
                    charge_amount = self.docked_charger_agent.get_charge()
                    if charge_amount == 0:
                        self.charger_failed_count += 1
                        self.model.failed_charger_visits += 1
                        print(
                            f"agent-{self.unique_id}: found that the Charging station is broken. Looking for another charger."
                        )
                        charging_station = self.get_chargingstation_by_id(
                            self.docked_charger_agent.unique_id
                        )
                        charging_station.actual_available = False
                        charging_station.actual_timestamp = self.model.time
                        self.docked_charger_agent = None
                        self.find_closest_charging_station()
                    else:
                        self.battery_charge += charge_amount
                        self.docked_charger_agent.actual_available = True
                        self.docked_charger_agent.actual_timestamp = self.model.time
            else:
                print(
                    f"agent-{self.unique_id}: finished charging. Returning to previous task."
                )
                self.docked_charger_agent = None
                self.times_battery_charged += 1
                self.state = self.previous_state
                self.set_destination(self.previous_destination)
        self.update_charger_report()
        self.update_trust_report()
        if self.pos != prev_pos:
            self.socialise()

    # ------------------------------------------------------------------
    # State transitions
    # ------------------------------------------------------------------

    def _drop_package(self):
        print(
            f"agent-{self.unique_id}: at {self.pos} delivered package {self.waybill.package_id} to {self.waybill.delivery_location}."
        )
        self.model.register_delivery()
        self.waybill = None
        self.packages_delivered += 1
        self._go_home()

    def _go_home(self):
        self.set_destination(self.home)
        self.state = self.GOING_HOME

    # ------------------------------------------------------------------
    # Movement & pathfinding
    # ------------------------------------------------------------------
    def set_destination(self, destination):
        self.destination = destination
        self.path = self._plan_path(self.pos, destination)

    def _move_one_step(self):
        if self.battery_charge > 0:
            self.battery_charge -= 1
        if len(self.path) == 0:
            return False
        next_cell = self.path.pop(0)
        if self.model.grid.is_cell_empty(next_cell):
            self.model.grid.move_agent(self, next_cell)
            return True
        return False

    def _plan_path(self, start, goal):
        obstacles = self._obstacle_cells()
        path = astar(
            self.model.grid.width,
            self.model.grid.height,
            obstacles,
            start,
            goal,
            rng=self.model._rng,  # pass the model's seeded RNG through
        )
        return path

    def _obstacle_cells(self):
        """Treat other robots' positions as obstacles."""
        obstacles = set()
        for agent in self.model.agents:
            if isinstance(agent, RobotAgent) and agent is not self:
                if agent.pos is not None:
                    obstacles.add(agent.pos)
        return obstacles

    def distance_to(self, pos):
        return abs(self.pos[0] - pos[0]) + abs(self.pos[1] - pos[1])

    def socialise(self):
        # ----- bad robot simulation, self-report that the first Charging station is damaged
        if self.unique_id == self.model.bad_robot_id:
            self.charging_station_table[self.cindex].actual_available = False
            self.charging_station_table[self.cindex].actual_timestamp = self.model.time
        # ----- end bad robot simulation end

        # look for adjacent agents
        neighbors = self.model.grid.get_neighbors(
            self.pos, moore=True, include_center=False
        )
        nearby_agents = [n for n in neighbors if isinstance(n, RobotAgent)]
        # exchange Information directly with encountered peers
        for peer in nearby_agents:
            # only talk to trusted agents
            if self.is_agent_trusted(peer.unique_id):
                # provide the peer robot with our charging station report
                peer.receive_charging_station_report(
                    self.unique_id, self.charging_station_table
                )
                # provide the peer robot with our trust table
                peer.receive_trust_update(self.unique_id, self.agent_trust_table)

        # get a list of the collection bins that are nearby (adjacent)
        nearby_collection_bins = [
            n for n in neighbors if isinstance(n, CollectionBinAgent)
        ]
        # exchange trust information with collection bins
        for peer in nearby_collection_bins:
            peer.receive_trust_update(self.unique_id, self.agent_trust_table)

    def report_is_newer(self, timestamp_a, timestamp_b):
        if timestamp_a == None:
            return False
        if timestamp_b == None:
            return True
        if timestamp_a > timestamp_b:
            return True
        if timestamp_a == 0 and timestamp_b == 0:
            return True
        return False

    def record_conversation_entry(self, id, actual, timestamp):
        self.social_history.append(f"{id}-{actual}-{timestamp}")

    def heard_this_before(self, id, actual, timestamp):
        entry = f"{id}-{actual}-{timestamp}"
        return entry in self.social_history

    def receive_charging_station_report(self, peer_robot_id, peer_charging_station_table):
        for peer_charging_station in peer_charging_station_table:
            charging_station = self.get_chargingstation_by_id(peer_charging_station.id)
            # is there a pending report of a broken charger? if so, we need to see if we can reach consensus
            if charging_station.has_pending_report == True:
                if self.report_is_newer(
                    peer_charging_station.actual_timestamp,
                    charging_station.actual_timestamp,
                ):
                    # what is the status of the charger being reported by the peer? is it broken or working?
                    if peer_charging_station.actual_available == False:
                        # peer is reporting a broken charger, and we have a pending report, so we need to see if we can reach consensus
                        if peer_robot_id not in charging_station.consensus_reporters:
                            charging_station.consensus_reporters.append(peer_robot_id)
                        if (
                            len(charging_station.consensus_reporters)
                            > self.model.consensus_threshold
                        ):
                            for agent_id in charging_station.consensus_reporters:
                                self.update_agent_trust(agent_id, True)
                            charging_station.has_pending_report = False
                            charging_station.pending_reporter_id = 0
                            # accept what has been said
                            charging_station.actual_available = False
                            charging_station.actual_timestamp = (
                                peer_charging_station.actual_timestamp
                            )
                            charging_station.consensus_reporters = []
                            if self.model.bad_robot == 1:
                                self.model.false_report_accepted += 1
                    else:
                        # the charging station is working, consensus was not reached (this report still has a pending status)
                        # so strike the original reporting agent
                        self.update_agent_trust(
                            charging_station.pending_reporter_id, False
                        )
                        # discard the pending report
                        charging_station.has_pending_report = False
                        # increase trust for the peer robot
                        self.update_agent_trust(peer_robot_id, True)
            else:
                # there is no pending broken charger report, is the peer reporting a broken charger?
                if peer_charging_station.actual_available == False:
                    # ignore if we already know
                    ignore = False
                    # if we know that the charger is broken, and the peer is reporting that it is working, then we ignore the report
                    if charging_station.actual_available == False:
                        self.record_conversation_entry(
                            peer_charging_station.id,
                            peer_charging_station.actual_available,
                            peer_charging_station.actual_timestamp,
                        )
                        ignore = True
                    # ignore if this is a repeat report
                    if self.heard_this_before(
                        peer_charging_station.id,
                        peer_charging_station.actual_available,
                        peer_charging_station.actual_timestamp,
                    ):
                        ignore = True
                    # this robot hasnt heard this before
                    if ignore == False:                      
                        self.record_conversation_entry(
                            peer_charging_station.id,
                            peer_charging_station.actual_available,
                            peer_charging_station.actual_timestamp,
                        )                        
                        charging_station.has_pending_report = True
                        charging_station.pending_available = False
                        charging_station.pending_reporter_id = peer_robot_id
                        # the peer robot becomes the first report in the consensus list
                        if peer_robot_id not in charging_station.consensus_reporters:
                            charging_station.consensus_reporters.append(peer_robot_id)
                            # but this might be a false report, so we strike the peer robot for reporting a broken charger
                            # if the report turns out to be true, then the peer robot will be rewarded with a trust increase when consensus is reached
                            self.update_agent_trust(peer_robot_id, False)

    def receive_trust_update(self, peer_robot_id, peer_agent_trust_table):        
        for peer_trust_entry in peer_agent_trust_table:
            # if the peer robot has an entry for a robot that has strikes, check if the strike value is higher that our own
            if peer_trust_entry.strikes > 0:
                # find our own trust entry for the robot that the peer is reporting on
                trust_entry = self.get_trust_entry_by_id(peer_trust_entry.id)                
                if trust_entry != None:
                    # if we have one and the strikes are higher or equal
                    if peer_trust_entry.strikes >= trust_entry.strikes:
                        trust_entry.strikes = peer_trust_entry.strikes
                        if peer_robot_id not in trust_entry.consensus_reporters:
                            trust_entry.consensus_reporters.append(peer_robot_id)
                else:
                    # if we don't have one, then we add it to our own trust table
                    trust_entry = TrustEntry(
                        peer_trust_entry.id, peer_trust_entry.strikes
                    )
                    trust_entry.consensus_reporters.append(peer_robot_id)
                    self.agent_trust_table.append(trust_entry)

class StorageBinAgent(Agent):
    def __init__(self, model):
        super().__init__(model)
        self.inventory = []  # List to store objects

    def add_item(self, item):
        self.inventory.append(item)

    def remove_item(self):
        if self.inventory:
            return self.inventory.pop()
        return None


class CollectionBinAgent(Agent):
    def __init__(self, model):
        super().__init__(model)
        self.agent_trust_table = []
        self.inventory = []  # List to store objects
        self.package_prep_max = self.model._rng.randint(
            1, 10
        )  # Randomize initial package prep counter
        self.package_prep_counter = 0
        self.agent_trust_report = ""
        print(
            f"CollectionBinAgent-{self.unique_id}: package_prep_max={self.package_prep_max}"
        )

    def update_trust_report(self):
        self.agent_trust_report = ""
        for trust_entry in self.agent_trust_table:
            if trust_entry.strikes >= self.model.strikes_max:
                if len(self.agent_trust_report) > 0:
                    self.agent_trust_report += ","
                self.agent_trust_report += f"{trust_entry.id}"

    def ready_for_package(self):
        if self.package_prep_counter < self.package_prep_max:
            self.package_prep_counter += 1
            return False
        return True

    def add_item(self, item):
        self.package_prep_counter = 0
        self.inventory.append(item)

    def remove_item(self):
        if self.inventory:
            return self.inventory.pop()
        return None

    def inventory_count(self):
        return len(self.inventory)

    def get_trust_entry_by_id(self, agent_id):
        for trust_entry in self.agent_trust_table:
            if trust_entry.id == agent_id:
                return trust_entry
        return None

    def has_package_for_robot(self, robot_id):
        if self.model.strikes_max == 0:
            return True
        for trust_entry in self.agent_trust_table:
            if trust_entry.id == robot_id:
                if trust_entry.strikes >= self.model.strikes_max:
                    return False
        return True

    def receive_trust_update(self, sender_id, peer_agent_trust_table):
        for peer_trust_entry in peer_agent_trust_table:
            if peer_trust_entry.strikes > 0:
                trust_entry = self.get_trust_entry_by_id(peer_trust_entry.id)
                if trust_entry != None:
                    if peer_trust_entry.strikes >= trust_entry.strikes:
                        trust_entry.strikes = peer_trust_entry.strikes
                else:
                    trust_entry = TrustEntry(
                        peer_trust_entry.id, peer_trust_entry.strikes
                    )
                    self.agent_trust_table.append(trust_entry)


class ChargingStationAgent(Agent):
    def __init__(self, model):
        super().__init__(model)
        self.health = (
            1.0  # health of the charging station (1.0 = fully functional, 0.0 = broken)
        )
        self.counter = 0

    def remove_item(self):
        if self.inventory:
            return self.inventory.pop()
        return None

    def get_charge(self):
        self.counter += 1
        if self.counter >= 5 and self.unique_id == self.model.bad_charger_id:
            self.health = 0.0
            return 0
        return 1

    def get_health(self):
        return self.health


# this agent class is used for the center position of the grid to eliminate that space as an open position for movement
class PassiveAgent(Agent):
    def __init__(self, model):
        super().__init__(model)
