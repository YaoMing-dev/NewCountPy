"""
Main Application Window (CustomTkinter)
"""
import customtkinter as ctk
from gui.image_tab import ImageTab
from gui.camera_tab import CameraTab
from gui.batch_tab import BatchTab
from gui.history_tab import HistoryTab


class CountPyApp(ctk.CTk):
    """Main application window"""

    def __init__(self, database, detector=None):
        super().__init__()

        self.database = database
        self.detector = detector  # Pre-loaded detector (OPTIMIZED!)

        # Window setup
        self.title("CountPy-Counter - Ultra Edition")
        self.geometry("1200x800")

        # Center window
        self.center_window()

        # Create tabview
        self.tabview = ctk.CTkTabview(self, width=1150, height=750)
        self.tabview.pack(padx=20, pady=20, fill="both", expand=True)

        # Add tabs
        self.tabview.add("📸 Ảnh Đơn")
        self.tabview.add("📹 Camera")
        self.tabview.add("📁 Nhiều Ảnh")
        self.tabview.add("📊 Lịch Sử")

        # Create tab frames
        self.image_tab = ImageTab(
            self.tabview.tab("📸 Ảnh Đơn"),
            self.get_detector,
            self.database
        )

        self.camera_tab = CameraTab(
            self.tabview.tab("📹 Camera"),
            self.get_detector,
            self.database
        )

        self.batch_tab = BatchTab(
            self.tabview.tab("📁 Nhiều Ảnh"),
            self.get_detector,
            self.database
        )

        self.history_tab = HistoryTab(
            self.tabview.tab("📊 Lịch Sử"),
            self.database
        )

        # Status bar
        self.status_label = ctk.CTkLabel(
            self,
            text="Sẵn sàng | CountPy-Counter Ultra",
            anchor="w"
        )
        self.status_label.pack(side="bottom", fill="x", padx=20, pady=5)

    def center_window(self):
        """Center window on screen"""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        self.geometry(f"{width}x{height}+{x}+{y}")

    def get_detector(self):
        """Get detector (pre-loaded or lazy load)"""
        if self.detector is None:
            # Fallback: lazy load if not pre-loaded
            self.status_label.configure(text="⏳ Đang tải model...")
            self.update()

            from detection_engine_ultra import UltraDetectionEngine
            self.detector = UltraDetectionEngine(confidence_threshold=0.5)

            self.status_label.configure(text="✅ Model đã sẵn sàng!")

        return self.detector

    def set_status(self, message):
        """Update status bar"""
        self.status_label.configure(text=message)
