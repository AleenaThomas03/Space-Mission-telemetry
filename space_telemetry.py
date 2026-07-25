import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import random
import csv

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class TelemetryDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Space Mission Telemetry Dashboard")
        self.root.geometry("1100x650")

        self.running = False
        self.csv_data = []
        self.csv_index = 0

        self.time_history = []
        self.alt_history = []

        self.current_time = 0

        self.altitude = 0
        self.velocity = 0
        self.battery = 100
        self.temperature = 20
        self.signal = 100
        self.anomaly = "OK"

        self.build_ui()
        self.update_loop()

    def build_ui(self):
        left = ttk.Frame(self.root, padding=10)
        left.pack(side="left", fill="y")

        right = ttk.Frame(self.root, padding=10)
        right.pack(side="right", fill="both", expand=True)

        title = ttk.Label(left, text="Telemetry Values", font=("Arial", 14, "bold"))
        title.grid(row=0, column=0, columnspan=2, pady=(0, 10), sticky="w")

        self.altitude_var = tk.StringVar(value="0 km")
        self.velocity_var = tk.StringVar(value="0 km/s")
        self.battery_var = tk.StringVar(value="100 %")
        self.temperature_var = tk.StringVar(value="20 °C")
        self.signal_var = tk.StringVar(value="100 %")
        self.anomaly_var = tk.StringVar(value="OK")

        labels = [
            ("Altitude:", self.altitude_var),
            ("Velocity:", self.velocity_var),
            ("Battery:", self.battery_var),
            ("Temperature:", self.temperature_var),
            ("Signal Strength:", self.signal_var),
            ("Anomaly Status:", self.anomaly_var),
        ]

        self.anomaly_status_label = None

        for i, (text, var) in enumerate(labels, start=1):
            ttk.Label(left, text=text).grid(row=i, column=0, sticky="w", pady=4)
            if text == "Anomaly Status:":
                self.anomaly_status_label = ttk.Label(left, textvariable=var, foreground="green")
                self.anomaly_status_label.grid(row=i, column=1, sticky="w", pady=4)
            else:
                ttk.Label(left, textvariable=var).grid(row=i, column=1, sticky="w", pady=4)

        btn_frame = ttk.Frame(left)
        btn_frame.grid(row=8, column=0, columnspan=2, pady=(15, 5), sticky="w")

        ttk.Button(btn_frame, text="Start Simulation", command=self.start).pack(side="left", padx=3)
        ttk.Button(btn_frame, text="Stop", command=self.stop).pack(side="left", padx=3)
        ttk.Button(btn_frame, text="Load CSV", command=self.load_csv).pack(side="left", padx=3)
        ttk.Button(btn_frame, text="Reset", command=self.reset).pack(side="left", padx=3)

        self.file_label = ttk.Label(left, text="CSV: Not loaded", wraplength=260)
        self.file_label.grid(row=9, column=0, columnspan=2, sticky="w", pady=(10, 0))

        graph_title = ttk.Label(right, text="Altitude vs Time", font=("Arial", 14, "bold"))
        graph_title.pack(anchor="w")

        self.fig = Figure(figsize=(7, 5), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.ax.set_xlabel("Time")
        self.ax.set_ylabel("Altitude (km)")
        self.ax.set_title("Altitude vs Time")
        self.ax.grid(True)

        self.line, = self.ax.plot([], [], color="blue", marker="o", linewidth=2)

        self.canvas = FigureCanvasTkAgg(self.fig, master=right)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        self.canvas.draw()

    def start(self):
        self.running = True

    def stop(self):
        self.running = False

    def reset(self):
        self.running = False
        self.csv_index = 0
        self.time_history.clear()
        self.alt_history.clear()
        self.current_time = 0
        self.altitude = 0
        self.velocity = 0
        self.battery = 100
        self.temperature = 20
        self.signal = 100
        self.anomaly = "OK"

        self.update_labels()
        self.line.set_data([], [])
        self.ax.relim()
        self.ax.autoscale_view()
        self.canvas.draw_idle()

    def load_csv(self):
        path = filedialog.askopenfilename(
            title="Select telemetry CSV",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if not path:
            return

        self.csv_data = []
        self.csv_index = 0

        try:
            with open(path, newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    try:
                        self.csv_data.append({
                            "time": float(row.get("time", 0)),
                            "altitude": float(row.get("altitude", 0)),
                            "velocity": float(row.get("velocity", 0)),
                            "battery": float(row.get("battery", 0)),
                            "temperature": float(row.get("temperature", 0)),
                            "signal": float(row.get("signal", 0)),
                        })
                    except ValueError:
                        continue

            self.file_label.config(text=f"CSV: {path}")
            messagebox.showinfo("Loaded", f"Loaded {len(self.csv_data)} rows from CSV.")

        except Exception as e:
            messagebox.showerror("Error", f"Could not load CSV:\n{e}")

    def update_loop(self):
        if self.running:
            if self.csv_data:
                if self.csv_index < len(self.csv_data):
                    row = self.csv_data[self.csv_index]
                    self.current_time = row["time"]
                    self.altitude = row["altitude"]
                    self.velocity = row["velocity"]
                    self.battery = row["battery"]
                    self.temperature = row["temperature"]
                    self.signal = row["signal"]
                    self.csv_index += 1
                else:
                    self.csv_index = 0
                    row = self.csv_data[self.csv_index]
                    self.current_time = row["time"]
                    self.altitude = row["altitude"]
                    self.velocity = row["velocity"]
                    self.battery = row["battery"]
                    self.temperature = row["temperature"]
                    self.signal = row["signal"]
                    self.csv_index += 1
            else:
                self.current_time += 1
                self.altitude = random.uniform(350, 420)
                self.velocity = random.uniform(7.3, 7.9)
                self.battery = random.uniform(20, 100)
                self.temperature = random.uniform(-10, 55)
                self.signal = random.uniform(10, 100)

            self.anomaly = self.detect_anomaly()
            self.time_history.append(self.current_time)
            self.alt_history.append(self.altitude)

            if len(self.time_history) > 100:
                self.time_history = self.time_history[-100:]
                self.alt_history = self.alt_history[-100:]

            self.update_labels()
            self.update_plot()

        self.root.after(500, self.update_loop)

    def detect_anomaly(self):
        issues = []
        if self.battery < 30:
            issues.append("Low battery")
        if self.temperature < -5 or self.temperature > 50:
            issues.append("Temperature out of range")
        if self.signal < 30:
            issues.append("Weak signal")
        if self.altitude < 330 or self.altitude > 450:
            issues.append("Altitude abnormal")

        return "OK" if not issues else " | ".join(issues)

    def update_labels(self):
        self.altitude_var.set(f"{self.altitude:.1f} km")
        self.velocity_var.set(f"{self.velocity:.2f} km/s")
        self.battery_var.set(f"{self.battery:.1f} %")
        self.temperature_var.set(f"{self.temperature:.1f} °C")
        self.signal_var.set(f"{self.signal:.1f} %")
        self.anomaly_var.set(self.anomaly)

        if self.anomaly == "OK":
            self.anomaly_status_label.config(foreground="green")
        else:
            self.anomaly_status_label.config(foreground="red")

    def update_plot(self):
        self.line.set_data(self.time_history, self.alt_history)
        self.ax.relim()
        self.ax.autoscale_view()
        self.canvas.draw_idle()


def main():
    root = tk.Tk()
    app = TelemetryDashboard(root)
    root.mainloop()


if __name__ == "__main__":
    main()