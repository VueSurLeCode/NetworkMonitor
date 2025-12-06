import re
from datetime import datetime

def parse_log_file(filepath):
    """
    Parses a ping log file and returns a list of dictionaries with timestamp and rtt.
    """
    data = []
    try:
        with open(filepath, 'r') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                
                # Extract timestamp (first 19 chars: YYYY-MM-DD HH:MM:SS)
                try:
                    timestamp_str = line[:19]
                    timestamp = datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S')
                except ValueError:
                    continue # Skip lines with invalid timestamp
                
                # Check for timeout/error
                if "Request timed out" in line or "Error" in line or "Failed" in line:
                    data.append({'timestamp': timestamp, 'rtt': None, 'status': 'timeout'})
                else:
                    # Extract RTT
                    match = re.search(r"time=(\d+)ms", line)
                    if match:
                        rtt = int(match.group(1))
                        data.append({'timestamp': timestamp, 'rtt': rtt, 'status': 'success'})
                    else:
                        # Could be a different format or just a message
                        pass
    except Exception as e:
        print(f"Error parsing log file: {e}")
        return []
        
    return data

def calculate_stats(data):
    """
    Calculates statistics from parsed data.
    """
    if not data:
        return None
        
    total = len(data)
    success = sum(1 for x in data if x['status'] == 'success')
    failed = total - success
    loss_percent = (failed / total) * 100 if total > 0 else 0
    
    rtts = [x['rtt'] for x in data if x['rtt'] is not None]
    avg_rtt = sum(rtts) / len(rtts) if rtts else 0
    min_rtt = min(rtts) if rtts else 0
    max_rtt = max(rtts) if rtts else 0
    
    start_time = data[0]['timestamp']
    end_time = data[-1]['timestamp']
    duration = end_time - start_time
    
    return {
        'total': total,
        'success': success,
        'failed': failed,
        'loss_percent': loss_percent,
        'avg_rtt': avg_rtt,
        'min_rtt': min_rtt,
        'max_rtt': max_rtt,
        'start_time': start_time,
        'end_time': end_time,
        'duration': duration
    }
