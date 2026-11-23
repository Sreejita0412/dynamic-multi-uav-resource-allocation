
import numpy as np


class WirelessChannelModel:

    def __init__(
        self,
        uav_network,
        users,
        carrier_frequency_hz=2e9,
        noise_figure_db=7
    ):

        self.uavs = uav_network.uavs
        self.users = users.copy()

        self.carrier_frequency_hz = carrier_frequency_hz
        self.noise_figure_db = noise_figure_db
        self.speed_of_light = 3e8

    # Calculate 3D distance between user and UAV
    def calculate_distance(self, user, uav):

        dx = user["X"] - uav.x
        dy = user["Y"] - uav.y
        dz = uav.altitude

        distance = np.sqrt(dx**2 + dy**2 + dz**2)

        return max(distance, 1.0)

    # Calculate free-space path loss
    def calculate_path_loss(self, distance):

        path_loss = 20 * np.log10(
            (4 * np.pi * self.carrier_frequency_hz * distance)
            / self.speed_of_light
        )

        return path_loss

    # Convert transmission power into received power
    def calculate_received_power(self, power_w, path_loss_db):

        if power_w <= 0:
            return float("-inf")

        transmit_power_dbm = 10 * np.log10(power_w * 1000)

        return transmit_power_dbm - path_loss_db

    # Calculate background noise power
    def calculate_noise_power(self, bandwidth_mhz):

        bandwidth_hz = bandwidth_mhz * 1e6

        if bandwidth_hz <= 0:
            return float("-inf")

        return (
            -174
            + 10 * np.log10(bandwidth_hz)
            + self.noise_figure_db
        )

    # Convert dBm into milliwatts
    def dbm_to_mw(self, power_dbm):

        if not np.isfinite(power_dbm):
            return 0.0

        return 10 ** (power_dbm / 10)

    # Convert milliwatts into dBm
    def mw_to_dbm(self, power_mw):

        if power_mw <= 0:
            return float("-inf")

        return 10 * np.log10(power_mw)

    # Calculate interference from other UAVs
    def calculate_interference_power(
        self,
        user,
        serving_uav,
        bandwidth_mhz
    ):

        total_interference_mw = 0.0

        for interfering_uav in self.uavs:

            # Ignore the serving UAV
            if interfering_uav.uav_id == serving_uav.uav_id:
                continue

            # Find users served by the interfering UAV
            interfering_users = self.users[
                self.users["Associated_UAV"]
                == interfering_uav.uav_id
            ]

            # Total transmission power of interfering UAV
            total_power_w = interfering_users[
                "Allocated_Power_W"
            ].sum()

            if total_power_w <= 0:
                continue

            # Fraction of interfering power within
            # the victim user's bandwidth
            overlap_fraction = min(
                bandwidth_mhz / interfering_uav.max_bandwidth,
                1.0
            )

            effective_power_w = (
                total_power_w * overlap_fraction
            )

            # Distance from interfering UAV to target user
            distance = self.calculate_distance(
                user,
                interfering_uav
            )

            # Path loss of interfering signal
            path_loss = self.calculate_path_loss(distance)

            # Received interference power
            interference_dbm = self.calculate_received_power(
                effective_power_w,
                path_loss
            )

            # Convert to milliwatts before adding powers
            total_interference_mw += self.dbm_to_mw(
                interference_dbm
            )

        return self.mw_to_dbm(total_interference_mw)

    # Calculate SINR
    def calculate_sinr(
        self,
        received_power_dbm,
        interference_power_dbm,
        noise_power_dbm
    ):

        signal_mw = self.dbm_to_mw(received_power_dbm)

        interference_mw = self.dbm_to_mw(
            interference_power_dbm
        )

        noise_mw = self.dbm_to_mw(noise_power_dbm)

        total_unwanted_power = (
            interference_mw + noise_mw
        )

        if signal_mw <= 0 or total_unwanted_power <= 0:
            return float("-inf")

        sinr_linear = signal_mw / total_unwanted_power

        return 10 * np.log10(sinr_linear)

    # Calculate achievable data rate using Shannon capacity
    def calculate_data_rate(self, bandwidth_mhz, sinr_db):

        if bandwidth_mhz <= 0 or not np.isfinite(sinr_db):
            return 0.0

        sinr_linear = 10 ** (sinr_db / 10)

        data_rate_bps = (
            bandwidth_mhz * 1e6
            * np.log2(1 + sinr_linear)
        )

        return data_rate_bps / 1e6

    # Calculate all wireless channel conditions
    def calculate_channel_conditions(self):

        distances = []
        path_losses = []
        received_powers = []
        noise_powers = []
        interference_powers = []
        sinr_values = []
        data_rates = []

        for _, user in self.users.iterrows():

            # Find serving UAV
            serving_uav = next(
                (
                    uav for uav in self.uavs
                    if uav.uav_id == user["Associated_UAV"]
                ),
                None
            )

            if serving_uav is None:
                raise ValueError(
                    "No serving UAV found for a user."
                )

            distance = self.calculate_distance(
                user,
                serving_uav
            )

            path_loss = self.calculate_path_loss(distance)

            power_w = user["Allocated_Power_W"]

            bandwidth_mhz = user["Allocated_Bandwidth_MHz"]

            # Desired received signal
            received_power = self.calculate_received_power(
                power_w,
                path_loss
            )

            # Background noise
            noise_power = self.calculate_noise_power(
                bandwidth_mhz
            )

            # Interference from other UAVs
            interference_power = self.calculate_interference_power(
                user,
                serving_uav,
                bandwidth_mhz
            )

            # Calculate SINR
            sinr = self.calculate_sinr(
                received_power,
                interference_power,
                noise_power
            )

            # Calculate achievable data rate
            data_rate = self.calculate_data_rate(
                bandwidth_mhz,
                sinr
            )

            distances.append(distance)
            path_losses.append(path_loss)
            received_powers.append(received_power)
            noise_powers.append(noise_power)
            interference_powers.append(interference_power)
            sinr_values.append(sinr)
            data_rates.append(data_rate)

        # Store results in DataFrame
        self.users["Distance_3D_m"] = distances
        self.users["Path_Loss_dB"] = path_losses
        self.users["Received_Power_dBm"] = received_powers
        self.users["Noise_Power_dBm"] = noise_powers
        self.users["Interference_Power_dBm"] = interference_powers
        self.users["SINR_dB"] = sinr_values
        self.users["Achievable_Rate_Mbps"] = data_rates

        return self.users

    # Display channel results
    def display_channel_results(self):

        print("\n===== WIRELESS CHANNEL RESULTS =====")

        print(
            "\nCarrier Frequency:",
            self.carrier_frequency_hz / 1e9,
            "GHz"
        )

        print(
            "Average Distance:",
            f"{self.users['Distance_3D_m'].mean():.2f} metres"
        )

        print(
            "Average Path Loss:",
            f"{self.users['Path_Loss_dB'].mean():.2f} dB"
        )

        print(
            "Average Received Power:",
            f"{self.users['Received_Power_dBm'].mean():.2f} dBm"
        )

        print(
            "Average Interference Power:",
            f"{self.users['Interference_Power_dBm'].mean():.2f} dBm"
        )

        print(
            "Average SINR:",
            f"{self.users['SINR_dB'].mean():.2f} dB"
        )

        print(
            "Total Achievable Data Rate:",
            f"{self.users['Achievable_Rate_Mbps'].sum():.2f} Mbps"
        )

        print(
            "Average User Data Rate:",
            f"{self.users['Achievable_Rate_Mbps'].mean():.2f} Mbps"
        )

        print("====================================")
