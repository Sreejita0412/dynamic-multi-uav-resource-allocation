
class EnergyModel:

    def __init__(self, uav_network, time_step_seconds=60):

        self.uav_network = uav_network
        self.time_step_seconds = time_step_seconds

        # Generic UAV energy assumptions
        self.battery_capacity_wh = 100
        self.hover_power_w = 150
        self.movement_power_w = 200

        # Store initial UAV positions to detect movement
        self.previous_positions = {}

        for uav in self.uav_network.uavs:
            self.previous_positions[uav.uav_id] = (
                uav.x, uav.y
            )

    def calculate_energy_consumption(self, users):

        results = []

        for uav in self.uav_network.uavs:

            # Find users connected to this UAV
            uav_users = users[
                users["Associated_UAV"] == uav.uav_id
            ]

            # Calculate transmission power
            transmission_power = uav_users[
                "Allocated_Power_W"
            ].sum()

            # Calculate distance travelled
            previous_x, previous_y = (
                self.previous_positions[uav.uav_id]
            )

            distance = (
                (uav.x - previous_x) ** 2
                + (uav.y - previous_y) ** 2
            ) ** 0.5

            # Select flight power based on movement
            if distance > 0.01:
                flight_power = self.movement_power_w
                flight_mode = "Moving"
            else:
                flight_power = self.hover_power_w
                flight_mode = "Hovering"

            # Total power consumption
            total_power = flight_power + transmission_power

            # Calculate energy consumed in Wh
            energy_wh = total_power * (
                self.time_step_seconds / 3600
            )

            # Calculate battery percentage consumed
            battery_used = (
                energy_wh / self.battery_capacity_wh
            ) * 100

            # Update UAV battery
            uav.battery = max(
                0, uav.battery - battery_used
            )

            # Update previous position
            self.previous_positions[uav.uav_id] = (
                uav.x, uav.y
            )

            results.append({

                "UAV_ID": uav.uav_id,
                "Flight_Mode": flight_mode,
                "Flight_Power_W": flight_power,
                "Transmission_Power_W": transmission_power,
                "Total_Power_W": total_power,
                "Energy_Consumed_Wh": energy_wh,
                "Remaining_Battery_Percent": uav.battery

            })

        return results

    def display_energy_results(self, results):

        print("\n========== UAV ENERGY CONSUMPTION ==========")

        for result in results:

            print(
                f"UAV {result['UAV_ID']}: "
                f"Mode = {result['Flight_Mode']}, "
                f"Flight Power = {result['Flight_Power_W']:.2f} W, "
                f"Transmission Power = "
                f"{result['Transmission_Power_W']:.2f} W, "
                f"Total Power = {result['Total_Power_W']:.2f} W, "
                f"Energy = {result['Energy_Consumed_Wh']:.4f} Wh, "
                f"Battery = "
                f"{result['Remaining_Battery_Percent']:.2f}%"
            )

        print("============================================")
