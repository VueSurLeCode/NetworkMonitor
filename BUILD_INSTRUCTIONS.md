# Building Network Monitor as Windows Executable

## Prerequisites

1. Install PyInstaller:
```bash
pip install pyinstaller
```

## Building the Executable

### Option 1: Using the Build Script (Recommended)
```bash
python build_exe.py
```

### Option 2: Manual PyInstaller Command
```bash
pyinstaller --name=NetworkMonitor --onefile --windowed app.py
```

## Build Options Explained

- `--name=NetworkMonitor`: Names the output file `NetworkMonitor.exe`
- `--onefile`: Packages everything into a single executable
- `--windowed`: No console window (GUI only)
- `--clean`: Clean PyInstaller cache before building

## Output Location

After building, you'll find:
- **Executable**: `dist/NetworkMonitor.exe`
- Build files: `build/` (can be deleted)
- Spec file: `NetworkMonitor.spec` (can be deleted)

## Distribution

The `NetworkMonitor.exe` file in the `dist/` folder is standalone and can be:
- Copied to any Windows 10+ machine
- Run without Python installed
- Distributed to users

## Important Notes

1. **STATION.dat file**: The executable will look for `STATION.dat` in the same directory where it's run
2. **First run**: The application may take a few seconds to start (PyInstaller extracts files to a temp folder)
3. **Antivirus**: Some antivirus software may flag PyInstaller executables - this is a false positive

## Troubleshooting

If the build fails:
1. Make sure all dependencies are installed: `pip install -r requirements.txt`
2. Try deleting `build/` and `dist/` folders and rebuilding
3. Run without `--windowed` flag to see error messages

## Creating an Installer (Optional)

For a professional installer, you can use:
- **Inno Setup** (free, recommended)
- **NSIS** (free)
- **Advanced Installer** (commercial)
