import PyInstaller.__main__
import os
import sys
import subprocess

# Get the current directory
current_dir = os.path.dirname(os.path.abspath(__file__))
icon_path = os.path.join(current_dir, "icon.ico")

def get_system_python():
    """Find and use system Python instead of venv to ensure tkinter support."""
    # Check if running from venv
    in_venv = sys.prefix != sys.base_prefix
    
    if in_venv:
        # Get system Python executable
        if os.name == 'nt':  # Windows
            # Try to find system Python in common locations
            python_paths = [
                os.path.join(os.environ.get("LOCALAPPDATA", ""), r"Programs\Python\Python314\python.exe"),
                r"C:\Program Files\Python314\python.exe",
                r"C:\Program Files (x86)\Python314\python.exe",
            ]
            
            for python_path in python_paths:
                if os.path.exists(python_path):
                    return python_path
        
        # Fallback: try 'python' from PATH (system Python)
        try:
            result = subprocess.run(['where', 'python'], capture_output=True, text=True)
            for path in result.stdout.strip().split('\n'):
                if '.venv' not in path and 'venv' not in path:
                    return path
        except:
            pass
    
    return sys.executable

# Use system Python if we're in a venv
python_exe = get_system_python()
if sys.executable != python_exe:
    print(f"Using system Python: {python_exe}")
    print(f"(instead of venv: {sys.executable})\n")

# Accept a '--console' command-line flag so we can build a console exe for debugging
use_console = '--console' in sys.argv

# Build arguments
build_args = [
    'app.py',
    '--name=NetworkMonitor',
    '--onefile',
    # Use console mode when requested for debug; otherwise build windowed app
    '--console' if use_console else '--windowed',
    '--hidden-import=matplotlib',
    '--hidden-import=tkinter',
    '--hidden-import=customtkinter',
    '--hidden-import=psutil',
    '--hidden-import=PIL',
    '--collect-all=tkinter',
    f'--distpath={os.path.join(current_dir, "dist")}',
    f'--workpath={os.path.join(current_dir, "build")}',
    f'--specpath={current_dir}',
    '--clean',
]

# Add icon if it exists
if os.path.exists(icon_path):
    build_args.insert(4, f'--icon={icon_path}')
    # Also reuse the icon as a data file so app.py can load it at runtime
    build_args.append(f'--add-data={icon_path};.')
else:
    print(f"Warning: Icon file not found at {icon_path}")
    print("Build will proceed without custom icon")
    print()

# Attempt to locate and bundle the _tkinter binary and tcl/tk runtime files
# This ensures the frozen app has the compiled extension and tcl scripts.
python_root = os.path.dirname(sys.executable)
dlls_dir = os.path.join(python_root, 'DLLs')

# Ensure PyInstaller imports the C extension
if '--hidden-import=_tkinter' not in build_args:
    build_args.append('--hidden-import=_tkinter')

# Bundle the _tkinter.pyd if present
tkinter_pyd = os.path.join(dlls_dir, '_tkinter.pyd')
if os.path.exists(tkinter_pyd):
    build_args.append(f'--add-binary={tkinter_pyd};.')
else:
    # Try to bundle common tcl/tk DLLs as a fallback
    for dll_name in ('tk86t.dll', 'tcl86t.dll', 'tk.dll', 'tcl.dll'):
        dll_path = os.path.join(dlls_dir, dll_name)
        if os.path.exists(dll_path):
            build_args.append(f'--add-binary={dll_path};.')

# Bundle the entire tcl directory (scripts and libraries) if available
# PyInstaller's tkinter runtime hook expects a directory named '_tcl_data' inside the
# extracted bundle. Search common locations for Tcl/Tk data and add them as
# data files mapped to '_tcl_data'.
tcl_candidates = [
    os.path.join(python_root, 'tcl'),
    os.path.join(python_root, 'tcl', 'tcl8.6'),
    os.path.join(python_root, 'tcl8.6'),
    os.path.join(python_root, 'Lib', 'tcl'),
]
found = False
for cand in tcl_candidates:
    if os.path.exists(cand):
        # Map the entire tcl folder into the frozen app as '_tcl_data'
        build_args.append(f'--add-data={cand};_tcl_data')
        found = True
        break

if not found:
    # Last resort: check for TCL_LIBRARY config via sysconfig
    try:
        import sysconfig
        tcl_lib = sysconfig.get_config_var('TCL_LIBRARY')
        if tcl_lib and os.path.exists(tcl_lib):
            build_args.append(f'--add-data={tcl_lib};_tcl_data')
            found = True
    except Exception:
        pass

if not found:
    print('Warning: Could not locate Tcl/Tk data directory to bundle. This may cause runtime errors for tkinter.')

# Build the executable
if sys.executable != python_exe:
    # Re-run this script with system Python
    print("Re-running build with system Python...\n")
    result = subprocess.run([python_exe, __file__], cwd=current_dir)
    sys.exit(result.returncode)

PyInstaller.__main__.run(build_args)

print("\n" + "="*60)
print("Build complete!")
print(f"Executable location: {os.path.join(current_dir, 'dist', 'NetworkMonitor.exe')}")
print("="*60)


