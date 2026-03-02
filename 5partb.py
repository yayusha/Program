import tkinter as tk
from tkinter import ttk
import requests
import threading
import queue
import time
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt

API_KEY = "4d6c7b3ad220440000dc23e7e8eeb69a"

CITIES = ["Kathmandu", "Pokhara", "Biratnagar", "Nepalgunj", "Dhangadhi"]

class WeatherApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Multi-threaded Weather Data Collector")
        self.root.geometry("900x600")

        self.queue = queue.Queue()

        self.create_widgets()

    def create_widgets(self):
        self.fetch_button = tk.Button(self.root, text="Fetch Weather", command=self.run_comparison)
        self.fetch_button.pack(pady=10)

        self.tree = ttk.Treeview(self.root, columns=("City", "Temp", "Humidity", "Pressure"), show="headings")
        self.tree.heading("City", text="City")
        self.tree.heading("Temp", text="Temperature (°C)")
        self.tree.heading("Humidity", text="Humidity (%)")
        self.tree.heading("Pressure", text="Pressure (hPa)")
        self.tree.pack(pady=10)

        self.time_label = tk.Label(self.root, text="")
        self.time_label.pack(pady=10)

        self.chart_frame = tk.Frame(self.root)
        self.chart_frame.pack()

    # api fetch 

    def fetch_weather(self, city):
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
        response = requests.get(url)
        data = response.json()

        temp = data["main"]["temp"]
        humidity = data["main"]["humidity"]
        pressure = data["main"]["pressure"]

        return (city, temp, humidity, pressure)

    # sequential 

    def fetch_sequential(self):
        results = []
        start = time.time()

        for city in CITIES:
            results.append(self.fetch_weather(city))

        end = time.time()
        return results, end - start

    # multithread

    def worker(self, city):
        result = self.fetch_weather(city)
        self.queue.put(result)

    def fetch_parallel(self):
        threads = []
        results = []

        start = time.time()

        for city in CITIES:
            t = threading.Thread(target=self.worker, args=(city,))
            threads.append(t)
            t.start()

        for t in threads:
            t.join()

        while not self.queue.empty():
            results.append(self.queue.get())

        end = time.time()

        return results, end - start

    # gui update

    def update_table(self, results):
        for row in self.tree.get_children():
            self.tree.delete(row)

        for result in results:
            self.tree.insert("", tk.END, values=result)

    def plot_chart(self, seq_time, par_time):
        for widget in self.chart_frame.winfo_children():
            widget.destroy()

        fig, ax = plt.subplots(figsize=(5, 4))
        ax.bar(["Sequential", "Parallel"], [seq_time, par_time])
        ax.set_ylabel("Time (seconds)")
        ax.set_title("Sequential vs Parallel Fetch Time")

        canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack()

    # main control 

    def run_comparison(self):
        self.fetch_button.config(state="disabled")

        # Run sequential
        seq_results, seq_time = self.fetch_sequential()

        # Run parallel
        par_results, par_time = self.fetch_parallel()

        # Update GUI
        self.update_table(par_results)
        self.time_label.config(text=f"Sequential: {seq_time:.2f}s | Parallel: {par_time:.2f}s")

        self.plot_chart(seq_time, par_time)

        self.fetch_button.config(state="normal")


if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherApp(root)
    root.mainloop()