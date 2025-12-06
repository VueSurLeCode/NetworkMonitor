import PyInstaller.__main__
import os

# Get the current directory
current_dir = os.path.dirname(os.path.abspath(__file__))
icon_path = os.path.join(current_dir, "icon.ico")

# Build the executable
PyInstaller.__main__.run([
    'app.py',
    '--name=NetworkMonitor',
    '--onefile',
    '--windowed',
    f'--icon={icon_path}',
    '--hidden-import=matplotlib',
    f'--distpath={os.path.join(current_dir, "dist")}',
    f'--workpath={os.path.join(current_dir, "build")}',
    f'--specpath={current_dir}',
    '--clean',
])

print("\n" + "="*60)
print("Build complete!")
print(f"Executable location: {os.path.join(current_dir, 'dist', 'NetworkMonitor.exe')}")
print("="*60)
