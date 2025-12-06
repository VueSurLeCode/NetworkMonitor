"""
Input validation utilities for NetworkMonitor.
Provides functions to validate hostnames, IP addresses, ports, and filenames.
"""

import re


def is_valid_ipv4(ip_str):
    """
    Validates if a string is a valid IPv4 address.
    
    Args:
        ip_str: String to validate
        
    Returns:
        bool: True if valid IPv4, False otherwise
    """
    if not isinstance(ip_str, str) or not ip_str:
        return False
    
    pattern = r"^(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$"
    return bool(re.match(pattern, ip_str))


def is_valid_hostname(hostname_str):
    """
    Validates if a string is a valid hostname or FQDN.
    
    RFC 1123 compliant:
    - Labels can contain a-z, A-Z, 0-9, hyphen
    - Labels cannot start or end with hyphen
    - Max label length: 63 chars
    - Max total length: 253 chars
    
    Args:
        hostname_str: String to validate
        
    Returns:
        bool: True if valid hostname, False otherwise
    """
    if not isinstance(hostname_str, str) or not hostname_str:
        return False
    
    if len(hostname_str) > 253:
        return False
    
    # Split by dots and validate each label
    labels = hostname_str.split('.')
    if not labels:
        return False
    
    for label in labels:
        if not label or len(label) > 63:
            return False
        # Label must start and end with alphanumeric, can contain hyphens in middle
        if not re.match(r'^[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?$', label):
            return False
    
    return True


def is_valid_hostname_or_ip(target):
    """
    Validates if a string is either a valid IPv4 address or a valid hostname.
    
    Args:
        target: String to validate (hostname or IP)
        
    Returns:
        bool: True if valid IPv4 or hostname, False otherwise
    """
    if not isinstance(target, str) or not target:
        return False
    
    return is_valid_ipv4(target) or is_valid_hostname(target)


def sanitize_port(port_input):
    """
    Validates and converts port input to an integer.
    Valid ports are in range 1-65535.
    Empty strings and None are treated as "no port specified".
    
    Args:
        port_input: Port as string, int, or None
        
    Returns:
        int or None: Valid port number (1-65535) or None if invalid or empty
    """
    if port_input is None or port_input == '':
        return None
    
    try:
        if isinstance(port_input, str):
            port_str = port_input.strip()
            if not port_str:
                return None
            port = int(port_str)
        else:
            port = int(port_input)
        
        if 1 <= port <= 65535:
            return port
    except (ValueError, AttributeError, TypeError):
        pass
    
    return None


def sanitize_filename(filename):
    """
    Removes invalid characters for Windows filenames and limits length.
    
    Invalid characters: < > : " / \\ | ? *
    Also sanitizes control characters and excessive whitespace.
    
    Args:
        filename: Filename to sanitize
        
    Returns:
        str: Sanitized filename (max 200 chars)
    """
    if not isinstance(filename, str):
        return "unknown"
    
    # Remove/replace invalid characters
    sanitized = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '_', filename)
    
    # Collapse multiple underscores
    sanitized = re.sub(r'_+', '_', sanitized)
    
    # Strip leading/trailing underscores and spaces
    sanitized = sanitized.strip('_').strip()
    
    # Limit length (Windows MAX_PATH is 260, we leave room for path)
    sanitized = sanitized[:200]
    
    # Ensure non-empty
    if not sanitized:
        sanitized = "unknown"
    
    return sanitized


def validate_target_and_port(target, port=None):
    """
    Validates both target (hostname/IP) and port together.
    Useful for pre-flight checks before starting monitoring.
    
    Args:
        target: Hostname or IP address to validate
        port: Port number to validate (optional). None or empty string means no port.
        
    Returns:
        tuple: (is_valid: bool, error_message: str or None)
               If valid, error_message is None.
               If invalid, error_message describes the problem.
    """
    if not target:
        return False, "Target cannot be empty"
    
    if not is_valid_hostname_or_ip(target):
        return False, f"Invalid hostname or IP address: '{target}'"
    
    if port is not None and port != '':
        valid_port = sanitize_port(port)
        if valid_port is None:
            return False, f"Invalid port: '{port}'. Must be between 1 and 65535."
    
    return True, None
