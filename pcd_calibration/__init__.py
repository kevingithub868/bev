"""
3D点云语义配准
具有检测拓展功能
"""

__version__ = "1.2.0"
__dependencies__ = [
    "PyQt6",
    "pyvista",
    "open3d",
    "numpy",
    "opencv-python",
    "qtawesome",
    "matplotlib",
    "pandas",
    "scikit-image",
    "Pillow",
    "pyvistaqt",
]

# Global Settings
DEBUG_MODE = False
BITMAP_EXPORT_RESOLUTION = (1024, 1024)
DEFAULT_DENSITY_RESOLUTION = 1024
RANDOM_SEED = 2025
