import psutil
import time
import tkinter as tk
from collections import deque
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Get available interfaces
interfaces = psutil.net_if_stats().keys()

# Data storage
upload_data = deque([0]*20, maxlen=20)
download_data = deque([0]*20, maxlen=20)

total_data = 0  # daily usage (MB)

# GUI
root = tk.Tk()
root.title("Network Monitor")
root.geometry("900x550")
root.configure(bg="#1e1e1e")  # dark mode

# Dropdown for interface selection
selected_interface = tk.StringVar(value=list(interfaces)[0])

dropdown = tk.OptionMenu(root, selected_interface, *interfaces)
dropdown.pack()

# Labels
upload_label = tk.Label(root, text="Upload: 0 Mbps", fg="white", bg="#1e1e1e")
upload_label.pack()

download_label = tk.Label(root, text="Download: 0 Mbps", fg="white", bg="#1e1e1e")
download_label.pack()

total_label = tk.Label(root, text="Daily Usage: 0 MB", fg="cyan", bg="#1e1e1e")
total_label.pack()

# Graph
fig, ax = plt.subplots()
canvas = FigureCanvasTkAgg(fig, master=root)
canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

prev = psutil.net_io_counters(pernic=True)

def update():
    global prev, total_data

    curr = psutil.net_io_counters(pernic=True)
    iface = selected_interface.get()

    if iface not in curr:
        root.after(1000, update)
        return

    upload = (curr[iface].bytes_sent - prev[iface].bytes_sent) * 8 / 1_000_000
    download = (curr[iface].bytes_recv - prev[iface].bytes_recv) * 8 / 1_000_000

    # Update total usage (MB)
    total_data += (upload + download) / 8

    prev = curr

    upload_data.append(upload)
    download_data.append(download)

    # Update labels
    upload_label.config(text=f"Upload: {upload:.2f} Mbps")
    download_label.config(text=f"Download: {download:.2f} Mbps")
    total_label.config(text=f"Daily Usage: {total_data:.2f} MB")

    # Plot
    ax.clear()
    ax.plot(upload_data, label="Upload")
    ax.plot(download_data, label="Download")
    ax.legend()
    ax.set_facecolor("#2b2b2b")
    fig.patch.set_facecolor("#1e1e1e")
    ax.tick_params(colors='white')
    ax.set_title("Network Usage", color="white")

    canvas.draw()

    root.after(1000, update)

update()
root.mainloop()