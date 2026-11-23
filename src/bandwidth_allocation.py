class BandwidthAllocator:

    def __init__(self, uav_network, users):

        self.uavs = uav_network.uavs
        self.users = users.copy()

    def allocate_bandwidth(self):

        # Initially, allocated bandwidth for every user is zero
        self.users["Allocated_Bandwidth_MHz"] = 0.0

        # Allocate bandwidth separately for each UAV
        for uav in self.uavs:

            # Find users connected to the current UAV
            assigned_users = (
                self.users["Associated_UAV"] == uav.uav_id
            )

            number_of_users = assigned_users.sum()

            # Divide available bandwidth equally among assigned users
            if number_of_users > 0:

                bandwidth_per_user = (
                    uav.max_bandwidth / number_of_users
                )

                self.users.loc[
                    assigned_users,
                    "Allocated_Bandwidth_MHz"
                ] = bandwidth_per_user

        return self.users

    def display_allocation(self):

        print("\n===== BANDWIDTH ALLOCATION =====")

        for uav in self.uavs:

            assigned_users = self.users[
                self.users["Associated_UAV"] == uav.uav_id
            ]

            allocated_bandwidth = assigned_users[
                "Allocated_Bandwidth_MHz"
            ].sum()

            print(f"\nUAV {uav.uav_id}:")
            print(
                f"Maximum Bandwidth: "
                f"{uav.max_bandwidth} MHz"
            )
            print(
                f"Number of Users: {len(assigned_users)}"
            )
            print(
                f"Total Allocated Bandwidth: "
                f"{allocated_bandwidth:.2f} MHz"
            )

            if len(assigned_users) > 0:
                print(
                    f"Bandwidth Per User: "
                    f"{assigned_users['Allocated_Bandwidth_MHz'].iloc[0]:.2f} MHz"
                )