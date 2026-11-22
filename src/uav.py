
import pandas as pd


class UAV:

    def __init__(self, uav_id, x, y):

        # UAV identification
        self.uav_id = uav_id

        # UAV position in metres
        self.x = x
        self.y = y

        # Flying altitude in metres
        self.altitude = 100

        # Battery capacity in percentage
        self.battery = 100

        # Maximum transmission power in Watts
        self.max_power = 10

        # Maximum bandwidth in MHz
        self.max_bandwidth = 20

    def get_position(self):

        return self.x, self.y


class UAVNetwork:

    def __init__(self):

        # Create three UAVs at initial positions
        self.uavs = [

            UAV(1, 250, 250),

            UAV(2, 750, 250),

            UAV(3, 500, 750)

        ]

    def get_uav_information(self):

        uav_data = []

        for uav in self.uavs:

            uav_data.append({

                "UAV_ID": uav.uav_id,
                "X": uav.x,
                "Y": uav.y,
                "Altitude": uav.altitude,
                "Battery": uav.battery,
                "Max_Power": uav.max_power,
                "Max_Bandwidth": uav.max_bandwidth

            })

        return pd.DataFrame(uav_data)


# Test UAV deployment
if __name__ == "__main__":

    network = UAVNetwork()

    print("\nUAV Deployment Information:\n")

    print(network.get_uav_information())
