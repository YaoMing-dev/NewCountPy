"""
CountPy-Counter - Main Entry Point (PyInstaller Compatible)
Simple, reliable, no threading issues
"""
import os
import sys
import customtkinter as ctk

# Add src to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import Database
from utils import ensure_dir, get_project_root


def init_directories():
    """Initialize required directories"""
    project_root = get_project_root()

    directories = [
        os.path.join(project_root, 'models'),
        os.path.join(project_root, 'history'),
        os.path.join(project_root, 'data'),
    ]

    for directory in directories:
        ensure_dir(directory)


def main():
    """Main application entry point"""
    print("=" * 60)
    print("CountPy-Counter - Ultra Edition v2.0")
    print("=" * 60)
    print()

    # Initialize directories
    print("Khởi tạo thư mục...")
    init_directories()

    # Initialize database
    print("Khởi tạo database...")
    database = Database()

    # Set CustomTkinter appearance
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    # Import GUI
    from gui.app import CountPyApp

    # Create and run app (lazy loading model inside)
    print("Khởi động giao diện...")
    print()
    print("NOTE: Model sẽ tải lần đầu khi bấm Detect (~5-10s)")
    print()

    app = CountPyApp(database, detector=None)  # Lazy load
    app.mainloop()


if __name__ == "__main__":
    main()
