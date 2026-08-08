
class Waybill:
    def __init__(self, package_id, pickup_location, delivery_location):
        self.delivery_agent_id = None  # Will be set when a robot claims the package
        self.package_id = package_id
        self.pickup_location = pickup_location
        self.delivery_location = delivery_location
  