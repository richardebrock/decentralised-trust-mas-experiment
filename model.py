import random
from mesa import Model
from mesa.space import MultiGrid
from mesa.datacollection import DataCollector
from agents import RobotAgent, PackageAgent, StorageBinAgent, CollectionBinAgent
from waybill import Waybill

class WarehouseModel(Model):

    def __init__(self, width=21, height=21, n_robots=12, n_packages=6, seed=None):
        super().__init__(seed=seed)

        print(f"Initializing WarehouseModel with width={width}, height={height}, n_robots={n_robots}, n_packages={n_packages}, seed={seed}")

        self.width  = width
        self.height = height
        self.grid   = MultiGrid(width, height, torus=False)

        self._rng = random.Random(seed)

        cx  = width // 2
        cy = height // 2

        self.collection_points: list[tuple[int, int]] = [(cx-1,cy-1),(cx,cy-1),(cx+1,cy-1),(cx+1,cy),(cx+1,cy+1),(cx,cy+1),(cx-1,cy+1),(cx-1,cy)]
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
                
        self.returns_bins: list[tuple[int, int]] = [(0, 3), (0, self.height - 4), (self.width - 1, 3), (self.width - 1, self.height - 4)]
        self.fulfillment_bins: list[tuple[int, int]] = [(3, 0), (self.width - 4, 0), (3, self.height - 1), (self.width - 4, self.height - 1)]

        self.waybills = [None] * len(self.collection_points)

        self.delivered_count  = 0
        self._pkg_id_counter  = 0

        self.datacollector = DataCollector(
            model_reporters={"Delivered": "delivered_count"},
            agent_reporters={"State": lambda a: getattr(a, "state", None)},
        )

        self._place_robots(n_robots)
        self._place_packages()
        self._place_storage_bins()
        self._place_collection_bins()


    # ------------------------------------------------------------------
    # Setup helpers
    # ------------------------------------------------------------------
    def _place_storage_bins(self):
        # Place storage bins in the warehouse (e.g., at fixed positions)        
        fulfillment_location_count = len(self.fulfillment_bins)
        for i in range(fulfillment_location_count):
            storage_bin = StorageBinAgent(self, bin_type="fulfillment")
            self.grid.place_agent(storage_bin, self.fulfillment_bins[i])
            self.fulfillment_bins.append(storage_bin)        
        returns_location_count = len(self.returns_bins)
        for i in range(returns_location_count):
            storage_bin = StorageBinAgent(self, bin_type="returns")
            self.grid.place_agent(storage_bin, self.returns_bins[i])
            self.returns_bins.append(storage_bin)            
        
    def _place_collection_bins(self):
        # Place collection bins in the warehouse (e.g., at fixed positions)
        self.collection_bins = []
        collection_location_count = len(self.collection_bins)
        for i in range(collection_location_count):
            collection_bin = CollectionBinAgent(self)
            self.grid.place_agent(collection_bin, self.collection_bins[i])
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

    def _place_packages(self):
      collection_point_count = len(self.collection_points)  
      for i in range(collection_point_count):
        if (self.waybills[i] == None):
          delivery_location = self._random_empty_cell(exclude={self.collection_points[i]})
          self.waybills[i] = Waybill(package_id=self._pkg_id_counter, pickup_location=self.collection_points[i], delivery_location=delivery_location)
          self._pkg_id_counter += 1
          print(f"Spawning package {self.waybills[i].package_id} at {self.collection_points[i]} with delivery to {delivery_location}")          
          pkg = PackageAgent(self, self.waybills[i].package_id)
          self.grid.place_agent(pkg, self.waybills[i].pickup_location)

    def _spawn_package(self, position):
        src = position
        

    def _random_empty_cell(self, exclude=None):
        exclude = exclude or set()
        while True:
            x   = self._rng.randrange(self.width)
            y   = self._rng.randrange(self.height)
            pos = (x, y)
            if pos not in exclude and self.grid.is_cell_empty(pos):
                return pos

    # ------------------------------------------------------------------
    # Package lifecycle (called by robots)
    # ------------------------------------------------------------------
    def register_collection(self, package_id):
        print(f"Package {package_id} collected.")
        for package in self.grid.agents:
          if isinstance(package, PackageAgent) and package.unique_id == package_id:            
            print(f"Removing package {package_id} from the grid.")
            self.grid.remove_agent(package)
            break

    def register_delivery(self):
        self.delivered_count += 1
        #self._spawn_package()  # Keep the warehouse busy

    # ------------------------------------------------------------------
    # Mesa lifecycle
    # ------------------------------------------------------------------

    def step(self):
        self.datacollector.collect(self)
        # Mesa 3.x: self.agents.shuffle_do() replaces schedule.step()
        self.agents.shuffle_do("step")