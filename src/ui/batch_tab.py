"""
Batch Tab - Process multiple images at once
"""
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QFileDialog, QTableWidget, QTableWidgetItem,
                             QProgressBar, QGroupBox, QCheckBox, QHeaderView)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
import cv2
import os
import sys
import pandas as pd
import json

# Add src to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils import draw_detections, save_image, get_timestamp, is_image_file, get_project_root


class BatchWorker(QThread):
    """Worker thread for batch processing"""
    progress = pyqtSignal(int, int)  # current, total
    result = pyqtSignal(dict)
    finished = pyqtSignal(list)

    def __init__(self, detector, image_paths, save_annotated):
        super().__init__()
        self.detector = detector
        self.image_paths = image_paths
        self.save_annotated = save_annotated
        self.results = []

    def run(self):
        """Process images"""
        history_dir = os.path.join(get_project_root(), 'history')

        for idx, image_path in enumerate(self.image_paths):
            try:
                # Read image
                image = cv2.imread(image_path)
                if image is None:
                    raise ValueError(f"Cannot read image: {image_path}")

                # Perform detection
                detections, person_count, chair_count = self.detector.detect(image)

                result = {
                    'path': image_path,
                    'filename': os.path.basename(image_path),
                    'person_count': person_count,
                    'chair_count': chair_count,
                    'total_count': person_count + chair_count,
                    'detections': detections,
                    'success': True,
                    'error': None,
                    'saved_path': None
                }

                # Save annotated image if requested
                if self.save_annotated:
                    annotated_image = draw_detections(image, detections, person_count, chair_count)
                    filename = f"batch_{get_timestamp()}_{os.path.basename(image_path)}"
                    saved_path = save_image(annotated_image, history_dir, filename)
                    result['saved_path'] = saved_path

                self.results.append(result)
                self.result.emit(result)

            except Exception as e:
                result = {
                    'path': image_path,
                    'filename': os.path.basename(image_path),
                    'person_count': 0,
                    'chair_count': 0,
                    'total_count': 0,
                    'detections': [],
                    'success': False,
                    'error': str(e),
                    'saved_path': None
                }
                self.results.append(result)
                self.result.emit(result)

            # Emit progress
            self.progress.emit(idx + 1, len(self.image_paths))

        # Emit finished
        self.finished.emit(self.results)


