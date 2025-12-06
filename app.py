import customtkinter as ctk
import sys
import threading
import re
import tkinter as tk
from tkinter import filedialog, messagebox
from station_parser import parse_station_file
from monitor import WifiMonitor
from log_analyzer import parse_log_file, calculate_stats
from validation import validate_target_and_port, sanitize_filename
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.dates as mdates
import json
import os
from network_info import get_interface_info, get_wifi_channel, get_all_interfaces

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Network Monitor")
        self.geometry("1000x700")

        self.monitor = WifiMonitor(log_callback=self.log_message, stats_callback=self.update_stats)
        self.stations = []
        self.station_names = []
        
        # Grid layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(9, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="Network Monitor", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        self.load_btn = ctk.CTkButton(self.sidebar_frame, text="Load STATION.dat", command=self.load_station_file)
        self.load_btn.grid(row=1, column=0, padx=20, pady=10)

        self.analyze_btn = ctk.CTkButton(self.sidebar_frame, text="Analyze Log", command=self.analyze_log_file)
        self.analyze_btn.grid(row=2, column=0, padx=20, pady=(0, 10))

        self.station_label = ctk.CTkLabel(self.sidebar_frame, text="Select Station / IP:", anchor="w")
        self.station_label.grid(row=3, column=0, padx=20, pady=(10, 0))

        self.station_combobox = ctk.CTkComboBox(self.sidebar_frame, values=[], command=self.on_station_select)
        self.station_combobox.grid(row=4, column=0, padx=20, pady=(0, 10))
        
        self.port_label = ctk.CTkLabel(self.sidebar_frame, text="TCP Port (Optional):", anchor="w")
        self.port_label.grid(row=5, column=0, padx=20, pady=(10, 0))
        
        self.port_frame = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
        self.port_frame.grid(row=6, column=0, padx=20, pady=(0, 10), sticky="ew")
        
        self.port_var = ctk.BooleanVar(value=False)
        self.port_checkbox = ctk.CTkCheckBox(self.port_frame, text="", variable=self.port_var, width=24, command=self.toggle_port_entry)
        self.port_checkbox.pack(side="left", padx=(0, 5))
        
        self.port_entry = ctk.CTkEntry(self.port_frame)
        self.port_entry.pack(side="left", fill="x", expand=True)
        
        self.start_btn = ctk.CTkButton(self.sidebar_frame, text="Start Monitoring", fg_color="green", hover_color="darkgreen", command=self.start_monitoring)
        self.start_btn.grid(row=7, column=0, padx=20, pady=10)

        self.stop_btn = ctk.CTkButton(self.sidebar_frame, text="Stop Monitoring", fg_color="red", hover_color="darkred", command=self.stop_monitoring, state="disabled")
        self.stop_btn.grid(row=8, column=0, padx=20, pady=10, sticky="n")

        # Main Content
        self.main_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_frame.grid(row=0, column=1, sticky="nsew")
        self.main_frame.grid_rowconfigure(2, weight=1)
        self.main_frame.grid_columnconfigure(0, weight=1)

        # Network Info Panel
        self.network_info_frame = ctk.CTkFrame(self.main_frame)
        self.network_info_frame.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")
        
        # Title and interface selector
        title_frame = ctk.CTkFrame(self.network_info_frame, fg_color="transparent")
        title_frame.grid(row=0, column=0, columnspan=4, padx=10, pady=(10, 5), sticky="ew")
        
        ctk.CTkLabel(title_frame, text="Network Interface:", 
                    font=ctk.CTkFont(size=14, weight="bold")).pack(side="left", padx=(0, 10))
        
        # Get all interfaces
        self.available_interfaces = get_all_interfaces()
        interface_names = [iface['name'] for iface in self.available_interfaces]
        
        self.interface_combobox = ctk.CTkComboBox(title_frame, values=interface_names, 
                                                   command=self.on_interface_select, width=300)
        self.interface_combobox.pack(side="left", padx=(0, 10))
        
        # Button to open Location Settings
        self.settings_btn = ctk.CTkButton(title_frame, text="⚙️ Location Settings", width=120,
                                         command=self.open_location_settings,
                                         font=ctk.CTkFont(size=12))
        self.settings_btn.pack(side="left")
        
        # Set default to first interface
        if interface_names:
            self.interface_combobox.set(interface_names[0])
            self.selected_interface = interface_names[0]
        
        # Create labels for network info
        self.net_info_labels = {}
        labels_config = [
            ('interface', 'Interface:', 1, 0),
            ('ip', 'IP:', 1, 2),
            ('gateway', 'Gateway:', 2, 0),
            ('netmask', 'Subnet:', 2, 2),
            ('mac', 'MAC:', 3, 0),
            ('dhcp', 'DHCP Server:', 3, 2),
            ('dns', 'DNS:', 4, 0),
            ('wifi_channel', 'Wi-Fi:', 4, 2)
        ]
        
        for key, label_text, row, col in labels_config:
            ctk.CTkLabel(self.network_info_frame, text=label_text, 
                        font=ctk.CTkFont(size=12)).grid(row=row, column=col, padx=(10, 5), pady=2, sticky="w")
            self.net_info_labels[key] = ctk.CTkLabel(self.network_info_frame, text="Loading...", 
                                                     font=ctk.CTkFont(size=12))
            self.net_info_labels[key].grid(row=row, column=col+1, padx=(0, 10), pady=2, sticky="w")

        # Dashboard
        self.dashboard_frame = ctk.CTkFrame(self.main_frame)
        self.dashboard_frame.grid(row=1, column=0, padx=20, pady=(10, 20), sticky="ew")
        
        self.stats_labels = {}
        periods = ['1m', '10m', '1h', '1d']
        
        for i, period in enumerate(periods):
            frame = ctk.CTkFrame(self.dashboard_frame)
            frame.grid(row=0, column=i, padx=10, pady=10, sticky="nsew")
            self.dashboard_frame.grid_columnconfigure(i, weight=1)
            
            ctk.CTkLabel(frame, text=f"Current {period}", font=ctk.CTkFont(weight="bold")).pack(pady=5)
            
            self.stats_labels[period] = {
                'loss': ctk.CTkLabel(frame, text="Loss: 0%"),
                'rtt': ctk.CTkLabel(frame, text="Avg RTT: 0ms"),
                'sent': ctk.CTkLabel(frame, text="Sent: 0"),
                'lost': ctk.CTkLabel(frame, text="Lost: 0")
            }
            
            self.stats_labels[period]['loss'].pack()
            self.stats_labels[period]['rtt'].pack()
            self.stats_labels[period]['sent'].pack()
            self.stats_labels[period]['lost'].pack()

        # Log Viewer
        self.log_frame = ctk.CTkFrame(self.main_frame)
        self.log_frame.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="nsew")
        self.log_frame.grid_rowconfigure(0, weight=1)
        self.log_frame.grid_columnconfigure(0, weight=1)

        self.log_textbox = ctk.CTkTextbox(self.log_frame, width=400)
        self.log_textbox.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        
        # Configure tags for color coding
        self.log_textbox.tag_config("error", foreground="#FF5555")   # Red
        self.log_textbox.tag_config("warning", foreground="#FFAA00") # Orange
        self.log_textbox.tag_config("success", foreground="#55FF55") # Green
        self.log_textbox.tag_config("normal", foreground="#DCE4EE")  # Default Text Color
        
        self.log_textbox.configure(state="disabled")

        # Load default if exists
        try:
            self.load_stations("STATION.dat")
        except:
            pass
            
        # Load Config
        self.config = self.load_config()
        last_station = self.config.get("last_station", "8.8.8.8")
        
        # Set the combobox value
        # If it's in the list, select it properly (to trigger port fill if needed)
        # If not, just set the text (like for 8.8.8.8)
        self.station_combobox.set(last_station)
        self.on_station_select(last_station)
        
        # Bind close event
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Set Icon
        try:
            icon_path = self.resource_path("icon.ico")
            self.iconbitmap(icon_path)
        except Exception as e:
            print(f"Error setting icon: {e}")
        
        # Start network info update
        self.update_network_info()

    def resource_path(self, relative_path):
        """ Get absolute path to resource, works for dev and for PyInstaller """
        try:
            # PyInstaller creates a temp folder and stores path in _MEIPASS
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.abspath(".")

        return os.path.join(base_path, relative_path)

    def on_interface_select(self, choice):
        """Called when user selects a different interface."""
        self.selected_interface = choice
        self.update_network_info()

    def open_location_settings(self):
        """Open Windows Location Settings page."""
        try:
            os.system('start ms-settings:privacy-location')
        except Exception as e:
            print(f"Error opening settings: {e}")
            tk.messagebox.showerror("Error", "Could not open settings page.")

    def update_network_info(self):
        """Update network interface information."""
        try:
            info = get_interface_info(self.selected_interface)
            wifi_channel = get_wifi_channel()
            
            self.net_info_labels['interface'].configure(text=info['interface'])
            self.net_info_labels['ip'].configure(text=info['ip'])
            self.net_info_labels['gateway'].configure(text=info['gateway'])
            self.net_info_labels['netmask'].configure(text=info['netmask'])
            self.net_info_labels['mac'].configure(text=info['mac'])
            self.net_info_labels['dhcp'].configure(text=info['dhcp'])
            self.net_info_labels['dns'].configure(text=info['dns'])
            self.net_info_labels['wifi_channel'].configure(text=wifi_channel if wifi_channel else 'N/A')
        except Exception as e:
            print(f"Error updating network info: {e}")
        
        # Schedule next update in 60 seconds
        self.after(60000, self.update_network_info)

    def load_config(self):
        try:
            if os.path.exists("config.json"):
                with open("config.json", "r") as f:
                    return json.load(f)
        except Exception as e:
            print(f"Error loading config: {e}")
        return {}

    def save_config(self):
        try:
            self.config["last_station"] = self.station_combobox.get()
            with open("config.json", "w") as f:
                json.dump(self.config, f)
        except Exception as e:
            print(f"Error saving config: {e}")

    def on_closing(self):
        self.save_config()
        self.stop_monitoring()
        self.destroy()

    def load_station_file(self):
        filename = filedialog.askopenfilename(filetypes=[("DAT files", "*.dat"), ("All files", "*.*")])
        if filename:
            self.load_stations(filename)

    def analyze_log_file(self):
        filename = filedialog.askopenfilename(filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if not filename:
            return
            
        data = parse_log_file(filename)
        if not data:
            tk.messagebox.showerror("Error", "Could not parse log file or file is empty.")
            return
            
        stats = calculate_stats(data)
        
        # Create Report Window
        report_window = ctk.CTkToplevel(self)
        report_window.title(f"Log Analysis - {filename.split('/')[-1]}")
        report_window.geometry("1000x800")
        
        # Stats Frame
        stats_frame = ctk.CTkFrame(report_window)
        stats_frame.pack(fill="x", padx=20, pady=20)
        
        # Display Stats
        ctk.CTkLabel(stats_frame, text="Statistics", font=ctk.CTkFont(size=18, weight="bold")).grid(row=0, column=0, columnspan=4, pady=10)
        
        labels = [
            f"Total Pings: {stats['total']}",
            f"Success: {stats['success']}",
            f"Failed: {stats['failed']}",
            f"Loss: {stats['loss_percent']:.2f}%",
            f"Avg RTT: {stats['avg_rtt']:.2f}ms",
            f"Min RTT: {stats['min_rtt']}ms",
            f"Max RTT: {stats['max_rtt']}ms",
            f"Duration: {stats['duration']}"
        ]
        
        for i, label_text in enumerate(labels):
            ctk.CTkLabel(stats_frame, text=label_text, font=ctk.CTkFont(size=14)).grid(row=1 + i//4, column=i%4, padx=20, pady=5)
            
        # Chart Frame
        chart_frame = ctk.CTkFrame(report_window)
        chart_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Create Chart
        fig, ax = plt.subplots(figsize=(10, 6), dpi=100)
        fig.patch.set_facecolor('#2b2b2b') # Dark background
        ax.set_facecolor('#2b2b2b')
        
        timestamps = [x['timestamp'] for x in data]
        rtts = [x['rtt'] if x['rtt'] is not None else 0 for x in data]
        
        # Plot successful pings
        success_times = [x['timestamp'] for x in data if x['status'] == 'success']
        success_rtts = [x['rtt'] for x in data if x['status'] == 'success']
        
        ax.plot(success_times, success_rtts, color='#55FF55', linewidth=1, label='RTT (ms)')
        
        # Plot timeouts (as red dots at max RTT or fixed height)
        timeout_times = [x['timestamp'] for x in data if x['status'] == 'timeout']
        if timeout_times:
            # Plot timeouts at the top of the graph or a fixed high value
            y_max = max(success_rtts) if success_rtts else 100
            ax.scatter(timeout_times, [y_max * 1.05] * len(timeout_times), color='#FF5555', marker='x', label='Timeout')
            
        ax.set_title('Response Time Over Time', color='white')
        ax.set_xlabel('Time', color='white')
        ax.set_ylabel('RTT (ms)', color='white')
        ax.tick_params(axis='x', colors='white')
        ax.tick_params(axis='y', colors='white')
        ax.spines['bottom'].set_color('white')
        ax.spines['top'].set_color('white')
        ax.spines['left'].set_color('white')
        ax.spines['right'].set_color('white')
        
        # Format X axis dates
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
        fig.autofmt_xdate()
        
        ax.legend()
        
        canvas = FigureCanvasTkAgg(fig, master=chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        
        # Cleanup function to close matplotlib figure when window is closed
        def on_report_close():
            plt.close(fig)
            report_window.destroy()
        
        report_window.protocol("WM_DELETE_WINDOW", on_report_close)

    def load_stations(self, filepath):
        self.stations = parse_station_file(filepath)
        self.station_names = [f"{s['name']} ({s['address']})" for s in self.stations]
        self.station_combobox.configure(values=self.station_names)
        if self.station_names:
            self.station_combobox.set(self.station_names[0])
            self.on_station_select(self.station_names[0])
        self.log_message(f"Loaded {len(self.stations)} stations from {filepath}")

    def on_station_select(self, choice):
        # Find the station and fill port
        for s in self.stations:
            if choice == f"{s['name']} ({s['address']})":
                self.port_entry.delete(0, "end")
                if s['port']:
                    self.port_entry.insert(0, s['port'])
                    #self.port_checkbox.select()
                else:
                    self.port_checkbox.deselect()
                self.toggle_port_entry()
                break

    def toggle_port_entry(self):
        if self.port_checkbox.get():
            self.port_entry.configure(state="normal")
        else:
            self.port_entry.configure(state="disabled")

    def start_monitoring(self):
        selection = self.station_combobox.get()
        if not selection:
            messagebox.showerror("Error", "Please select a station or enter a target.")
            return

        # Determine target
        target = selection
        # Check if it matches a known station format "Name (Address)"
        for s in self.stations:
            if selection == f"{s['name']} ({s['address']})":
                target = s['address']
                break
        
        port = None
        if self.port_checkbox.get():
            port = self.port_entry.get().strip()
        
        # Validate target and port before starting
        is_valid, error_msg = validate_target_and_port(target, port if port else None)
        if not is_valid:
            messagebox.showerror("Validation Error", error_msg)
            self.log_message(f"Validation Error: {error_msg}")
            return
        
        # Generate log filename
        # Use the name if available, otherwise the address
        log_name = "unknown"
        for s in self.stations:
            if selection == f"{s['name']} ({s['address']})":
                log_name = s['name']
                break
        
        if log_name == "unknown":
            log_name = target
            
        sanitized_name = sanitize_filename(log_name)
        log_file = f"ping_result_{sanitized_name}.txt"
        
        # Start monitoring and check for errors
        success, msg = self.monitor.start_monitoring(target, port if port else None, log_file_path=log_file)
        if not success:
            messagebox.showerror("Error", msg)
            self.log_message(f"Error: {msg}")
            return
        
        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.station_combobox.configure(state="disabled")
        self.port_checkbox.configure(state="disabled")
        self.port_entry.configure(state="disabled")
        self.log_message(f"Started monitoring: {target} (Port: {port if port else 'None'})")
        self.log_message(f"Logging to: {log_file}")

    def _sanitize_filename(self, filename):
        """Deprecated: use sanitize_filename from validation module instead."""
        return sanitize_filename(filename)

    def stop_monitoring(self):
        self.monitor.stop_monitoring()
        self.start_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        self.station_combobox.configure(state="normal")
        self.port_checkbox.configure(state="normal")
        self.toggle_port_entry() # Reset state based on checkbox
        self.log_message("Stopped monitoring.")

    def log_message(self, message):
        # Thread safe update
        self.after(0, self._append_log, message)

    def _append_log(self, message):
        self.log_textbox.configure(state="normal")
        
        tag = "normal"
        
        # Determine tag based on content
        if "Request timed out" in message or "Error" in message or "Failed" in message:
            tag = "error"
        else:
            # Check for RTT
            match = re.search(r"time=(\d+)ms", message)
            if match:
                rtt = int(match.group(1))
                if rtt < 10:
                    tag = "success"
                elif rtt > 500:
                    tag = "warning"
        
        self.log_textbox.insert("end", message + "\n", tag)
        self.log_textbox.see("end")
        self.log_textbox.configure(state="disabled")

    def update_stats(self, stats):
        # Thread safe update
        self.after(0, self._update_stats_gui, stats)

    def _update_stats_gui(self, stats):
        for period, data in stats.items():
            if period in self.stats_labels:
                # Loss % Coloring
                loss_pct = data['loss_percent']
                loss_color = "#DCE4EE" # Default
                if loss_pct == 0:
                    loss_color = "#55FF55" # Green
                elif loss_pct <= 5:
                    loss_color = "#FFAA00" # Orange
                else:
                    loss_color = "#FF5555" # Red
                
                self.stats_labels[period]['loss'].configure(text=f"Loss: {loss_pct:.1f}%", text_color=loss_color)

                # Avg RTT Coloring
                avg_rtt = data['avg_rtt']
                rtt_color = "#DCE4EE" # Default
                if avg_rtt < 10 and avg_rtt > 0: # Only green if we actually have data
                    rtt_color = "#55FF55" # Green
                elif avg_rtt > 500:
                    rtt_color = "#FFAA00" # Orange
                
                self.stats_labels[period]['rtt'].configure(text=f"Avg RTT: {avg_rtt:.1f}ms", text_color=rtt_color)
                
                self.stats_labels[period]['sent'].configure(text=f"Sent: {data['sent']}")
                
                # Lost Count Coloring - Always Red if > 0
                lost_count = data['lost']
                lost_color = "#FF5555" if lost_count > 0 else "#DCE4EE"
                self.stats_labels[period]['lost'].configure(text=f"Lost: {lost_count}", text_color=lost_color)

if __name__ == "__main__":
    app = App()
    app.mainloop()
