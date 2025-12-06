"""
Convert image file to ICO format with multiple sizes.

Usage:
    python convert_icon.py <source_path> [output_path]
    
    source_path: Path to source image (PNG, JPG, etc.) - required
    output_path: Path to output ICO file (optional, default: icon.ico in script directory)
    
Example:
    python convert_icon.py my_icon.png
    python convert_icon.py my_icon.jpg output/icon.ico
    python convert_icon.py ~/Downloads/icon.png
"""

from PIL import Image
import os
import sys


def convert_to_icon(source_path, output_path=None):
    """
    Convert an image file to ICO format with multiple sizes.
    
    Args:
        source_path (str): Path to source image file
        output_path (str): Path to output ICO file. If None, defaults to 'icon.ico' 
                          in the script directory.
    
    Returns:
        bool: True if successful, False otherwise
    """
    # Set default output path if not provided
    if output_path is None:
        output_path = os.path.join(os.path.dirname(__file__), "icon.ico")
    
    # Expand user paths (~) and make absolute if relative
    source_path = os.path.abspath(os.path.expanduser(source_path))
    output_path = os.path.abspath(os.path.expanduser(output_path))
    
    try:
        # Check if source file exists
        if not os.path.exists(source_path):
            print(f"Error: Source file not found: {source_path}")
            return False
        
        # Create output directory if it doesn't exist
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)
        
        # Open and convert image
        img = Image.open(source_path)
        
        # Convert to RGBA if not already (to preserve transparency if present)
        if img.mode != 'RGBA':
            img = img.convert("RGBA")
        
        # Save as ICO with multiple sizes
        icon_sizes = [(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)]
        img.save(output_path, format='ICO', sizes=icon_sizes)
        
        print(f"Successfully converted {source_path} to {output_path}")
        return True
        
    except FileNotFoundError as e:
        print(f"Error: File not found - {e}")
        return False
    except Exception as e:
        print(f"Error converting icon: {e}")
        return False


if __name__ == "__main__":
    # Parse command-line arguments
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    
    source_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    
    # Convert and exit with appropriate code
    success = convert_to_icon(source_path, output_path)
    sys.exit(0 if success else 1)
