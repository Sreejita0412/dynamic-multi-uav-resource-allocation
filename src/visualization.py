import matplotlib.pyplot as plt


class NetworkVisualization:

    def __init__(
        self,
        environment,
        uav_network,
        users,
        trajectory_history=None
    ):
        self.environment = environment
        self.uav_network = uav_network
        self.users = users
        self.trajectory_history = trajectory_history

        self.uav_colors = {
            1: "royalblue",
            2: "tomato",
            3: "seagreen"
        }

    def plot_network(self):

        fig, ax = plt.subplots(figsize=(12, 9))

        # Draw the four traffic zones
        ax.axvline(x=500, color="black", linestyle="--", alpha=0.6)
        ax.axhline(y=500, color="black", linestyle="--", alpha=0.6)

        # Plot ground users according to their serving UAV
        for uav in self.uav_network.uavs:

            assigned_users = self.users[
                self.users["Associated_UAV"] == uav.uav_id
            ]

            color = self.uav_colors.get(
                uav.uav_id, "gray"
            )

            ax.scatter(
                assigned_users["X"],
                assigned_users["Y"],
                color=color,
                s=45,
                alpha=0.7,
                label=f"Users served by UAV {uav.uav_id}"
            )

            # Draw user-to-UAV connections
            for _, user in assigned_users.iterrows():

                ax.plot(
                    [user["X"], uav.x],
                    [user["Y"], uav.y],
                    linestyle=":",
                    color=color,
                    alpha=0.25,
                    linewidth=0.8
                )

        # Draw UAV trajectories
        if self.trajectory_history is not None:

            for uav in self.uav_network.uavs:

                trajectory = self.trajectory_history.get(
                    uav.uav_id, []
                )

                if len(trajectory) > 1:

                    x_positions = [
                        position[0] for position in trajectory
                    ]

                    y_positions = [
                        position[1] for position in trajectory
                    ]

                    color = self.uav_colors.get(
                        uav.uav_id, "gray"
                    )

                    ax.plot(
                        x_positions,
                        y_positions,
                        color=color,
                        linestyle="-",
                        linewidth=2.5,
                        marker="o",
                        markersize=5,
                        label=f"UAV {uav.uav_id} trajectory"
                    )

                    # Mark initial UAV position
                    ax.scatter(
                        x_positions[0],
                        y_positions[0],
                        marker="s",
                        color=color,
                        s=90,
                        edgecolors="black",
                        zorder=5
                    )

        # Plot final UAV positions
        for uav in self.uav_network.uavs:

            color = self.uav_colors.get(
                uav.uav_id, "gray"
            )

            ax.scatter(
                uav.x,
                uav.y,
                marker="^",
                color=color,
                s=220,
                edgecolors="black",
                zorder=6,
                label=f"UAV {uav.uav_id} final position"
            )

            ax.text(
                uav.x + 12,
                uav.y + 12,
                f"UAV {uav.uav_id}",
                fontsize=10,
                fontweight="bold"
            )

        # Configure graph
        ax.set_xlim(0, self.environment.area_width)
        ax.set_ylim(0, self.environment.area_height)

        ax.set_xlabel("X Coordinate (metres)")
        ax.set_ylabel("Y Coordinate (metres)")

        ax.set_title(
            "Multi-UAV Wireless Network - "
            "User Association and UAV Trajectories"
        )

        ax.grid(alpha=0.2)
        ax.legend(loc="upper right", fontsize=8)

        plt.tight_layout()
        plt.show()
