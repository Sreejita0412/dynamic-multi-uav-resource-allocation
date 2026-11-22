
import numpy as np


class UAVMobility:

    def __init__(self, uav_network, max_movement=30):

        # Access deployed UAVs
        self.uavs = uav_network.uavs

        # Maximum movement allowed per time step (metres)
        self.max_movement = max_movement

        # Coverage area boundaries
        self.area_width = 1000
        self.area_height = 1000

        # Store UAV trajectory history
        self.trajectory_history = {
            uav.uav_id: [(uav.x, uav.y)]
            for uav in self.uavs
        }

    def calculate_target_position(self, users):

        # Use traffic demand as weights
        weights = users["Traffic_Demand_Mbps"].to_numpy()

        x_coordinates = users["X"].to_numpy()
        y_coordinates = users["Y"].to_numpy()

        total_weight = np.sum(weights)

        # Calculate traffic-weighted centroid
        if total_weight > 0:

            target_x = np.sum(
                x_coordinates * weights
            ) / total_weight

            target_y = np.sum(
                y_coordinates * weights
            ) / total_weight

        else:

            target_x = np.mean(x_coordinates)
            target_y = np.mean(y_coordinates)

        return target_x, target_y

    def move_uavs(self, associated_users):

        for uav in self.uavs:

            # Find users currently associated with this UAV
            assigned_users = associated_users[
                associated_users["Associated_UAV"] == uav.uav_id
            ]

            # No movement if the UAV has no assigned users
            if assigned_users.empty:
                continue

            # Calculate traffic-weighted target position
            target_x, target_y = self.calculate_target_position(
                assigned_users
            )

            # Calculate movement direction
            dx = target_x - uav.x
            dy = target_y - uav.y

            distance = np.sqrt(dx**2 + dy**2)

            # Limit movement to maximum allowed distance
            if distance > self.max_movement:

                dx = (dx / distance) * self.max_movement
                dy = (dy / distance) * self.max_movement

            # Update UAV position
            new_x = uav.x + dx
            new_y = uav.y + dy

            # Keep UAV inside the coverage area
            uav.x = np.clip(new_x, 0, self.area_width)
            uav.y = np.clip(new_y, 0, self.area_height)

            # Save updated position
            self.trajectory_history[uav.uav_id].append(
                (uav.x, uav.y)
            )

        return self.trajectory_history


# Standalone testing
if __name__ == "__main__":

    from environment import Environment
    from uav import UAVNetwork
    from traffic import TrafficGenerator
    from user_association import UserAssociation

    environment = Environment()

    uav_network = UAVNetwork()

    traffic_generator = TrafficGenerator(environment)

    mobility = UAVMobility(uav_network)

    for step in range(5):

        updated_users = traffic_generator.generate_traffic()

        association = UserAssociation(
            environment,
            uav_network,
            users=updated_users
        )

        associated_users = association.associate_users()

        mobility.move_uavs(associated_users)

        print(f"\nTime Step {step + 1}")

        for uav in uav_network.uavs:

            print(
                f"UAV {uav.uav_id}: "
                f"X = {uav.x:.2f} m, "
                f"Y = {uav.y:.2f} m"
            )

    print("\nTrajectory History:")

    for uav_id, positions in mobility.trajectory_history.items():

        print(f"UAV {uav_id}: {positions}")
