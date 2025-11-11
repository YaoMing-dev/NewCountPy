"""
Camera Tab - Real-time detection from webcam/camera
"""
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QComboBox, QGroupBox, QGridLayout)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QPixmap
import cv2
import os
import sys
import time

# Add src to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils import cv2_to_pixmap, draw_detections, save_image, get_timestamp, get_project_root


class CameraTab(QWidget):
    # Signal emitted when snapshot is saved
    snapshot_saved = pyqtSignal(dict)

    def __init__(self, detector, database):
        super().__init__()
        self.detector = detector
        self.database = database
        self.camera = None
        self.timer = None
        self.is_running = False
        self.current_frame = None
        self.fps_counter = 0
        self.fps_start_time = time.time()
        self.current_fps = 0

        self.init_ui()
        self.detect_cameras()

    def init_ui(self):
        """Initialize UI components"""
        layout = QVBoxLayout()

        # Top controls
        controls_layout = QHBoxLayout()

        # Camera selection
        controls_layout.addWidget(QLabel("Camera:"))
        self.combo_camera = QComboBox()
        self.combo_camera.setMinimumWidth(200)
        controls_layout.addWidget(self.combo_camera)

        # Start/Stop button
        self.btn_toggle = QPushButton("Bắt Đầu")
        self.btn_toggle.clicked.connect(self.toggle_camera)
        self.btn_toggle.setMinimumHeight(40)
        self.btn_toggle.setMinimumWidth(120)
        controls_layout.addWidget(self.btn_toggle)

        # Snapshot button
        self.btn_snapshot = QPushButton("Chụp & Lưu")
        self.btn_snapshot.clicked.connect(self.take_snapshot)
        self.btn_snapshot.setEnabled(False)
        self.btn_snapshot.setMinimumHeight(40)
        self.btn_snapshot.setMinimumWidth(120)
        controls_layout.addWidget(self.btn_snapshot)

        controls_layout.addStretch()
        layout.addLayout(controls_layout)

        # Camera feed display
        feed_group = QGroupBox("Camera Feed")
        feed_layout = QVBoxLayout()

        self.label_feed = QLabel()
        self.label_feed.setAlignment(Qt.AlignCenter)
        self.label_feed.setMinimumSize(800, 600)
        self.label_feed.setStyleSheet("QLabel { background-color: #2b2b2b; border: 1px solid #555; }")
        self.label_feed.setText("Camera chưa khởi động")
        feed_layout.addWidget(self.label_feed)

        feed_group.setLayout(feed_layout)
        layout.addWidget(feed_group)

        # Results display
        results_group = QGroupBox("Kết Quả Real-time")
        results_layout = QGridLayout()

        results_layout.addWidget(QLabel("Số Người:"), 0, 0)
        self.label_person_count = QLabel("0")
        self.label_person_count.setStyleSheet("QLabel { font-size: 24px; font-weight: bold; color: #00ff00; }")
        results_layout.addWidget(self.label_person_count, 0, 1)

        results_layout.addWidget(QLabel("Số Ghế:"), 0, 2)
        self.label_chair_count = QLabel("0")
        self.label_chair_count.setStyleSheet("QLabel { font-size: 24px; font-weight: bold; color: #ff0000; }")
        results_layout.addWidget(self.label_chair_count, 0, 3)

        results_layout.addWidget(QLabel("FPS:"), 0, 4)
        self.label_fps = QLabel("0")
        self.label_fps.setStyleSheet("QLabel { font-size: 24px; font-weight: bold; color: #ffaa00; }")
        results_layout.addWidget(self.label_fps, 0, 5)

        results_group.setLayout(results_layout)
        layout.addWidget(results_group)

        # Status label
        self.label_status = QLabel("Sẵn sàng")
        self.label_status.setStyleSheet("QLabel { color: #aaa; }")
        layout.addWidget(self.label_status)

        self.setLayout(layout)

    def detect_cameras(self):
        """Detect available cameras"""
        self.combo_camera.clear()

        # Try to detect up to 5 cameras
        available_cameras = []
        for i in range(5):
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                available_cameras.append(i)
                cap.release()

        if available_cameras:
            for cam_id in available_cameras:
                self.combo_camera.addItem(f"Camera {cam_id}", cam_id)
            self.label_status.setText(f"Phát hiện {len(available_cameras)} camera")
        else:
            self.combo_camera.addItem("Không tìm thấy camera", -1)
            self.label_status.setText("Không tìm thấy camera nào")
            self.btn_toggle.setEnabled(False)

    def toggle_camera(self):
        """Start or stop camera"""
        if not self.is_running:
            self.start_camera()
        else:
            self.stop_camera()

    def start_camera(self):
        """Start camera capture"""
        camera_id = self.combo_camera.currentData()

        if camera_id is None or camera_id < 0:
            self.label_status.setText("Không có camera khả dụng")
            return

        try:
            self.camera = cv2.VideoCapture(camera_id)

            if not self.camera.isOpened():
                self.label_status.setText("Không thể mở camera")
                return

            # Set camera properties for better performance
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.camera.set(cv2.CAP_PROP_FPS, 30)

            # Create and start timer
            self.timer = QTimer()
            self.timer.timeout.connect(self.update_frame)
            self.timer.start(33)  # ~30 FPS

            self.is_running = True
            self.btn_toggle.setText("Dừng")
            self.btn_snapshot.setEnabled(True)
            self.combo_camera.setEnabled(False)
            self.label_status.setText("Camera đang chạy...")

            # Reset FPS counter
            self.fps_counter = 0
            self.fps_start_time = time.time()

        except Exception as e:
            self.label_status.setText(f"Lỗi khởi động camera: {str(e)}")

    def stop_camera(self):
        """Stop camera capture"""
        if self.timer:
            self.timer.stop()
            self.timer = None

        if self.camera:
            self.camera.release()
            self.camera = None

        self.is_running = False
        self.btn_toggle.setText("Bắt Đầu")
        self.btn_snapshot.setEnabled(False)
        self.combo_camera.setEnabled(True)
        self.label_feed.clear()
        self.label_feed.setText("Camera đã dừng")
        self.label_status.setText("Camera đã dừng")

    def update_frame(self):
        """Update camera frame"""
        if not self.camera or not self.camera.isOpened():
            self.stop_camera()
            return

        ret, frame = self.camera.read()

        if not ret:
            self.label_status.setText("Lỗi đọc frame từ camera")
            return

        self.current_frame = frame

        # Perform detection
        try:
            detections, person_count, chair_count = self.detector.detect(frame)

            # Draw detections
            annotated_frame = draw_detections(frame, detections, person_count, chair_count)

            # Display frame
            pixmap = cv2_to_pixmap(annotated_frame)
            self.label_feed.setPixmap(pixmap.scaled(
                self.label_feed.size(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            ))

            # Update counts
            self.label_person_count.setText(str(person_count))
            self.label_chair_count.setText(str(chair_count))

            # Calculate FPS
            self.fps_counter += 1
            elapsed_time = time.time() - self.fps_start_time
            if elapsed_time >= 1.0:
                self.current_fps = self.fps_counter / elapsed_time
                self.label_fps.setText(f"{self.current_fps:.1f}")
                self.fps_counter = 0
                self.fps_start_time = time.time()

        except Exception as e:
            self.label_status.setText(f"Lỗi nhận diện: {str(e)}")

    def take_snapshot(self):
        """Take snapshot and save to database"""
        if self.current_frame is None:
            return

        try:
            # Perform detection on current frame
            detections, person_count, chair_count = self.detector.detect(self.current_frame)

            # Draw detections
            annotated_frame = draw_detections(
                self.current_frame,
                detections,
                person_count,
                chair_count
            )

            # Save to history directory
            history_dir = os.path.join(get_project_root(), 'history')
            filename = f"camera_{get_timestamp()}.jpg"
            saved_path = save_image(annotated_frame, history_dir, filename)

            # Save to database
            self.database.add_detection(
                source_type='camera',
                person_count=person_count,
                chair_count=chair_count,
                confidence_threshold=self.detector.confidence_threshold,
                source_path=f"Camera {self.combo_camera.currentData()}",
                saved_image_path=saved_path,
                detections=detections
            )

            # Emit signal
            self.snapshot_saved.emit({
                'person_count': person_count,
                'chair_count': chair_count,
                'saved_path': saved_path
            })

            self.label_status.setText(f"Đã chụp & lưu: {filename}")

        except Exception as e:
            self.label_status.setText(f"Lỗi chụp snapshot: {str(e)}")

    def closeEvent(self, event):
        """Handle close event"""
        self.stop_camera()
        event.accept()
