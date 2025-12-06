# Network Monitor

A professional-grade network monitoring application built with Python and CustomTkinter. Monitor network interfaces, ping hosts, check TCP connectivity, and analyze network logs with real-time statistics and visualization.

## Table of Contents
- [Features](#features)
- [Requirements](#requirements)
- [Installation](#installation)
- [Usage](#usage)
- [Configuration](#configuration)
- [Security](#security)
- [File Structure](#file-structure)
- [Development](#development)
- [License](#license)

## Features

### Core Monitoring
- **Multi-interface Support**: Select and monitor different network interfaces
- **ICMP Ping Monitoring**: Real-time ping with RTT measurement
- **TCP Port Monitoring**: Check TCP port connectivity and response times
- **Station Management**: Load stations from `STATION.dat` file or enter targets manually
- **Dual Monitoring Mode**: Concurrent ping and TCP checks

### Dashboard & Statistics
- **Real-time Dashboard**: Live statistics for multiple time periods
  - Last 1 minute
  - Last 10 minutes
  - Last 1 hour
  - Last 24 hours
- **Statistics Metrics**:
  - Packet loss percentage
  - Average RTT (Round Trip Time)
  - Sent/Lost packet count
- **Color-coded Status**:
  - Green: Excellent (loss 0%)
  - Orange: Warning (loss 1-5%)
  - Red: Critical (loss > 5%)

### Log Analysis
- **Real-time Logging**: All events logged to timestamped files
- **Log Analyzer**: Parse and analyze historical ping logs
- **Visual Charts**: Response time graphs with matplotlib
- **Detailed Statistics**: Min/Max/Avg RTT, total duration, success rate

### Network Information
- **Interface Details**: IP, Gateway, Subnet, MAC address, DHCP server
- **DNS Information**: Display configured DNS servers
- **Wi-Fi Channel**: Show current WiFi channel and band (requires location permission on Windows)
- **Network Status**: Interface up/down status

### Input Validation & Security
- **Host Validation**: RFC 1123 compliant hostname validation
- **IP Validation**: IPv4 address format validation
- **Port Validation**: Valid port range (1-65535)
- **Filename Sanitization**: Safe log file naming
- **Defense in Depth**: Dual-layer input validation

## Requirements

- **Python**: 3.8 or higher
- **Operating System**: Windows (primary), Linux/macOS (limited support)
- **Administrator/Root**: Required for network interface information

### Python Dependencies
- `customtkinter` - Modern GUI framework
- `matplotlib` - Data visualization
- `psutil` - System/network information
- `Pillow` - Image processing (icon handling)
- `PyInstaller` - Executable building (optional)

## Installation

### From Source

1. **Clone or download the repository**
   ```bash
   cd NetworkMonitor
   ```

2. **Create virtual environment** (recommended)
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

### Build Executable (Windows)

1. Install PyInstaller:
   ```bash
   pip install PyInstaller
   ```

2. Run build script:
   ```bash
   python build_exe.py
   ```

3. Executable will be created in `dist/NetworkMonitor.exe`

## Usage

### Running the Application

```bash
python app.py
```

### Loading Stations

1. Click **"Load STATION.dat"** button
2. Select a `STATION.dat` file with format:
   ```
   NODEIP,Station Name,Field3,Field4,Field5,Field6,IP_Address,Field8,Hostname,Port
   ```

### Manual Monitoring

1. Enter target (hostname or IP) in the selection field
2. Optionally enable TCP port check by:
   - Checking the port checkbox
   - Entering port number (1-65535)
3. Click **"Start Monitoring"**

### Analyzing Logs

1. Click **"Analyze Log"** button
2. Select a log file (`.txt`)
3. View statistics and response time graph

### Network Interface Selection

1. Select interface from dropdown in Network Info panel
2. View interface details (IP, Gateway, DNS, etc.)
3. Click **"⚙️ Location Settings"** to enable Wi-Fi channel detection (Windows)

## Configuration

### config.json

Automatically created on first run. Stores:
- `last_station`: Last monitored station (for quick restart)

Example:
```json
{
  "last_station": "8.8.8.8"
}
```

### Logging

- **Log Location**: `ping_result_<name>.txt` in application directory
- **Log Format**: `YYYY-MM-DD HH:MM:SS | Status | Details`
- **Log Rotation**: Automatic (24-hour history)

### Timeout Settings (in monitor.py)
- **Ping Timeout**: 1000ms (configurable in `_monitor_loop`)
- **TCP Connection Timeout**: 1.0 seconds (configurable in `_check_tcp`)

## Security

### Input Validation
- All user inputs validated before use
- Hostname and IP format checking (RFC 1123 compliant)
- Port range validation (1-65535)
- Filename sanitization prevents path traversal

### Safe Execution
- Subprocess commands use list arguments (prevents shell injection)
- No `eval()` or `exec()` usage
- Exception handling with proper error logging
- Windows-safe file operations

### Data Protection
- No sensitive data stored in config
- No authentication mechanism (local use only)
- Log files created in application directory
- No external API calls

## File Structure

```
NetworkMonitor/
├── app.py                          # Main GUI application
├── monitor.py                      # ICMP/TCP monitoring engine
├── network_info.py                 # Network interface utilities
├── station_parser.py               # STATION.dat file parser
├── log_analyzer.py                 # Log parsing and analysis
├── validation.py                   # Input validation functions
├── build_exe.py                    # PyInstaller build script
├── create_icon.py                  # PNG to ICO converter (utility)
├── convert_icon.py                 # Image to ICO converter (utility)
├── requirements.txt                # Python dependencies
├── README.md                        # This file
├── LICENSE                         # MIT License
└── test_validation.py             # Unit tests for validation module
```

## Development

### Running Tests

```bash
# Run all validation tests
python test_validation.py -v
```

### Code Quality

- **Validation Module**: 6 utility functions with comprehensive tests (26 test cases)
- **Type Hints**: Available in function docstrings
- **Error Handling**: Graceful exception handling throughout
- **Logging**: Console and file logging with proper formatting

### Icon Generation

Convert PNG to ICO format:
```bash
# Default output (icon.ico in current directory)
python create_icon.py my_image.png

# Custom output path
python create_icon.py my_image.png output/icon.ico

# Any image format
python convert_icon.py image.jpg output/app.ico
```

### Building Executables

```bash
python build_exe.py
# Creates: dist/NetworkMonitor.exe
```

## Troubleshooting

### "Permission Denied" on Linux/macOS
- Run with `sudo` for network interface access:
  ```bash
  sudo python app.py
  ```

### Wi-Fi Channel Shows "N/A (requires location permission)"
- On Windows, enable Location Services in Settings → Privacy & Security → Location

### PyInstaller Build Fails
- Ensure all dependencies installed: `pip install -r requirements.txt`
- Try rebuilding: `python build_exe.py`
- Check `build/NetworkMonitor/warn-NetworkMonitor.txt` for warnings

### Cannot Find STATION.dat
- Ensure file is in correct format (CSV with NODEIP prefix)
- Check file permissions (must be readable)
- Try with absolute path

## Future Enhancements

- [ ] IPv6 support
- [ ] Custom ping/TCP intervals
- [ ] Email/Slack alerts
- [ ] Database backend for historical data
- [ ] Web dashboard
- [ ] Mobile app companion
- [ ] SNMP monitoring support

## License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

## Contributing

Contributions welcome! Please ensure:
1. All tests pass (`python test_validation.py`)
2. Input validation used for all user inputs
3. No hardcoded paths
4. Error messages are descriptive
5. Code follows existing style

## Support

For issues, questions, or suggestions, please check:
- README.md (this file)
- VALIDATION_IMPLEMENTATION.md (input validation)
- ICON_SCRIPTS_REFACTORING.md (icon utilities)
- BUILD_INSTRUCTIONS.md (build information)
