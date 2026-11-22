
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


class Environment:

    def __init__(self):

        # Coverage area dimensions in metres
        self.area_width = 1000
        self.area_height = 1000

        # Number of ground users
        self.num_users = 30

        # Number of traffic zones
        self.num_zones = 4

        # Generate ground users
        self.users = self.generate_users()

    def generate_users(self):

        # Divide users among four traffic zones
        users_per_zone = [8, 7, 8, 7]

        user_data = []
        user_id = 1

        # Generate users inside each zone
        for zone in range(self.num_zones):

            # Determine zone boundaries
            x_min = (zone % 2) * 500
            x_max = x_min + 500

            y_min = (zone // 2) * 500
            y_max = y_min + 500

            for _ in range(users_per_zone[zone]):

                x = np.random.uniform(x_min, x_max)
                y = np.random.uniform(y_min, y_max)

                user_data.append({
                    "User_ID": user_id,
                    "X": x,
                    "Y": y,
                    "Zone": zone + 1
                })

                user_id += 1

        return pd.DataFrame(user_data)

    def display_environment(self):

        plt.figure(figsize=(9, 8))

        # Draw four traffic zones
        plt.axvline(x=500, color="black", linestyle="--")
        plt.axhline(y=500, color="black", linestyle="--")

        # Plot ground users
        for zone in range(1, self.num_zones + 1):

            zone_users = self.users[
                self.users["Zone"] == zone
            ]

            plt.scatter(
                zone_users["X"],
                zone_users["Y"],
                label=f"Zone {zone}",
                s=60
            )

        plt.xlim(0, self.area_width)
        plt.ylim(0, self.area_height)

        plt.xlabel("X Coordinate (metres)")
        plt.ylabel("Y Coordinate (metres)")

        plt.title("Multi-UAV Network: Ground User Distribution")

        plt.legend()
        plt.grid(alpha=0.2)

        plt.show()


# Test the environment
if __name__ == "__main__":

    environment = Environment()

    print("\nGround User Information:")
    print(environment.users)

    print("\nTotal Ground Users:", len(environment.users))

    print("\nUsers in Each Traffic Zone:")
    print(environment.users["Zone"].value_counts().sort_index())

    environment.display_environment()
