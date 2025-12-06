import psutil
import subprocess
import re
import socket

def get_all_interfaces():
    """
    Returns a list of all network interfaces with their names and IPs.
    """
    interfaces = []
    try:
        addrs = psutil.net_if_addrs()
        stats = psutil.net_if_stats()
        
        for interface_name, interface_addresses in addrs.items():
            # Skip loopback
            if 'Loopback' in interface_name or interface_name.startswith('lo'):
                continue
                
            # Get IP if available
            ip = 'N/A'
            for addr in interface_addresses:
                if addr.family == socket.AF_INET:
                    ip = addr.address
                    break
            
            # Check if interface is up
            is_up = interface_name in stats and stats[interface_name].isup
            
            interfaces.append({
                'name': interface_name,
                'ip': ip,
                'is_up': is_up
            })
    except Exception as e:
        print(f"Error getting interfaces: {e}")
    
    return interfaces

def get_active_interface():
    """
    Returns the name of the active network interface (the one with a default gateway).
    """
    try:
        # Method 1: Check which interface has the default route
        # Use route print on Windows to find default gateway
        result = subprocess.run(['route', 'print', '0.0.0.0'], 
                              capture_output=True, 
                              text=True,
                              creationflags=subprocess.CREATE_NO_WINDOW)
        
        # Parse the output to find the interface with 0.0.0.0 destination (default route)
        lines = result.stdout.split('\n')
        for line in lines:
            if '0.0.0.0' in line and 'On-link' not in line:
                # Extract interface IP from the route line
                parts = line.split()
                if len(parts) >= 4:
                    # The interface IP is typically the last column
                    interface_ip = parts[-1]
                    
                    # Find which interface has this IP
                    addrs = psutil.net_if_addrs()
                    for interface_name, interface_addresses in addrs.items():
                        for addr in interface_addresses:
                            if addr.family == socket.AF_INET and addr.address == interface_ip:
                                return interface_name
        
        # Method 2: Fallback - find first interface that is up and has an IP
        addrs = psutil.net_if_addrs()
        stats = psutil.net_if_stats()
        
        for interface_name, interface_addresses in addrs.items():
            if interface_name in stats and stats[interface_name].isup:
                for addr in interface_addresses:
                    if addr.family == socket.AF_INET:  # IPv4
                        # Skip loopback
                        if not addr.address.startswith('127.'):
                            return interface_name
        
        return None
    except Exception as e:
        print(f"Error getting active interface: {e}")
        return None

def get_interface_info(interface_name=None):
    """
    Returns detailed information about the network interface.
    """
    if interface_name is None:
        interface_name = get_active_interface()
    
    if interface_name is None:
        return {
            'interface': 'None',
            'ip': 'N/A',
            'netmask': 'N/A',
            'gateway': 'N/A',
            'mac': 'N/A',
            'dhcp': 'N/A',
            'dns': 'N/A'
        }
    
    info = {
        'interface': interface_name,
        'ip': 'N/A',
        'netmask': 'N/A',
        'gateway': 'N/A',
        'mac': 'N/A',
        'dhcp': 'N/A',
        'dns': 'N/A'
    }
    
    try:
        # Get IP, netmask, MAC
        addrs = psutil.net_if_addrs()
        if interface_name in addrs:
            for addr in addrs[interface_name]:
                if addr.family == socket.AF_INET:  # IPv4
                    info['ip'] = addr.address
                    info['netmask'] = addr.netmask
                elif addr.family == psutil.AF_LINK:  # MAC address
                    info['mac'] = addr.address
        
        # Get gateway, DHCP, DNS using ipconfig on Windows
        try:
            result = subprocess.run(['ipconfig', '/all'], 
                                  capture_output=True, 
                                  text=True, 
                                  creationflags=subprocess.CREATE_NO_WINDOW)
            output = result.stdout
            
            # Find the section for this interface by matching IP address
            lines = output.split('\n')
            in_section = False
            
            for i, line in enumerate(lines):
                # Check if this line contains our IP address
                if info['ip'] != 'N/A' and info['ip'] in line:
                    in_section = True
                # Check if we've moved to a new adapter section
                elif line and not line.startswith(' ') and ('adapter' in line.lower() or 'carte' in line.lower()):
                    in_section = False
                
                if in_section:
                    # Extract gateway (look for IPv4 address after gateway label)
                    if ('default gateway' in line.lower() or 'passerelle' in line.lower()):
                        match = re.search(r'(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})', line)
                        if match:
                            info['gateway'] = match.group(1)
                        elif i + 1 < len(lines):
                            # Check next line
                            next_match = re.search(r'(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})', lines[i + 1])
                            if next_match:
                                info['gateway'] = next_match.group(1)
                    
                    # Extract DHCP Server (support both English and French)
                    # English: "DHCP Server . . . . . . . . . . . : 192.168.1.1"
                    # French: "Serveur DHCP . . . . . . . . . . . : 192.168.1.1"
                    if 'dhcp' in line.lower() and ('server' in line.lower() or 'serveur' in line.lower()):
                        match = re.search(r'(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})', line)
                        if match:
                            info['dhcp'] = match.group(1)
                    
                    # Extract DNS
                    if ('dns servers' in line.lower() or 'serveurs dns' in line.lower()):
                        match = re.search(r'(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})', line)
                        if match:
                            info['dns'] = match.group(1)
                            # Check next lines for additional DNS
                            for j in range(i + 1, min(i + 3, len(lines))):
                                if lines[j].strip() and lines[j].startswith(' '):
                                    next_match = re.search(r'(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})', lines[j])
                                    if next_match:
                                        info['dns'] += f", {next_match.group(1)}"
                                else:
                                    break
        except Exception as e:
            print(f"Error getting ipconfig info: {e}")
    
    except Exception as e:
        print(f"Error getting interface info: {e}")
    
    return info

def get_wifi_channel():
    """
    Returns the Wi-Fi channel if connected via Wi-Fi (Windows-specific).
    """
    try:
        result = subprocess.run(['netsh', 'wlan', 'show', 'interfaces'], 
                              capture_output=True, 
                              text=True,
                              creationflags=subprocess.CREATE_NO_WINDOW)
        
        # Check for permission errors
        if result.returncode != 0 or 'localisation' in result.stdout.lower() or 'location' in result.stdout.lower():
            return "N/A (requires location permission)"
        
        output = result.stdout
        
        # Extract channel (support both English and French)
        # English: "Channel : 6"
        # French: "Canal : 6" (sometimes with artifacts like "Canal ÿ: 6")
        # Use .*? to match any characters (including encoding artifacts) before the colon
        match = re.search(r'(Channel|Canal).*?:\s*(\d+)', output, re.IGNORECASE)
        if match:
            channel = match.group(2)
            # Determine band (2.4GHz or 5GHz)
            # English: "Radio type"
            # French: "Type de radio"
            band_match = re.search(r'(Radio type|Type de radio).*?:\s*(.+)', output, re.IGNORECASE)
            band = ""
            if band_match:
                radio_type = band_match.group(2).strip()
                if '802.11n' in radio_type or '802.11g' in radio_type or '802.11b' in radio_type:
                    band = " (2.4GHz)"
                elif '802.11ac' in radio_type or '802.11ax' in radio_type:
                    # Could be either, check channel number
                    if int(channel) <= 14:
                        band = " (2.4GHz)"
                    else:
                        band = " (5GHz)"
            
            return f"Channel {channel}{band}"
        
        return None
    except Exception as e:
        print(f"Error getting Wi-Fi channel: {e}")
        return None
