import subprocess
import threading
import time
import datetime
import re
import socket
from collections import deque
from validation import is_valid_hostname_or_ip, sanitize_port, sanitize_filename

class WifiMonitor:
    def __init__(self, log_callback=None, stats_callback=None):
        self.target = None
        self.running = False
        self.log_callback = log_callback
        self.stats_callback = stats_callback
        self.log_file_path = "ping_result.txt"
        
        # Statistics storage
        # We store results as (timestamp, success, rtt)
        self.history = deque()
        
    def start_monitoring(self, target, port=None, log_file_path=None):
        if self.running:
            return False, "Monitoring already running"
        
        # Validate target
        if not target or not is_valid_hostname_or_ip(target):
            return False, f"Invalid target: must be a valid hostname or IP address"
        
        # Validate and convert port
        if port is not None:
            port = sanitize_port(port)
            if port is None and port != 0:  # 0 was explicitly passed, not None
                return False, "Invalid port: must be between 1 and 65535"
        
        self.target = target
        self.port = port
        if log_file_path:
            self.log_file_path = log_file_path
        self.running = True
        self.thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.thread.start()
        return True, "Monitoring started successfully"
        
    def stop_monitoring(self):
        self.running = False
        if hasattr(self, 'thread'):
            self.thread.join(timeout=1.0)
            
    def _monitor_loop(self):
        while self.running:
            timestamp = datetime.datetime.now()
            formatted_time = timestamp.strftime('%Y-%m-%d %H:%M:%S')
            
            try:
                # Run ping command
                # -n 1 for Windows, -c 1 for Linux (but user is on Windows)
                # -w 1000 timeout in ms
                command = ['ping', self.target, '-n', '1', '-w', '1000']
                
                # Use subprocess to run the command
                # We need to capture output to parse RTT
                # On Windows, use CREATE_NO_WINDOW to prevent console window from appearing
                import sys
                if sys.platform == 'win32':
                    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, 
                                          creationflags=subprocess.CREATE_NO_WINDOW)
                else:
                    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                
                output = result.stdout
                success = result.returncode == 0
                rtt = 0
                
                log_message = ""
                
                if success:
                    # Parse RTT from output
                    # Example output line: "Reply from 8.8.8.8: bytes=32 time=14ms TTL=116"
                    # Parse RTT from output using regex to handle different languages (e.g. time=, temps=)
                    # English: time=14ms, time<1ms
                    # French: temps=55 ms
                    match = re.search(r"(?:time|temps)[=<](\d+)", output, re.IGNORECASE)
                    if match:
                        rtt = int(match.group(1))
                    else:
                        rtt = 0
                    
                    log_message = f"{formatted_time} Reply from {self.target}: time={rtt}ms"
                else:
                    log_message = f"{formatted_time} Request timed out."
                    
                # Log to file
                with open(self.log_file_path, "a") as f:
                    f.write(log_message + "\n")
                    
                # Update GUI Log
                if self.log_callback:
                    self.log_callback(log_message)
                    
                # Update Stats
                self.history.append((timestamp, success, rtt))
                self._cleanup_history()
                self._calculate_stats()
                
                # TCP Check if port is provided
                if self.port:
                    self._check_tcp(formatted_time)
                
            except Exception as e:
                error_msg = f"{formatted_time} Error: {str(e)}"
                if self.log_callback:
                    self.log_callback(error_msg)
            
            time.sleep(1) # Wait 1 second between pings

    def _check_tcp(self, formatted_time):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1.0)
            start_time = time.time()
            result = sock.connect_ex((self.target, int(self.port)))
            end_time = time.time()
            sock.close()
            
            duration = int((end_time - start_time) * 1000)
            
            if result == 0:
                msg = f"{formatted_time} TCP {self.target}:{self.port} Connected time={duration}ms"
            else:
                msg = f"{formatted_time} TCP {self.target}:{self.port} Failed (Error {result})"
                
            with open(self.log_file_path, "a") as f:
                f.write(msg + "\n")
            if self.log_callback:
                self.log_callback(msg)
        except Exception as e:
            msg = f"{formatted_time} TCP Error: {str(e)}"
            if self.log_callback:
                self.log_callback(msg)
            
    def _cleanup_history(self):
        # Remove entries older than 24 hours
        now = datetime.datetime.now()
        while self.history and (now - self.history[0][0]).total_seconds() > 86400:
            self.history.popleft()
            
    def _calculate_stats(self):
        if not self.stats_callback:
            return
            
        now = datetime.datetime.now()
        periods = {
            '1m': 60,
            '10m': 600,
            '1h': 3600,
            '1d': 86400
        }
        
        stats = {}
        
        for name, seconds in periods.items():
            # Filter history for this period
            relevant_data = [x for x in self.history if (now - x[0]).total_seconds() <= seconds]
            
            if not relevant_data:
                stats[name] = {
                    'sent': 0,
                    'received': 0,
                    'lost': 0,
                    'loss_percent': 0,
                    'avg_rtt': 0
                }
                continue
                
            sent = len(relevant_data)
            received = sum(1 for x in relevant_data if x[1])
            lost = sent - received
            loss_percent = (lost / sent) * 100 if sent > 0 else 0
            
            rtts = [x[2] for x in relevant_data if x[1]]
            avg_rtt = sum(rtts) / len(rtts) if rtts else 0
            
            stats[name] = {
                'sent': sent,
                'received': received,
                'lost': lost,
                'loss_percent': loss_percent,
                'avg_rtt': avg_rtt
            }
            
        self.stats_callback(stats)
