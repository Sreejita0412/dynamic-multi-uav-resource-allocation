
import numpy as np


class TrafficGenerator:

    def __init__(self, environment):

        # Access ground user information
        self.users = environment.users.copy()

        # Current simulation time
        self.time_step = 0

        # Traffic demand for each user in Mbps
        self.traffic_demand = np.zeros(len(self.users))

    def generate_traffic(self):

        # Different traffic conditions for four zones
        zone_traffic = {

            1: 8,    # High traffic
            2: 3,    # Low traffic
            3: 6,    # Medium traffic
            4: 4     # Moderate traffic

        }

        traffic_values = []

        for _, user in self.users.iterrows():

            zone = user["Zone"]

            # Base traffic demand for the user's zone
            base_demand = zone_traffic[zone]

            # Introduce random traffic variation
            variation = np.random.uniform(0.5, 1.5)

            demand = base_demand * variation

            traffic_values.append(demand)

        # Update traffic demand
        self.traffic_demand = np.array(traffic_values)

        # Add traffic demand to user information
        self.users["Traffic_Demand_Mbps"] = self.traffic_demand

        self.time_step += 1

        return self.users


# Test dynamic traffic generation
if __name__ == "__main__":

    from environment import Environment

    environment = Environment()

    traffic = TrafficGenerator(environment)

    for step in range(5):

        print(f"\nSimulation Time Step: {step + 1}")

        updated_users = traffic.generate_traffic()

        print(updated_users[
            ["User_ID", "Zone", "Traffic_Demand_Mbps"]
        ].head(10))

        print(
            "\nTotal Network Traffic:",
            round(updated_users["Traffic_Demand_Mbps"].sum(), 2),
            "Mbps"
        )
