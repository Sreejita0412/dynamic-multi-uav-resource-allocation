from environment import Environment
from uav import UAVNetwork
from traffic import TrafficGenerator
from user_association import UserAssociation
from visualization import NetworkVisualization
from mobility import UAVMobility
from bandwidth_allocation import BandwidthAllocator


def run_simulation():

    environment = Environment()

    print("\n===== MULTI-UAV NETWORK SIMULATION =====")
    print("Coverage Area:", environment.area_width, "x",
          environment.area_height, "metres")
    print("Total Ground Users:", environment.num_users)
    print("Total Traffic Zones:", environment.num_zones)

    uav_network = UAVNetwork()

    print("\nInitial UAV Positions:")

    for uav in uav_network.uavs:
        print(f"UAV {uav.uav_id}: ({uav.x:.2f}, {uav.y:.2f})")

    traffic_generator = TrafficGenerator(environment)

    mobility = UAVMobility(
        uav_network,
        max_movement=30
    )

    for step in range(5):

        print(f"\n========== TIME STEP {step + 1} ==========")

        # Generate changing traffic demand
        updated_users = traffic_generator.generate_traffic()

        # Initial user association
        association = UserAssociation(
            environment,
            uav_network,
            users=updated_users
        )

        associated_users = association.associate_users()

        # Move UAVs according to traffic demand
        mobility.move_uavs(associated_users)

        # Update user association after UAV movement
        updated_association = UserAssociation(
            environment,
            uav_network,
            users=updated_users
        )

        associated_users = updated_association.associate_users()

        # Display number of users served by each UAV
        for uav in uav_network.uavs:

            count = (
                associated_users["Associated_UAV"] == uav.uav_id
            ).sum()

            print(f"UAV {uav.uav_id} serves {count} users")

        # Calculate total and average traffic
        total_traffic = associated_users[
            "Traffic_Demand_Mbps"
        ].sum()

        average_traffic = associated_users[
            "Traffic_Demand_Mbps"
        ].mean()

        print(f"Total Traffic: {total_traffic:.2f} Mbps")
        print(f"Average User Traffic: {average_traffic:.2f} Mbps")

        # Allocate bandwidth to associated users
        bandwidth_allocator = BandwidthAllocator(
            uav_network,
            associated_users
        )

        associated_users = bandwidth_allocator.allocate_bandwidth()

        bandwidth_allocator.display_allocation()

        # Display updated UAV positions
        print("\nUpdated UAV Positions:")

        for uav in uav_network.uavs:
            print(
                f"UAV {uav.uav_id}: "
                f"({uav.x:.2f}, {uav.y:.2f})"
            )

    print("\n===== FINAL UAV INFORMATION =====")
    print(uav_network.get_uav_information())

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