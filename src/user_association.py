
import numpy as np
import pandas as pd


class UserAssociation:

    def __init__(self, environment, uav_network, users=None):

        # Use dynamically updated user information if provided
        if users is not None:
            self.users = users.copy()
        else:
            self.users = environment.users.copy()

        # Access deployed UAVs
        self.uavs = uav_network.uavs

    def calculate_distance(self, user, uav):

        # Calculate horizontal coordinate differences
        dx = user["X"] - uav.x
        dy = user["Y"] - uav.y

        # UAV altitude (ground users are at altitude zero)
        dz = uav.altitude

        # Calculate 3D Euclidean distance
        distance = np.sqrt(dx**2 + dy**2 + dz**2)

        return distance

    def associate_users(self):

        associated_uavs = []
        distances = []

        # Iterate through all ground users
        for _, user in self.users.iterrows():

            min_distance = float("inf")
            selected_uav = None

            # Calculate distance from each UAV
            for uav in self.uavs:

                distance = self.calculate_distance(
                    user,
                    uav
                )

                # Select the nearest UAV
                if distance < min_distance:

                    min_distance = distance
                    selected_uav = uav.uav_id

            associated_uavs.append(selected_uav)
            distances.append(min_distance)

        # Store association results
        self.users["Associated_UAV"] = associated_uavs

        self.users["Distance_to_UAV"] = distances

        return self.users


# Standalone testing
if __name__ == "__main__":

    from environment import Environment
    from uav import UAVNetwork

    # Create environment
    environment = Environment()

    # Deploy UAVs
    uav_network = UAVNetwork()

    # Initialise association
    association = UserAssociation(
        environment,
        uav_network
    )

    # Associate ground users
    results = association.associate_users()

    print("\nUSER ASSOCIATION RESULTS\n")

    print(
        results[
            [
                "User_ID",
                "X",
                "Y",
                "Zone",
                "Associated_UAV",
                "Distance_to_UAV"
            ]
        ]
    )

    print("\nUSERS SERVED BY EACH UAV\n")

    print(
        results["Associated_UAV"]
        .value_counts()
        .sort_index()
    )
