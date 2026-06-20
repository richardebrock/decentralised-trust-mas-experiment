from mesa import Agent
from astar import astar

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
    GOING_TO_CHARGE = "going_to_charge"
    CHARGING = "charging"

    def __init__(self, model):
        super().__init__(model)
        self.state   = self.RESETTING
        self.waybill = None  # Current package being carried
        self.path    = []    # Remaining waypoints
        self.home = (0, 0)   # Default home position; can be changed if needed
        self.collection_point_index = 0
        self.battery_charge = 20
        self.max_battery_charge = 20
        self.previous_state = None  # To remember the state before charging
        self.previous_path = []  # To remember the path before charging

    def set_home_location(self, home):
        self.home = home


    def has_enough_battery(self):
        if self.battery_charge <= 0:            
            return False
        return True

    def find_charger(self):
        self.previous_state = self.state
        self.previous_path = self.path.copy()
        print(f"Robot {self.unique_id} battery depleted. Going to charge.")
        self.state = self.GOING_TO_CHARGE
        # Plan path to nearest charging point
        nearest_charging_point = min(self.model.charging_points, key=lambda cp: abs(cp[0] - self.pos[0]) + abs(cp[1] - self.pos[1]))
        self.path = self._plan_path(self.pos, nearest_charging_point)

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
            self.path = self._plan_path(self.pos, self.waybill.delivery_location)
            self.model.register_collection(self.waybill.package_id)
            self.state = self.TO_DROP

        elif self.state == self.TO_DROP:
            if self.has_enough_battery() == False:
                self.find_charger()
                return
            if self.path:
                self._move_one_step()
            else:
                self._drop_package()

        elif self.state == self.GOING_HOME:
            if self.has_enough_battery() == False:
                self.find_charger()
                return
            if self.path:
                self._move_one_step()
            else:
                self.state = self.RESETTING

        elif self.state == self.GOING_TO_CHARGE:
            if self.path:
                self._move_one_step()
            else:
                print(f"Robot {self.unique_id} at charging point {self.pos}. Starting to charge.")
                self.state = self.CHARGING

        elif self.state == self.CHARGING:
            if self.battery_charge < self.max_battery_charge:
                self.battery_charge += 1
            else:
                print(f"Robot {self.unique_id} finished charging. Returning to previous task.")
                self.state = self.previous_state
                self.path = self.previous_path.copy()                

    # ------------------------------------------------------------------
    # State transitions
    # ------------------------------------------------------------------
    
    def _drop_package(self):
        print(f"Robot {self.unique_id} at {self.pos} delivered package {self.waybill.package_id} to {self.waybill.delivery_location}.")
        self.model.register_delivery()
        self.waybill = None
        self._go_home()

    def _go_home(self):
        self.path = self._plan_path(self.pos, self.home)
        self.state = self.GOING_HOME

    # ------------------------------------------------------------------
    # Movement & pathfinding
    # ------------------------------------------------------------------

    def _move_one_step(self):
        if self.battery_charge > 0:
          self.battery_charge -= 1
        next_cell = self.path.pop(0)
        self.model.grid.move_agent(self, next_cell)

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
        """Treat other robots' positions as soft obstacles."""
        obstacles = set()
        for agent in self.model.agents:
            if isinstance(agent, RobotAgent) and agent is not self:
                if agent.pos is not None:
                    obstacles.add(agent.pos)
        return obstacles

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