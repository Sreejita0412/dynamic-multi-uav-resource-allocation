
class PowerAllocator:

    def __init__(self, uav_network, users):

        self.uavs = uav_network.uavs
        self.users = users.copy()

    def allocate_power(self):

        # Initially, allocated power for every user is zero
        self.users["Allocated_Power_W"] = 0.0

        # Allocate transmission power separately for each UAV
        for uav in self.uavs:

            # Find users connected to the current UAV
            assigned_users = (
                self.users["Associated_UAV"] == uav.uav_id
            )

            number_of_users = assigned_users.sum()

            # Divide available power equally among assigned users
            if number_of_users > 0:

                power_per_user = (
                    uav.max_power / number_of_users
                )

                self.users.loc[
                    assigned_users,
                    "Allocated_Power_W"
                ] = power_per_user

        return self.users

    def display_allocation(self):

        print("\n===== TRANSMISSION POWER ALLOCATION =====")

        for uav in self.uavs:

            assigned_users = self.users[
                self.users["Associated_UAV"] == uav.uav_id
            ]

            allocated_power = assigned_users[
                "Allocated_Power_W"
            ].sum()

            print(f"\nUAV {uav.uav_id}:")
            print(
                f"Maximum Power: {uav.max_power} W"
            )
            print(
                f"Number of Users: {len(assigned_users)}"
            )
            print(
                f"Total Allocated Power: "
                f"{allocated_power:.2f} W"
            )

            if len(assigned_users) > 0:

                print(
                    f"Power Per User: "
                    f"{assigned_users['Allocated_Power_W'].iloc[0]:.3f} W"
                )
