from mesa import Agent
from astar import astar


class PackageAgent(Agent):
    """A stationary package waiting to be collected."""

    def __init__(self, model, package_id):
        super().__init__(model)
        self.unique_id = package_id

    def step(self):
        pass  # Passive — robots act on packages


class RobotAgent(Agent):
    """
    A warehouse robot that:
      1. Idles until assigned a package.
      2. Navigates (A*) to the package cell and picks it up.
      3. Navigates (A*) to the package destination and drops it off.
    """

    IDLE      = "idle"
    WAIT_FOR_PACKAGE = "wait_for_package"
    TO_DROP   = "to_drop"
    GOING_HOME = "going_home"

    def __init__(self, model):
        super().__init__(model)
        self.state   = self.IDLE
        self.package = None  # PackageAgent currently carried
        self.path    = []    # Remaining waypoints
        self.home = (0, 0)   # Default home position; can be changed if needed
        self.collection_point_index = 0
        self.battery_charge = 20

    def set_home_location(self, home):
        self.home = home

    # ------------------------------------------------------------------
    # Mesa lifecycle
    # ------------------------------------------------------------------

    def step(self):
        if self.state == self.IDLE:
            print(f"Robot {self.unique_id} is idle at {self.pos}.")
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
          if self.model.waybills[self.collection_point_index] != None:
            print(f"Robot {self.unique_id} is claiming a package at {self.collection_point_index}.")
            self.waybill = self.model.waybills[self.collection_point_index]
            self.model.waybills[self.collection_point_index] = None
            self.path = self._plan_path(self.pos, self.waybill.delivery_location)
            self.model.register_collection(self.waybill.package_id)
            self.state = self.TO_DROP

        elif self.state == self.TO_DROP:
            if self.path:
                self._move_one_step()
            else:
                self._drop_package()

        elif self.state == self.GOING_HOME:
            if self.path:
                self._move_one_step()
            else:
                self.state = self.IDLE

    # ------------------------------------------------------------------
    # State transitions
    # ------------------------------------------------------------------
    
    def _drop_package(self):
        self.model.register_delivery()
        self.waybill = None
        self.state   = self.IDLE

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
    def __init__(self, model, bin_type):
        super().__init__(model)
        self.bin_type = bin_type  # e.g., "source" or "target"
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