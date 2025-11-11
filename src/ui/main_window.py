"""
Main Window for CountPy-Counter Application
"""
from PyQt5.QtWidgets import QMainWindow, QTabWidget, QStatusBar, QMessageBox
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon
from .image_tab import ImageTab
from .camera_tab import CameraTab
from .batch_tab import BatchTab
from .history_tab import HistoryTab


class MainWindow(QMainWindow):
    def __init__(self, detector, database):
        super().__init__()
        self.detector = detector
        self.database = database

        self.init_ui()
        self.apply_dark_theme()

    def init_ui(self):
        """Initialize UI components"""
        self.setWindowTitle("CountPy-Counter - Đếm Người & Ghế")
        self.setGeometry(100, 100, 1400, 900)

        # Create tab widget
        self.tabs = QTabWidget()
        self.tabs.setTabPosition(QTabWidget.North)

        # Create tabs
        self.tab_image = ImageTab(self.detector, self.database)
        self.tab_camera = CameraTab(self.detector, self.database)
        self.tab_batch = BatchTab(self.detector, self.database)
        self.tab_history = HistoryTab(self.database)

        # Add tabs
        self.tabs.addTab(self.tab_image, "📸 Ảnh Đơn")
        self.tabs.addTab(self.tab_camera, "📹 Camera")
        self.tabs.addTab(self.tab_batch, "📁 Nhiều Ảnh")
        self.tabs.addTab(self.tab_history, "📊 Lịch Sử")

        # Connect signals
        self.tab_image.detection_complete.connect(self.on_detection_complete)
        self.tab_camera.snapshot_saved.connect(self.on_detection_complete)
        self.tab_batch.batch_complete.connect(self.on_batch_complete)

        # Set central widget
        self.setCentralWidget(self.tabs)

        # Create status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Sẵn sàng | CountPy-Counter v1.0")

    def apply_dark_theme(self):
        """Apply dark theme to the application"""
        dark_stylesheet = """
        QMainWindow {
            background-color: #1e1e1e;
        }

        QWidget {
            background-color: #1e1e1e;
            color: #e0e0e0;
            font-family: 'Segoe UI', Arial, sans-serif;
            font-size: 10pt;
        }

        QTabWidget::pane {
            border: 1px solid #555;
            background-color: #252525;
        }

        QTabBar::tab {
            background-color: #2d2d2d;
            color: #e0e0e0;
            padding: 10px 20px;
            margin: 2px;
            border: 1px solid #555;
            border-bottom: none;
            border-top-left-radius: 4px;
            border-top-right-radius: 4px;
        }

        QTabBar::tab:selected {
            background-color: #3d3d3d;
            color: #ffffff;
            border-bottom: 2px solid #0078d4;
        }

        QTabBar::tab:hover {
            background-color: #3a3a3a;
        }

        QPushButton {
            background-color: #0078d4;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            font-weight: bold;
        }

        QPushButton:hover {
            background-color: #1084d8;
        }

        QPushButton:pressed {
            background-color: #006cc1;
        }

        QPushButton:disabled {
            background-color: #555;
            color: #888;
        }

        QGroupBox {
            border: 1px solid #555;
            border-radius: 4px;
            margin-top: 10px;
            padding-top: 10px;
            font-weight: bold;
        }

        QGroupBox::title {
            subcontrol-origin: margin;
            subcontrol-position: top left;
            padding: 0 5px;
            color: #0078d4;
        }

        QLabel {
            color: #e0e0e0;
        }

        QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
            background-color: #2d2d2d;
            color: #e0e0e0;
            border: 1px solid #555;
            padding: 5px;
            border-radius: 3px;
        }

        QLineEdit:focus, QComboBox:focus {
            border: 1px solid #0078d4;
        }

        QComboBox::drop-down {
            border: none;
            width: 20px;
        }

        QComboBox::down-arrow {
            image: url(down_arrow.png);
            width: 12px;
            height: 12px;
        }

        QTableWidget {
            background-color: #2d2d2d;
            color: #e0e0e0;
            gridline-color: #555;
            border: 1px solid #555;
        }

        QTableWidget::item {
            padding: 5px;
        }

        QTableWidget::item:selected {
            background-color: #0078d4;
            color: white;
        }

        QHeaderView::section {
            background-color: #3d3d3d;
            color: #e0e0e0;
            padding: 5px;
            border: 1px solid #555;
            font-weight: bold;
        }

        QProgressBar {
            border: 1px solid #555;
            border-radius: 4px;
            text-align: center;
            background-color: #2d2d2d;
            color: white;
        }

        QProgressBar::chunk {
            background-color: #0078d4;
            border-radius: 3px;
        }

        QSlider::groove:horizontal {
            border: 1px solid #555;
            height: 8px;
            background-color: #2d2d2d;
            border-radius: 4px;
        }

        QSlider::handle:horizontal {
            background-color: #0078d4;
            border: 1px solid #0078d4;
            width: 18px;
            margin: -5px 0;
            border-radius: 9px;
        }

        QSlider::handle:horizontal:hover {
            background-color: #1084d8;
        }

        QCheckBox {
            spacing: 5px;
        }

        QCheckBox::indicator {
            width: 18px;
            height: 18px;
            border: 1px solid #555;
            border-radius: 3px;
            background-color: #2d2d2d;
        }

        QCheckBox::indicator:checked {
            background-color: #0078d4;
            border: 1px solid #0078d4;
        }

        QStatusBar {
            background-color: #2d2d2d;
            color: #e0e0e0;
            border-top: 1px solid #555;
        }

        QDateEdit {
            background-color: #2d2d2d;
            color: #e0e0e0;
            border: 1px solid #555;
            padding: 5px;
            border-radius: 3px;
        }

        QCalendarWidget {
            background-color: #2d2d2d;
            color: #e0e0e0;
        }

        QCalendarWidget QTableView {
            selection-background-color: #0078d4;
        }

        QScrollBar:vertical {
            border: none;
            background-color: #2d2d2d;
            width: 12px;
            margin: 0px;
        }

        QScrollBar::handle:vertical {
            background-color: #555;
            min-height: 20px;
            border-radius: 6px;
        }

        QScrollBar::handle:vertical:hover {
            background-color: #666;
        }

        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
            height: 0px;
        }

        QScrollBar:horizontal {
            border: none;
            background-color: #2d2d2d;
            height: 12px;
            margin: 0px;
        }

        QScrollBar::handle:horizontal {
            background-color: #555;
            min-width: 20px;
            border-radius: 6px;
        }

        QScrollBar::handle:horizontal:hover {
            background-color: #666;
        }

        QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
            width: 0px;
        }

        QMessageBox {
            background-color: #2d2d2d;
        }

        QMessageBox QLabel {
            color: #e0e0e0;
        }

        QDialog {
            background-color: #2d2d2d;
        }
        """

        self.setStyleSheet(dark_stylesheet)

    def on_detection_complete(self, result):
        """Handle detection completion from image or camera tab"""
        self.status_bar.showMessage(
            f"Đã lưu: {result['person_count']} người, {result['chair_count']} ghế",
            5000
        )
        # Refresh history tab
        self.tab_history.load_history()

    def on_batch_complete(self, results):
        """Handle batch processing completion"""
        success_count = sum(1 for r in results if r['success'])
        self.status_bar.showMessage(
            f"Batch hoàn thành: {success_count}/{len(results)} ảnh",
            5000
        )
        # Refresh history tab
        self.tab_history.load_history()

    def closeEvent(self, event):
        """Handle window close event"""
        # Stop camera if running
        if hasattr(self.tab_camera, 'stop_camera'):
            self.tab_camera.stop_camera()

        # Close database
        if self.database:
            self.database.close()

        event.accept()
