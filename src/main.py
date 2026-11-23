

from environment import Environment
from uav import UAVNetwork
from traffic import TrafficGenerator
from user_association import UserAssociation
from visualization import NetworkVisualization
from mobility import UAVMobility

from bandwidth_allocation import BandwidthAllocator
from power_allocation import PowerAllocator
from wireless_channel import WirelessChannelModel
from performance_metrics import PerformanceMetrics
from energy_model import EnergyModel


def run_simulation():

    environment = Environment()

    print("\n===== MULTI-UAV NETWORK SIMULATION =====")

    print(
        "Coverage Area:",
        environment.area_width,
        "x",
        environment.area_height,
        "metres"
    )

    print("Total Ground Users:", environment.num_users)
    print("Total Traffic Zones:", environment.num_zones)

    # Initialize UAV network
    uav_network = UAVNetwork()

    print("\nInitial UAV Positions:")

    for uav in uav_network.uavs:
        print(f"UAV {uav.uav_id}: ({uav.x:.2f}, {uav.y:.2f})")

    # Initialize traffic generator
    traffic_generator = TrafficGenerator(environment)

    # Initialize UAV mobility
    mobility = UAVMobility(
        uav_network,
        max_movement=30
    )

    # Initialize energy model
    energy_model = EnergyModel(
        uav_network,
        time_step_seconds=60
    )

    # Run simulation for 5 time steps
    for step in range(5):

        print(f"\n========== TIME STEP {step + 1} ==========")

        # Step 1: Generate changing traffic
        updated_users = traffic_generator.generate_traffic()

        # Step 2: Initial user association
        association = UserAssociation(
            environment,
            uav_network,
            users=updated_users
        )

        associated_users = association.associate_users()

        # Step 3: Move UAVs according to traffic demand
        mobility.move_uavs(associated_users)

        # Step 4: Update user association after UAV movement
        updated_association = UserAssociation(
            environment,
            uav_network,
            users=updated_users
        )

        associated_users = updated_association.associate_users()

        # Step 5: Display users served by each UAV
        for uav in uav_network.uavs:

            count = (
                associated_users["Associated_UAV"] == uav.uav_id
            ).sum()

            print(f"UAV {uav.uav_id} serves {count} users")

        # Step 6: Calculate traffic
        total_traffic = associated_users[
            "Traffic_Demand_Mbps"
        ].sum()

        average_traffic = associated_users[
            "Traffic_Demand_Mbps"
        ].mean()

        print(f"Total Traffic: {total_traffic:.2f} Mbps")
        print(f"Average User Traffic: {average_traffic:.2f} Mbps")

        # Step 7: Bandwidth allocation
        bandwidth_allocator = BandwidthAllocator(
            uav_network,
            associated_users
        )

        associated_users = bandwidth_allocator.allocate_bandwidth()

        bandwidth_allocator.display_allocation()

        # Step 8: Transmission power allocation
        power_allocator = PowerAllocator(
            uav_network,
            associated_users
        )

        associated_users = power_allocator.allocate_power()

        power_allocator.display_allocation()

        # Step 9: UAV energy consumption and battery update
        energy_results = energy_model.calculate_energy_consumption(
            associated_users
        )

        energy_model.display_energy_results(energy_results)

        # Step 10: Wireless channel modelling
        channel_model = WirelessChannelModel(
            uav_network,
            associated_users
        )

        associated_users = channel_model.calculate_channel_conditions()

        channel_model.display_channel_results()

        # Step 11: Network performance metrics
        metrics = PerformanceMetrics(
            associated_users,
            energy_results
        )

        metrics.display_metrics()

        # Step 12: Display updated UAV positions
        print("\nUpdated UAV Positions:")

        for uav in uav_network.uavs:

            print(
                f"UAV {uav.uav_id}: "
                f"({uav.x:.2f}, {uav.y:.2f})"
            )

    # Final UAV information
    print("\n===== FINAL UAV INFORMATION =====")

    print(uav_network.get_uav_information())

    # Generate network visualization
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
