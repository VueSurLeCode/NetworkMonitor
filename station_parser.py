import re

def parse_station_file(filepath):
    """
    Parses the STATION.dat file and returns a list of stations.
    Each station is a dictionary with 'name' and 'address'.
    """
    stations = []
    try:
        with open(filepath, 'r') as f:
            for line in f:
                parts = line.strip().split(',')
                if parts[0] == 'NODEIP':
                    # Field 2 = Name (index 1)
                    # Field 7 = IP (index 6)
                    # Field 9 = Hostname (index 8)
                    
                    if len(parts) < 9:
                        continue
                        
                    name = parts[1]
                    ip_candidate = parts[6]
                    hostname_candidate = parts[8]
                    
                    # Field 10 = Port (index 9)
                    port = ""
                    if len(parts) > 9:
                        port = parts[9]
                    
                    # Determine address: prefer IP if valid, otherwise use hostname
                    address = ""
                    if ip_candidate and is_valid_ip(ip_candidate):
                        address = ip_candidate
                    elif hostname_candidate:
                        address = hostname_candidate
                        
                    if name and address:
                        stations.append({'name': name, 'address': address, 'port': port})
    except Exception as e:
        print(f"Error parsing file: {e}")
        return []

    return stations

def is_valid_ip(ip):
    """
    Checks if a string is a valid IPv4 address.
    """
    if not ip:
        return False
    # Regex for IPv4
    pattern = r"^(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$"
    return bool(re.match(pattern, ip))

if __name__ == "__main__":
    # Test the parser
    stations = parse_station_file("STATION.dat")
    for s in stations:
        print(s)
