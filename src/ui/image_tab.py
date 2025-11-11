"""
Image Tab - Upload and detect from single image
"""
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QFileDialog, QSlider, QGroupBox, QGridLayout)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QPixmap
import cv2
import os
import sys

# Add src to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils import cv2_to_pixmap, draw_detections, save_image, get_timestamp, is_image_file, get_project_root


class ImageTab(QWidget):
    # Signal emitted when detection is complete
    detection_complete = pyqtSignal(dict)

    def __init__(self, detector, database):
        super().__init__()
        self.detector = detector
        self.database = database
        self.current_image = None
        self.current_image_path = None
        self.current_detections = None
        self.person_count = 0
        self.chair_count = 0

        self.init_ui()

    def init_ui(self):
        """Initialize UI components"""
        layout = QVBoxLayout()

        # Top controls
        controls_layout = QHBoxLayout()

        self.btn_select = QPushButton("Chọn Ảnh")
        self.btn_select.clicked.connect(self.select_image)
        self.btn_select.setMinimumHeight(40)
        controls_layout.addWidget(self.btn_select)

        self.btn_detect = QPushButton("Nhận Diện")
        self.btn_detect.clicked.connect(self.detect)
        self.btn_detect.setEnabled(False)
        self.btn_detect.setMinimumHeight(40)
        controls_layout.addWidget(self.btn_detect)

        self.btn_save = QPushButton("Lưu Kết Quả")
        self.btn_save.clicked.connect(self.save_result)
        self.btn_save.setEnabled(False)
        self.btn_save.setMinimumHeight(40)
        controls_layout.addWidget(self.btn_save)

        controls_layout.addStretch()
        layout.addLayout(controls_layout)

        # Confidence threshold slider
        threshold_group = QGroupBox("Ngưỡng Tin Cậy")
        threshold_layout = QHBoxLayout()

        self.slider_confidence = QSlider(Qt.Horizontal)
        self.slider_confidence.setMinimum(10)
        self.slider_confidence.setMaximum(90)
        self.slider_confidence.setValue(50)
        self.slider_confidence.setTickPosition(QSlider.TicksBelow)
        self.slider_confidence.setTickInterval(10)
        self.slider_confidence.valueChanged.connect(self.on_confidence_change)
        threshold_layout.addWidget(self.slider_confidence)

        self.label_confidence = QLabel("0.50")
        self.label_confidence.setMinimumWidth(50)
        threshold_layout.addWidget(self.label_confidence)

        threshold_group.setLayout(threshold_layout)
        layout.addWidget(threshold_group)

        # Image display area
        image_layout = QHBoxLayout()

        # Original image
        original_group = QGroupBox("Ảnh Gốc")
        original_layout = QVBoxLayout()
        self.label_original = QLabel()
        self.label_original.setAlignment(Qt.AlignCenter)
        self.label_original.setMinimumSize(400, 300)
        self.label_original.setStyleSheet("QLabel { background-color: #2b2b2b; border: 1px solid #555; }")
        self.label_original.setText("Chưa có ảnh")
        original_layout.addWidget(self.label_original)
        original_group.setLayout(original_layout)
        image_layout.addWidget(original_group)

        # Detected image
        detected_group = QGroupBox("Kết Quả Nhận Diện")
        detected_layout = QVBoxLayout()
        self.label_detected = QLabel()
        self.label_detected.setAlignment(Qt.AlignCenter)
        self.label_detected.setMinimumSize(400, 300)
        self.label_detected.setStyleSheet("QLabel { background-color: #2b2b2b; border: 1px solid #555; }")
        self.label_detected.setText("Chưa nhận diện")
        detected_layout.addWidget(self.label_detected)
        detected_group.setLayout(detected_layout)
        image_layout.addWidget(detected_group)

        layout.addLayout(image_layout)

        # Results display
        results_group = QGroupBox("Kết Quả")
        results_layout = QGridLayout()

        results_layout.addWidget(QLabel("Số Người:"), 0, 0)
        self.label_person_count = QLabel("0")
        self.label_person_count.setStyleSheet("QLabel { font-size: 24px; font-weight: bold; color: #00ff00; }")
        results_layout.addWidget(self.label_person_count, 0, 1)

        results_layout.addWidget(QLabel("Số Ghế:"), 0, 2)
        self.label_chair_count = QLabel("0")
        self.label_chair_count.setStyleSheet("QLabel { font-size: 24px; font-weight: bold; color: #ff0000; }")
        results_layout.addWidget(self.label_chair_count, 0, 3)

        results_layout.addWidget(QLabel("Tổng:"), 0, 4)
        self.label_total_count = QLabel("0")
        self.label_total_count.setStyleSheet("QLabel { font-size: 24px; font-weight: bold; color: #00aaff; }")
        results_layout.addWidget(self.label_total_count, 0, 5)

        results_group.setLayout(results_layout)
        layout.addWidget(results_group)

        # Status label
        self.label_status = QLabel("Sẵn sàng")
        self.label_status.setStyleSheet("QLabel { color: #aaa; }")
        layout.addWidget(self.label_status)

        self.setLayout(layout)

    def select_image(self):
        """Open file dialog to select image"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Chọn Ảnh",
            "",
            "Image Files (*.jpg *.jpeg *.png *.bmp *.tiff *.webp)"
        )

        if file_path:
            self.load_image(file_path)

    def load_image(self, file_path):
        """Load and display image"""
        try:
            # Read image
            self.current_image = cv2.imread(file_path)
            if self.current_image is None:
                self.label_status.setText(f"Lỗi: Không thể đọc ảnh {file_path}")
                return

            self.current_image_path = file_path

            # Display original image
            pixmap = cv2_to_pixmap(self.current_image)
            self.label_original.setPixmap(pixmap.scaled(
                self.label_original.size(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            ))

            # Clear detected image
            self.label_detected.clear()
            self.label_detected.setText("Chưa nhận diện")

            # Reset counts
            self.person_count = 0
            self.chair_count = 0
            self.update_counts()

            # Enable detect button
            self.btn_detect.setEnabled(True)
            self.btn_save.setEnabled(False)

            self.label_status.setText(f"Đã tải: {os.path.basename(file_path)}")

        except Exception as e:
            self.label_status.setText(f"Lỗi: {str(e)}")

    def detect(self):
        """Perform detection on current image"""
        if self.current_image is None:
            return

        try:
            self.label_status.setText("Đang nhận diện...")
            self.btn_detect.setEnabled(False)

            # Perform detection
            detections, person_count, chair_count = self.detector.detect(self.current_image)

            self.current_detections = detections
            self.person_count = person_count
            self.chair_count = chair_count

            # Draw detections
            annotated_image = draw_detections(
                self.current_image,
                detections,
                person_count,
                chair_count
            )

            # Display detected image
            pixmap = cv2_to_pixmap(annotated_image)
            self.label_detected.setPixmap(pixmap.scaled(
                self.label_detected.size(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            ))

            # Update counts
            self.update_counts()

            # Enable save button
            self.btn_save.setEnabled(True)
            self.btn_detect.setEnabled(True)

            self.label_status.setText(f"Hoàn thành! Tìm thấy {person_count} người và {chair_count} ghế")

        except Exception as e:
            self.label_status.setText(f"Lỗi nhận diện: {str(e)}")
            self.btn_detect.setEnabled(True)

    def save_result(self):
        """Save detection result"""
        if self.current_image is None or self.current_detections is None:
            return

        try:
            # Draw detections on image
            annotated_image = draw_detections(
                self.current_image,
                self.current_detections,
                self.person_count,
                self.chair_count
            )

            # Save to history directory
            history_dir = os.path.join(get_project_root(), 'history')
            filename = f"detected_{get_timestamp()}.jpg"
            saved_path = save_image(annotated_image, history_dir, filename)

            # Save to database
            self.database.add_detection(
                source_type='image',
                person_count=self.person_count,
                chair_count=self.chair_count,
                confidence_threshold=self.detector.confidence_threshold,
                source_path=self.current_image_path,
                saved_image_path=saved_path,
                detections=self.current_detections
            )

            # Emit signal
            self.detection_complete.emit({
                'person_count': self.person_count,
                'chair_count': self.chair_count,
                'saved_path': saved_path
            })

            self.label_status.setText(f"Đã lưu: {filename}")

        except Exception as e:
            self.label_status.setText(f"Lỗi lưu kết quả: {str(e)}")

    def update_counts(self):
        """Update count labels"""
        self.label_person_count.setText(str(self.person_count))
        self.label_chair_count.setText(str(self.chair_count))
        self.label_total_count.setText(str(self.person_count + self.chair_count))

    def on_confidence_change(self, value):
        """Handle confidence slider change"""
        threshold = value / 100.0
        self.label_confidence.setText(f"{threshold:.2f}")
        self.detector.set_confidence_threshold(threshold)

        # If we have an image, re-detect with new threshold
        if self.current_image is not None and self.current_detections is not None:
            self.detect()
