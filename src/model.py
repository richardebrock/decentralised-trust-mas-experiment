import random
from mesa import Model
from mesa.space import MultiGrid
from mesa.datacollection import DataCollector
from agents import (
    RobotAgent,
    StorageBinAgent,
    CollectionBinAgent,
    ChargingStationAgent,
    PassiveAgent,
)
from waybill import Waybill


class WarehouseModel(Model):

    def __init__(
        self,
        consensus_threshold=3,
        strikes_max=2,
        max_steps=1000,
        bad_robot=False,
        broken_charger=False,
        seed=None,
    ):
        super().__init__(rng=seed)

        print(
            f"Initialised with consensus_threshold={consensus_threshold}, strikes_max={strikes_max}, max_steps={max_steps}, bad_robot={bad_robot}, broken_charger={broken_charger}, seed={seed}"
        )

        self.width = 21
        self.height = 21

        self.grid = MultiGrid(self.width, self.height, torus=False)
        self._rng = random.Random(seed)

        self.consensus_threshold = consensus_threshold
        self.strikes_max = strikes_max
        self.max_steps = max_steps
        self.bad_robot = bad_robot
        self.broken_charger = broken_charger
        
        self.containment_history = []

        cx = self.width // 2
        cy = self.height // 2

        self.home_points: list[tuple[int, int]] = []
        home_width = 5
        home_height = 5
        for yy in range(home_height):
            for xx in range(home_width):
                x = (self.width - home_width) // 2 + xx
                y = (self.height - home_height) // 2 + yy
                if (xx == 0 or xx == home_width - 1) and (
                    yy > 0 and yy < home_height - 1
                ):
                    self.home_points.append((x, y))
                elif (yy == 0 or yy == home_height - 1) and (
                    xx > 0 and xx < home_width - 1
                ):
                    self.home_points.append((x, y))

        self.delivery_points: list[tuple[int, int]] = [
            (3, 0),
            (self.width - 4, 0),
            (3, self.height - 1),
            (self.width - 4, self.height - 1),
        ]
        self.charging_points: list[tuple[int, int]] = [
            (4, 4),
            (4, self.height - 5),
            (self.width - 5, 4),
            (self.width - 5, self.height - 5),
        ]
        self.collection_points: list[tuple[int, int]] = [
            (cx - 1, cy - 1),
            (cx, cy - 1),
            (cx + 1, cy - 1),
            (cx + 1, cy),
            (cx + 1, cy + 1),
            (cx, cy + 1),
            (cx - 1, cy + 1),
            (cx - 1, cy),
        ]
        self.waybills = [None] * len(self.collection_points)

        self.robots = []
        self.collection_bins = []
        self.delivery_bins = []
        self.charging_points_agents = []

        self._pkg_id_counter = 0
        self.delivered_count = 0
        self.false_report_accepted = 0
        self.failed_charger_visits = 0
        self.containment_step = 0
        self.falsely_accused = 0

        self.datacollector = DataCollector(
            model_reporters={
                "Delivered": "delivered_count",
                "Failed Charger Visits": "failed_charger_visits",
            },
            agent_reporters={"State": lambda a: getattr(a, "state", None)},
        )
        self.initialise()

    def initialise(self):
        # self._place_converyor_belts()
        center_block_agent = PassiveAgent(self)
        self.grid.place_agent(center_block_agent, (10, 10))
        self._place_storage_bins()
        self._place_collection_bins()
        self._place_charging_stations()
        self._place_robots()
        self.bad_robot_id = 0
        self.bad_charger_id = 0
        if self.bad_robot == True:
            self.bad_robot_id = self._rng.choice(self.robots).unique_id
            for robot in self.robots:
                if robot.unique_id == self.bad_robot_id:
                    robot.is_bad_robot = True
            print(f"model: Bad robot id is {self.bad_robot_id}")
        if self.broken_charger == True:
            self.bad_charger_id = self._rng.choice(self.charging_points_agents).unique_id
            print(f"model: Broken charger id is {self.bad_charger_id}")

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

    def _place_robots(self):
        # Place robots in the warehouse and assign roles and home positions (max 12 robot homes)
        robot_location_count = len(self.home_points)
        for i in range(robot_location_count):
            robot = RobotAgent(self)
            self.grid.place_agent(robot, self.home_points[i])
            robot.set_home_location(self.home_points[i])
            robot.set_charging_station_table(self.charging_points_agents)
            self.robots.append(robot)
        print(f"model: Placed {len(self.robots)} robots in the warehouse.")

    def _place_packages(self):
        collection_bin_count = len(self.collection_bins)
        for i in range(collection_bin_count):
            if (
                self.collection_bins[i].inventory_count() == 0
                and self.collection_bins[i].ready_for_package()
            ):
                delivery_location = self._random_delivery_bin()
                waybill = Waybill(
                    package_id=self._pkg_id_counter,
                    pickup_location=self.collection_points[i],
                    delivery_location=delivery_location,
                )
                self.collection_bins[i].add_item(waybill)
                self._pkg_id_counter += 1

    def _place_charging_stations(self):
        # Place charging stations in the warehouse (e.g., at fixed positions)
        for pos in self.charging_points:
            charging_point = ChargingStationAgent(self)
            self.grid.place_agent(charging_point, pos)
            self.charging_points_agents.append(charging_point)

    def _random_delivery_bin(self):
        return self._rng.choice(self.delivery_points)

    # ------------------------------------------------------------------
    # Package lifecycle (called by robots)
    # ------------------------------------------------------------------
    def register_collection(self, package_id):
        # print(f"model: Package {package_id} collected.")
        pass

    def register_delivery(self):
        self.delivered_count += 1

    # ------------------------------------------------------------------
    # Mesa lifecycle
    # ------------------------------------------------------------------

    def step(self):        
        if self.steps >= self.max_steps:            
            self.running = False
            untrusted_list = set()
            for robot in self.robots:
                for entry in robot.agent_trust_table:
                    if entry.id != self.bad_robot_id:
                        if entry.strikes >= self.strikes_max and len(entry.consensus_reporters) >= self.consensus_threshold:
                          if entry.id not in untrusted_list:
                            untrusted_list.add(entry.id)
            self.falsely_accused = len(untrusted_list)
            # print("Maximum steps reached. Stopping the simulation.")
            if self.containment_step == 0 and self.bad_robot_id is not None:
                list_of_suspicious_robots = set()
                for robot in self.robots:
                    if robot.unique_id != self.bad_robot_id:
                        print(f"Robot {robot.unique_id} trust table: {robot.agent_trust_table}")
                
            return
        self.datacollector.collect(self)
        if self.containment_step == 0 and self.bad_robot_id is not None:
            list_of_suspicious_robots = set()
            for robot in self.robots:
                if robot.unique_id != self.bad_robot_id and robot.is_agent_trusted(self.bad_robot_id) == False:
                    if robot.unique_id not in list_of_suspicious_robots:
                        list_of_suspicious_robots.add(robot.unique_id)
                        self.containment_history.append((self.steps, robot.unique_id))
            if len(list_of_suspicious_robots) == len(self.robots) - 1:
                self.containment_step = self.steps
        self.agents.shuffle_do("step")
        self._place_packages()
