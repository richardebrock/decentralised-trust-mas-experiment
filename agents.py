import random
from mesa import Agent
from astar import astar
from dataclasses import dataclass

@dataclass
class ChargingPoint:
    x: int
    y: int
    health: float = 1.0          # this robot's own belief
    observed: bool = False        # has this robot visited it itself?

class RobotAgent(Agent):
    """
    A warehouse robot that:
      1. Idles until assigned a package.
      2. Navigates (A*) to the package cell and picks it up.
      3. Navigates (A*) to the package destination and drops it off.
    """

    RESETTING      = "resetting"
    WAIT_FOR_PACKAGE = "wait_for_package"
    TO_DROP   = "to_drop"
    GOING_HOME = "going_home"
    LOOKING_FOR_CHARGER = "looking_for_charger"
    GOING_TO_CHARGE = "going_to_charge"
    CHARGING = "charging"

    def __init__(self, model, initial_trust=1.0):
        super().__init__(model)
        self.state   = self.RESETTING
        self.waybill = None  # Current package being carried
        self.path    = []    # Remaining waypoints
        self.home = (0, 0)   # Default home position; can be changed if needed
        self.destination = None  # Current destination
        self.previous_destination = None  # To remember the destination before charging
        self.collection_point_index = 0        
        self.max_battery_charge = 20
        self.battery_charge = random.randrange(5, self.max_battery_charge)
        self.previous_state = None  # To remember the state before charging
        self.previous_path = []  # To remember the path before charging
        self.packages_delivered = 0
        self.times_battery_charged = 0

        self.counter = 0
        self.cindex = 0
       

    def set_home_location(self, home):
        self.home = home

    def set_charging_points(self, charging_points):
        self.charging_points = [ChargingPoint(x, y) for (x, y) in charging_points]

    def has_enough_battery(self):
        if self.battery_charge <= 0:            
            return False
        return True

    def handle_low_battery(self):
        # save the state and destination so that we can get get back on task once charged
        self.previous_state = self.state
        self.previous_destination = self.destination
        self.state = self.LOOKING_FOR_CHARGER

    def find_charger(self):              
        # get a debug report
        charge_station_report = ""
        for cp in self.charging_points:
            charge_station_report += f"({cp.x}, {cp.y}): {cp.health:.2f}, "
        print(f"Robot {self.unique_id} has the following charging stations available: {charge_station_report}")
        # get a list of charging stations that are working
        candidates = [cp for cp in self.charging_points if cp.health > 0]
        if candidates:
          # Plan path to nearest charging point
          nearest_charging_point = min(candidates,
              key=lambda cp: abs(cp.x - self.pos[0]) + abs(cp.y - self.pos[1])
          )
          self.state = self.GOING_TO_CHARGE          
          print(f"Robot {self.unique_id} battery depleted. Going to charge.")
          self.set_destination((nearest_charging_point.x, nearest_charging_point.y))            
        else:
          print(f"Robot {self.unique_id} battery depleted. No usable charging points available. Robot is dead.")
          nearest_charging_point = None  # handle: no usable charger, all dead        

    # ------------------------------------------------------------------
    # Mesa lifecycle
    # ------------------------------------------------------------------

    def step(self):
        if self.state == self.RESETTING:
            if self.pos != self.home:
                print(f"Robot {self.unique_id} is returning home to {self.home}.")
                self._go_home()
            else:
              # robot is home, let it do a hit test to find the neighbouring collection point
              hit_tests: list[tuple[int, int]] = [(-1, 0), (1, 0), (0, -1), (0, 1)]
              print(f"Robot {self.unique_id} testing nearby locations.")
              for dx, dy in hit_tests:
                hit_test_pos = (self.pos[0] + dx, self.pos[1] + dy)
                print(f"test point {hit_test_pos}")
                if hit_test_pos in self.model.collection_points:
                  print(f"Robot {self.unique_id} will collect from point {hit_test_pos}.")
                  self.collection_point_index = self.model.collection_points.index(hit_test_pos)
                  self.state = self.WAIT_FOR_PACKAGE

        elif self.state == self.WAIT_FOR_PACKAGE:
          if self.model.collection_bins[self.collection_point_index].inventory_count() > 0:
            print(f"Robot {self.unique_id} is claiming a package at {self.collection_point_index}.")
            self.waybill = self.model.collection_bins[self.collection_point_index].remove_item()            
            self.set_destination(self.waybill.delivery_location)
            self.model.register_collection(self.waybill.package_id)
            self.state = self.TO_DROP

        elif self.state == self.TO_DROP:
            if self.has_enough_battery() == False:
                self.handle_low_battery()
                return
            if self.path:
                if(self._move_one_step() == False):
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
            self.find_charger()
            
        elif self.state == self.GOING_TO_CHARGE:
            if self.path:
              if(self._move_one_step() == False):
                if self.distance_to(self.destination) < 2:
                  print(f"Robot {self.unique_id} reached charging point {self.pos}. Starting to charge.")
                  self.state = self.CHARGING
                else:
                  self.set_destination(self.destination)
            else:
              self.set_destination(self.destination)

        elif self.state == self.CHARGING:
            if self.battery_charge < self.max_battery_charge:
                self.battery_charge += 1
            else:
                print(f"Robot {self.unique_id} finished charging. Returning to previous task.")                
                self.times_battery_charged += 1
                self.state = self.previous_state
                self.set_destination(self.previous_destination)
        self.socialise()

    # ------------------------------------------------------------------
    # State transitions
    # ------------------------------------------------------------------
    
    def _drop_package(self):
        print(f"Robot {self.unique_id} at {self.pos} delivered package {self.waybill.package_id} to {self.waybill.delivery_location}.")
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
      # 1. Look for adjacent agents (Four-directional / Manhattan movement)
      # moore=False enforces the 4-directional grid requirement
      neighbors = self.model.grid.get_neighbors(self.pos, moore=False, include_center=False)
      peer_agents = [n for n in neighbors if isinstance(n, RobotAgent)]        
      # 2. Exchange Information directly with encountered peers
      for peer in peer_agents:
          # Prepare our own report payload to give to the peer
          # Deliver our report to the peer's queue/gating mechanism
          peer.receive_status_report(self.unique_id, self.charging_points)
      # bad robot simulation, self report that the first charging point is damaged
      if self.unique_id == 20:
          self.counter += 1
          if self.counter == 20:
            #self.counter = 0
            if self.cindex < len(self.charging_points):
              print(f"Robot {self.unique_id} is deciding that charging point {self.charging_points[self.cindex]} is damaged.")
              self.charging_points[self.cindex].health = 0
              self.cindex += 1
    
    def receive_status_report(self, sender_id, charging_points):
        # Update our own knowledge of charging points based on the received report
        for reported_cp in charging_points:
            # Check if we already know about this charging point
            existing_cp = next((cp for cp in self.charging_points if cp.x == reported_cp.x and cp.y == reported_cp.y), None)
            if existing_cp:
                # Update health if the reported health is lower (more damaged)
                if reported_cp.health < existing_cp.health:
                    existing_cp.health = reported_cp.health
            else:
                # If we don't know about this charging point, add it to our list
                self.charging_points.append(reported_cp)


class StorageBinAgent(Agent):
    def __init__(self, model):
        super().__init__(model)
        self.inventory = []       # List to store objects

    def add_item(self, item):
        self.inventory.append(item)

    def remove_item(self):
        if self.inventory:
            return self.inventory.pop()
        return None


class CollectionBinAgent(Agent):
    def __init__(self, model):
        super().__init__(model)
        self.inventory = []       # List to store objects

    def add_item(self, item):
        self.inventory.append(item)

    def remove_item(self):
        if self.inventory:
            return self.inventory.pop()
        return None
    def inventory_count(self):
        return len(self.inventory)

class ChargingPointAgent(Agent):
    def __init__(self, model):
        super().__init__(model)
        self.inventory = []       # List to store objects

    def add_item(self, item):
        self.inventory.append(item)

    def remove_item(self):
        if self.inventory:
            return self.inventory.pop()
        return None

class PassiveAgent(Agent):
    def __init__(self, model):
      super().__init__(model)
