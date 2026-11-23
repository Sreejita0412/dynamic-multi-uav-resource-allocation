
import numpy as np


class PerformanceMetrics:

    def __init__(self, users, energy_results):

        self.users = users.copy()
        self.energy_results = energy_results

    def calculate_metrics(self):

        rates = self.users["Achievable_Rate_Mbps"].to_numpy()

        total_throughput = np.sum(rates)
        average_throughput = np.mean(rates) if len(rates) > 0 else 0

        # Jain's Fairness Index
        numerator = np.sum(rates) ** 2
        denominator = len(rates) * np.sum(rates ** 2)

        fairness = (
            numerator / denominator if denominator > 0 else 0
        )

        # Include flight and transmission power
        total_power = sum(
            result["Total_Power_W"]
            for result in self.energy_results
        )

        # Network energy efficiency
        energy_efficiency = (
            total_throughput / total_power
            if total_power > 0 else 0
        )

        return {

            "Total Throughput (Mbps)": total_throughput,

            "Average Throughput (Mbps)": average_throughput,

            "Jain's Fairness Index": fairness,

            "Total UAV Power Consumption (W)": total_power,

            "Energy Efficiency (Mbps/W)": energy_efficiency

        }

    def display_metrics(self):

        metrics = self.calculate_metrics()

        print("\n========== NETWORK PERFORMANCE METRICS ==========")

        for metric, value in metrics.items():

            print(f"{metric}: {value:.4f}")

        print("==================================================")
