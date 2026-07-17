import random
from mesa import Model
from mesa.space import MultiGrid
from mesa.datacollection import DataCollector
from agents import RobotAgent, StorageBinAgent, CollectionBinAgent, ChargingStationAgent, PassiveAgent
from waybill import Waybill

class WarehouseModel(Model):

    def __init__(self, width=21, height=21, n_robots=12, n_packages=6, seed=None):
        super().__init__(seed=seed)

        print(f"Initializing WarehouseModel with width={width}, height={height}, n_robots={n_robots}, n_packages={n_packages}, seed={seed}")        

        self.width  = width
        self.height = height
        self.grid   = MultiGrid(width, height, torus=False)
        self.max_steps = 1000

        self._rng = random.Random(seed)        

        cx  = width // 2
        cy = height // 2
        
        self.home_points: list[tuple[int, int]] = []
        home_width = 5
        home_height = 5
        for yy in range(home_height):
          for xx in range(home_width):
            x = (width - home_width) // 2 + xx
            y = (height - home_height) // 2 + yy
            if (xx == 0 or xx == home_width-1) and (yy > 0 and yy < home_height - 1):
              self.home_points.append((x, y))
            elif (yy == 0 or yy == home_height-1) and (xx > 0 and xx < home_width - 1):
              self.home_points.append((x, y))

        self.collection_points: list[tuple[int, int]] = [(cx-1,cy-1),(cx,cy-1),(cx+1,cy-1),(cx+1,cy),(cx+1,cy+1),(cx,cy+1),(cx-1,cy+1),(cx-1,cy)]
        self.delivery_points: list[tuple[int, int]] = [(3, 0), (self.width - 4, 0), (3, self.height - 1), (self.width - 4, self.height - 1)]        
        self.charging_points: list[tuple[int, int]] = [(4, 4), (4, self.height - 5), (self.width - 5, 4), (self.width - 5, self.height - 5)]        

        self.waybills = [None] * len(self.collection_points)

        self.robots = []
        self.collection_bins = []
        self.delivery_bins = []
        self.charging_points_agents = []

        self.delivered_count  = 0
        self._pkg_id_counter  = 0
        self.failed_charger_visits = 0;

        # control variables for testing bad robot and bad charger behavior
        self.consensus_threshold = 4
        self.bad_robot_id = 9999
        self.bad_charger_id = 16

        self.datacollector = DataCollector(
            model_reporters={"Delivered": "delivered_count", "Failed Charger Visits": "failed_charger_visits"},
            agent_reporters={"State": lambda a: getattr(a, "state", None)},
        )
        
        center_block_agent = PassiveAgent(self);
        self.grid.place_agent(center_block_agent, (10,10))

        self._place_storage_bins()
        self._place_collection_bins()
        self._place_charging_stations()
        self._place_robots(n_robots)
        #self._place_packages()        

    # ------------------------------------------------------------------
    # Setup helpers
    # ------------------------------------------------------------------
    def _place_storage_bins(self):
        # Place storage bins in the warehouse (e.g., at fixed positions)
        delivery_location_count = len(self.delivery_points)
        for i in range(delivery_location_count):
            storage_bin = StorageBinAgent(self)
            self.grid.place_agent(storage_bin, self.delivery_points[i])
            self.delivery_bins.append(storage_bin)        
        
    def _place_collection_bins(self):
        # Place collection bins in the warehouse (e.g., at fixed positions)
        collection_location_count = len(self.collection_points)
        for i in range(collection_location_count):
            collection_bin = CollectionBinAgent(self)
            self.grid.place_agent(collection_bin, self.collection_points[i])            
            self.collection_bins.append(collection_bin)

    def _place_robots(self, n):      
      # Place robots in the warehouse and assign roles and home positions (max 12 robot homes)
      print(f"Placing {n} robots in the warehouse")
      for i in range(n):
        print(f"Placing robot {i+1} of {n}")
        robot = RobotAgent(self)          # Mesa 3.x: auto-registered in self.agents
        pos   = self._random_empty_cell()
        self.grid.place_agent(robot, pos)
        robot.set_home_location(self.home_points[i])
        robot.set_charging_station_table(self.charging_points_agents)
        self.robots.append(robot)

    def _place_packages(self):
      collection_bin_count = len(self.collection_bins)  
      for i in range(collection_bin_count):
        if (self.collection_bins[i].inventory_count() == 0 and self.collection_bins[i].ready_for_package()):
          delivery_location = self._random_delivery_bin()
          waybill = Waybill(package_id=self._pkg_id_counter, pickup_location=self.collection_points[i], delivery_location=delivery_location)
          self.collection_bins[i].add_item(waybill)
          self._pkg_id_counter += 1
          print(f"Adding package to {self.collection_points[i]} with delivery to {delivery_location}")          

    def _place_charging_stations(self):
        # Place charging stations in the warehouse (e.g., at fixed positions)
        for pos in self.charging_points:
            charging_point = ChargingStationAgent(self)
            self.grid.place_agent(charging_point, pos)
            self.charging_points_agents.append(charging_point)

    def _random_empty_cell(self, exclude=None):
        exclude = exclude or set()
        while True:
            x   = self._rng.randrange(self.width)
            y   = self._rng.randrange(self.height)
            pos = (x, y)
            if pos not in exclude and self.grid.is_cell_empty(pos):
                return pos

    def _random_delivery_bin(self):
        return self._rng.choice(self.delivery_points)

    # ------------------------------------------------------------------
    # Package lifecycle (called by robots)
    # ------------------------------------------------------------------
    def register_collection(self, package_id):
        print(f"Package {package_id} collected.")        

    def register_delivery(self):
        self.delivered_count += 1

    # ------------------------------------------------------------------
    # Mesa lifecycle
    # ------------------------------------------------------------------

    def step(self):
        if self.steps >= self.max_steps:
          self.running = False
          print("Maximum steps reached. Stopping the simulation.")
          return
        self.datacollector.collect(self)
        # Mesa 3.x: self.agents.shuffle_do() replaces schedule.step()
        self.agents.shuffle_do("step")
        self._place_packages()
