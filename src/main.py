
from environment import Environment
from uav import UAVNetwork
from traffic import TrafficGenerator
from user_association import UserAssociation
from visualization import NetworkVisualization
from mobility import UAVMobility


def run_simulation():

    # Step 1: Create the environment
    environment = Environment()

    print("\n===== MULTI-UAV NETWORK SIMULATION =====")
    print("Coverage Area:", environment.area_width, "x",
          environment.area_height, "metres")
    print("Total Ground Users:", environment.num_users)
    print("Total Traffic Zones:", environment.num_zones)

    # Step 2: Deploy UAVs
    uav_network = UAVNetwork()

    print("\nInitial UAV Positions:")
    for uav in uav_network.uavs:
        print(f"UAV {uav.uav_id}: ({uav.x:.2f}, {uav.y:.2f})")

    # Step 3: Initialize traffic generator
    traffic_generator = TrafficGenerator(environment)

    # Step 4: Initialize UAV mobility
    mobility = UAVMobility(
        uav_network,
        max_movement=30
    )

    # Step 5: Run simulation for 5 time steps
    for step in range(5):

        print(f"\n========== TIME STEP {step + 1} ==========")

        # Generate dynamic traffic
        updated_users = traffic_generator.generate_traffic()

        # Associate users with UAVs before movement
        association = UserAssociation(
            environment,
            uav_network,
            users=updated_users
        )

        associated_users = association.associate_users()

        # Move UAVs towards their traffic-weighted user centres
        mobility.move_uavs(associated_users)

        # Recalculate associations after UAV movement
        updated_association = UserAssociation(
            environment,
            uav_network,
            users=updated_users
        )

        associated_users = updated_association.associate_users()

        # Display user distribution
        for uav in uav_network.uavs:
            count = (
                associated_users["Associated_UAV"] == uav.uav_id
            ).sum()

            print(f"UAV {uav.uav_id} serves {count} users")

        # Display traffic statistics
        total_traffic = associated_users[
            "Traffic_Demand_Mbps"
        ].sum()

        average_traffic = associated_users[
            "Traffic_Demand_Mbps"
        ].mean()

        print(f"Total Traffic: {total_traffic:.2f} Mbps")
        print(f"Average User Traffic: {average_traffic:.2f} Mbps")

        # Display updated UAV positions
        print("\nUpdated UAV Positions:")

        for uav in uav_network.uavs:
            print(
                f"UAV {uav.uav_id}: "
                f"({uav.x:.2f}, {uav.y:.2f})"
            )

    # Step 6: Display final UAV information
    print("\n===== FINAL UAV INFORMATION =====")
    print(uav_network.get_uav_information())

    # Step 7: Display final network visualization
    print("\nGenerating network visualization...")

    visualization = NetworkVisualization(
        environment,
        uav_network,
        associated_users,
        mobility.trajectory_history
    )

    visualization.plot_network()


if __name__ == "__main__":
    run_simulation()
