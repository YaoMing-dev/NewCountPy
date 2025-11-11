"""
CountPy-Counter - Main Entry Point
Desktop application for counting people and chairs using YOLOv8
"""
import sys
import os
from PyQt5.QtWidgets import QApplication, QSplashScreen, QMessageBox
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap, QFont

# Add src to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from detection_engine_v2 import EnhancedDetectionEngine
from detection_engine_ultra import UltraDetectionEngine
from detection_engine_ultimate import UltimateDetectionEngine
from database import Database
from ui.main_window import MainWindow
from utils import ensure_dir, get_project_root


def show_splash():
    """Show splash screen while loading"""
    splash_pix = QPixmap(400, 300)
    splash_pix.fill(Qt.black)

    splash = QSplashScreen(splash_pix, Qt.WindowStaysOnTopHint)

    # Add text to splash
    font = QFont("Arial", 16, QFont.Bold)
    splash.setFont(font)
    splash.showMessage(
        "CountPy-Counter\n\nĐang khởi động...",
        Qt.AlignCenter | Qt.AlignBottom,
        Qt.white
    )

    splash.show()
    return splash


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
    print("CountPy-Counter - Ứng Dụng Đếm Người & Ghế")
    print("=" * 60)
    print()

    # Create Qt Application
    app = QApplication(sys.argv)
    app.setApplicationName("CountPy-Counter")
    app.setOrganizationName("CountPy")

    # Show splash screen
    splash = show_splash()
    app.processEvents()

    try:
        # Initialize directories
        print("Đang khởi tạo thư mục...")
        splash.showMessage(
            "CountPy-Counter\n\nĐang khởi tạo thư mục...",
            Qt.AlignCenter | Qt.AlignBottom,
            Qt.white
        )
        app.processEvents()
        init_directories()

        # Initialize database
        print("Đang khởi tạo database...")
        splash.showMessage(
            "CountPy-Counter\n\nĐang khởi tạo database...",
            Qt.AlignCenter | Qt.AlignBottom,
            Qt.white
        )
        app.processEvents()
        database = Database()

        # Initialize detection engine
        print("Đang tải model YOLOv8...")
        splash.showMessage(
            "CountPy-Counter\n\nĐang tải model YOLOv8...\n(Lần đầu chạy sẽ mất vài phút để tải model)",
            Qt.AlignCenter | Qt.AlignBottom,
            Qt.white
        )
        app.processEvents()

        # Choose detection engine based on COUNTPY_ENGINE env var
        # Options: ultimate (default), ultra, enhanced
        engine_mode = os.getenv('COUNTPY_ENGINE', 'ultimate').lower()

        # Backward compatibility: Check old COUNTPY_ULTRA flag
        if os.getenv('COUNTPY_ULTRA') == '1' and engine_mode == 'ultimate':
            engine_mode = 'ultra'
        elif os.getenv('COUNTPY_ULTRA') == '0':
            engine_mode = 'enhanced'

        if engine_mode == 'ultimate':
            print("Loading ULTIMATE Detection Engine v4.0...")
            print("  Hybrid AI + Classical CV")
            detector = UltimateDetectionEngine(confidence_threshold=0.5)
            print(f"✓ Ultimate Engine loaded with {len(detector.models)} models")
            print(f"  Person threshold: {detector.person_threshold}")
            print(f"  Chair threshold: {detector.chair_threshold}")
            print(f"  Tiling: {detector.use_tiling}")
            print(f"  Multi-scale: {detector.use_multi_scale}")
            print(f"  CV detection: {detector.use_cv_detection}")
        elif engine_mode == 'ultra':
            print("Loading ULTRA Detection Engine v3.0...")
            detector = UltraDetectionEngine(confidence_threshold=0.5)
            print(f"✓ Ultra Engine loaded with {len(detector.models)} models")
            print(f"  Person threshold: {detector.person_threshold}")
            print(f"  Chair threshold: {detector.chair_threshold}")
            print(f"  TTA: {detector.enable_tta}")
            print(f"  Ensemble: {detector.enable_ensemble}")
        else:  # enhanced
            print("Loading Enhanced Detection Engine v2.0...")
            detector = EnhancedDetectionEngine(model_name='yolov8s.pt', confidence_threshold=0.5)
            print(f"✓ Enhanced Model loaded: {detector.model_name}")
            print(f"  Preprocessing: {detector.enable_preprocessing}")
            print(f"  Multi-threshold detection: Enabled")

        # Create main window
        print("Đang khởi tạo giao diện...")
        splash.showMessage(
            "CountPy-Counter\n\nĐang khởi tạo giao diện...",
            Qt.AlignCenter | Qt.AlignBottom,
            Qt.white
        )
        app.processEvents()

        window = MainWindow(detector, database)
        window.show()

        # Close splash screen
        splash.finish(window)

        print("\n" + "=" * 60)
        print("Ứng dụng đã sẵn sàng!")
        print("=" * 60)
        print()

        # Run application
        sys.exit(app.exec_())

    except Exception as e:
        print(f"\nLỗi khởi động ứng dụng: {str(e)}")
        import traceback
        traceback.print_exc()

        # Show error dialog
        error_msg = QMessageBox()
        error_msg.setIcon(QMessageBox.Critical)
        error_msg.setWindowTitle("Lỗi Khởi Động")
        error_msg.setText("Không thể khởi động ứng dụng")
        error_msg.setDetailedText(str(e))
        error_msg.exec_()

        sys.exit(1)


if __name__ == '__main__':
    main()