class BatchTab(QWidget):
    batch_complete = pyqtSignal(list)

    def __init__(self, detector, database):
        super().__init__()
        self.detector = detector
        self.database = database
        self.image_paths = []
        self.results = []
        self.worker = None

        self.init_ui()

    def init_ui(self):
        """Initialize UI components"""
        layout = QVBoxLayout()

        # Top controls
        controls_layout = QHBoxLayout()

        self.btn_select_files = QPushButton("Chọn Nhiều Ảnh")
        self.btn_select_files.clicked.connect(self.select_files)
        self.btn_select_files.setMinimumHeight(40)
        controls_layout.addWidget(self.btn_select_files)

        self.btn_select_folder = QPushButton("Chọn Thư Mục")
        self.btn_select_folder.clicked.connect(self.select_folder)
        self.btn_select_folder.setMinimumHeight(40)
        controls_layout.addWidget(self.btn_select_folder)

        self.btn_process = QPushButton("Bắt Đầu Xử Lý")
        self.btn_process.clicked.connect(self.process_batch)
        self.btn_process.setEnabled(False)
        self.btn_process.setMinimumHeight(40)
        controls_layout.addWidget(self.btn_process)

        self.btn_export = QPushButton("Xuất Kết Quả")
        self.btn_export.clicked.connect(self.export_results)
        self.btn_export.setEnabled(False)
        self.btn_export.setMinimumHeight(40)
        controls_layout.addWidget(self.btn_export)

        controls_layout.addStretch()
        layout.addLayout(controls_layout)

        # Options
        options_layout = QHBoxLayout()
        self.checkbox_save = QCheckBox("Lưu ảnh đã nhận diện")
        self.checkbox_save.setChecked(True)
        options_layout.addWidget(self.checkbox_save)
        options_layout.addStretch()
        layout.addLayout(options_layout)

        # Progress bar
        progress_group = QGroupBox("Tiến Trình")
        progress_layout = QVBoxLayout()

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        progress_layout.addWidget(self.progress_bar)

        self.label_progress = QLabel("Chưa bắt đầu")
        progress_layout.addWidget(self.label_progress)

        progress_group.setLayout(progress_layout)
        layout.addWidget(progress_group)

        # Results table
        results_group = QGroupBox("Kết Quả")
        results_layout = QVBoxLayout()

        self.table_results = QTableWidget()
        self.table_results.setColumnCount(5)
        self.table_results.setHorizontalHeaderLabels([
            "Tên File", "Số Người", "Số Ghế", "Tổng", "Trạng Thái"
        ])

        # Set column widths
        header = self.table_results.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)

        results_layout.addWidget(self.table_results)

        results_group.setLayout(results_layout)
        layout.addWidget(results_group)

        # Status label
        self.label_status = QLabel("Sẵn sàng")
        self.label_status.setStyleSheet("QLabel { color: #aaa; }")
        layout.addWidget(self.label_status)

        self.setLayout(layout)

    def select_files(self):
        """Select multiple image files"""
        file_paths, _ = QFileDialog.getOpenFileNames(
            self,
            "Chọn Nhiều Ảnh",
            "",
            "Image Files (*.jpg *.jpeg *.png *.bmp *.tiff *.webp)"
        )

        if file_paths:
            self.image_paths = file_paths
            self.btn_process.setEnabled(True)
            self.label_status.setText(f"Đã chọn {len(file_paths)} ảnh")
            self.clear_results()

    def select_folder(self):
        """Select a folder and find all images"""
        folder_path = QFileDialog.getExistingDirectory(
            self,
            "Chọn Thư Mục"
        )

        if folder_path:
            # Find all image files in folder
            image_paths = []
            for root, dirs, files in os.walk(folder_path):
                for file in files:
                    file_path = os.path.join(root, file)
                    if is_image_file(file_path):
                        image_paths.append(file_path)

            if image_paths:
                self.image_paths = image_paths
                self.btn_process.setEnabled(True)
                self.label_status.setText(f"Tìm thấy {len(image_paths)} ảnh trong thư mục")
                self.clear_results()
            else:
                self.label_status.setText("Không tìm thấy ảnh nào trong thư mục")

    def clear_results(self):
        """Clear results table"""
        self.table_results.setRowCount(0)
        self.results = []
        self.progress_bar.setValue(0)
        self.label_progress.setText("Chưa bắt đầu")
        self.btn_export.setEnabled(False)

    def process_batch(self):
        """Start batch processing"""
        if not self.image_paths:
            return

        # Disable buttons
        self.btn_select_files.setEnabled(False)
        self.btn_select_folder.setEnabled(False)
        self.btn_process.setEnabled(False)
        self.btn_export.setEnabled(False)

        # Clear results
        self.clear_results()

        # Create and start worker
        self.worker = BatchWorker(
            self.detector,
            self.image_paths,
            self.checkbox_save.isChecked()
        )
        self.worker.progress.connect(self.on_progress)
        self.worker.result.connect(self.on_result)
        self.worker.finished.connect(self.on_finished)
        self.worker.start()

        self.label_status.setText("Đang xử lý...")

    def on_progress(self, current, total):
        """Handle progress update"""
        progress = int((current / total) * 100)
        self.progress_bar.setValue(progress)
        self.label_progress.setText(f"Đang xử lý: {current}/{total}")

    def on_result(self, result):
        """Handle single result"""
        # Add to table
        row = self.table_results.rowCount()
        self.table_results.insertRow(row)

        self.table_results.setItem(row, 0, QTableWidgetItem(result['filename']))
        self.table_results.setItem(row, 1, QTableWidgetItem(str(result['person_count'])))
        self.table_results.setItem(row, 2, QTableWidgetItem(str(result['chair_count'])))
        self.table_results.setItem(row, 3, QTableWidgetItem(str(result['total_count'])))

        status = "Thành công" if result['success'] else f"Lỗi: {result['error']}"
        self.table_results.setItem(row, 4, QTableWidgetItem(status))

    def on_finished(self, results):
        """Handle batch completion"""
        self.results = results

        # Save to database
        for result in results:
            if result['success']:
                self.database.add_detection(
                    source_type='batch',
                    person_count=result['person_count'],
                    chair_count=result['chair_count'],
                    confidence_threshold=self.detector.confidence_threshold,
                    source_path=result['path'],
                    saved_image_path=result['saved_path'],
                    detections=result['detections']
                )

        # Enable buttons
        self.btn_select_files.setEnabled(True)
        self.btn_select_folder.setEnabled(True)
        self.btn_process.setEnabled(True)
        self.btn_export.setEnabled(True)

        # Calculate statistics
        success_count = sum(1 for r in results if r['success'])
        total_persons = sum(r['person_count'] for r in results if r['success'])
        total_chairs = sum(r['chair_count'] for r in results if r['success'])

        self.label_status.setText(
            f"Hoàn thành! {success_count}/{len(results)} ảnh | "
            f"Tổng: {total_persons} người, {total_chairs} ghế"
        )

        # Emit signal
        self.batch_complete.emit(results)

    def export_results(self):
        """Export results to file"""
        if not self.results:
            return

        # Ask user for export format
        file_path, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Xuất Kết Quả",
            f"batch_results_{get_timestamp()}",
            "CSV Files (*.csv);;Excel Files (*.xlsx);;JSON Files (*.json)"
        )

        if not file_path:
            return

        try:
            # Prepare data
            data = []
            for result in self.results:
                data.append({
                    'Tên File': result['filename'],
                    'Đường Dẫn': result['path'],
                    'Số Người': result['person_count'],
                    'Số Ghế': result['chair_count'],
                    'Tổng': result['total_count'],
                    'Trạng Thái': 'Thành công' if result['success'] else 'Lỗi',
                    'Lỗi': result['error'] or '',
                    'Ảnh Đã Lưu': result['saved_path'] or ''
                })

            # Export based on file extension
            ext = os.path.splitext(file_path)[1].lower()

            if ext == '.csv' or 'CSV' in selected_filter:
                df = pd.DataFrame(data)
                df.to_csv(file_path, index=False, encoding='utf-8-sig')
                self.label_status.setText(f"Đã xuất CSV: {os.path.basename(file_path)}")

            elif ext == '.xlsx' or 'Excel' in selected_filter:
                df = pd.DataFrame(data)
                df.to_excel(file_path, index=False, engine='openpyxl')
                self.label_status.setText(f"Đã xuất Excel: {os.path.basename(file_path)}")

            elif ext == '.json' or 'JSON' in selected_filter:
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                self.label_status.setText(f"Đã xuất JSON: {os.path.basename(file_path)}")

        except Exception as e:
            self.label_status.setText(f"Lỗi xuất kết quả: {str(e)}")
