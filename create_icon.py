"""
Convert PNG image to ICO format with multiple sizes.

Usage:
    python create_icon.py <png_path> [ico_path]
    
    png_path: Path to source PNG image (required)
    ico_path: Path to output ICO file (optional, default: icon.ico in script directory)
    
Example:
    python create_icon.py my_icon.png
    python create_icon.py my_icon.png ../output/icon.ico
"""

from PIL import Image
import os
import sys


def create_icon(png_path, ico_path=None):
    """
    Convert PNG image to ICO format with multiple sizes.
    
    Args:
        png_path (str): Path to source PNG image
        ico_path (str): Path to output ICO file. If None, defaults to 'icon.ico' 
                       in the script directory.
    
    Returns:
        bool: True if successful, False otherwise
    """
    # Set default output path if not provided
    if ico_path is None:
        ico_path = os.path.join(os.path.dirname(__file__), "icon.ico")
    
    # Expand user paths and make absolute if relative
    png_path = os.path.abspath(os.path.expanduser(png_path))
    ico_path = os.path.abspath(os.path.expanduser(ico_path))
    
    try:
        # Check if source file exists
        if not os.path.exists(png_path):
            print(f"Error: Source PNG file not found: {png_path}")
            return False
        
        # Create output directory if it doesn't exist
        ico_dir = os.path.dirname(ico_path)
        if ico_dir and not os.path.exists(ico_dir):
            os.makedirs(ico_dir, exist_ok=True)
        
        # Open the PNG image
        img = Image.open(png_path)
        
        # Convert to RGBA if needed (for transparency support)
        if img.mode != 'RGBA':
            img = img.convert('RGBA')
        
        # Create multiple sizes for the ICO file (required for Windows)
        icon_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
        img.save(ico_path, format='ICO', sizes=icon_sizes)
        
        print(f"Icon created successfully: {ico_path}")
        return True
        
    except FileNotFoundError as e:
        print(f"Error: File not found - {e}")
        return False
    except Exception as e:
        print(f"Error creating icon: {e}")
        return False


if __name__ == "__main__":
    # Parse command-line arguments
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    
    png_path = sys.argv[1]
    ico_path = sys.argv[2] if len(sys.argv) > 2 else None
    
    # Create icon and exit with appropriate code
    success = create_icon(png_path, ico_path)
    sys.exit(0 if success else 1)
