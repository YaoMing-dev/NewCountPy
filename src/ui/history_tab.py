"""
History Tab - View detection history
"""
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QTableWidget, QTableWidgetItem, QGroupBox,
                             QDateEdit, QComboBox, QMessageBox, QHeaderView,
                             QDialog, QScrollArea)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QPixmap
import os
from datetime import datetime


class ImageViewerDialog(QDialog):
    """Dialog to view saved detection image"""

    def __init__(self, image_path, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Xem Ảnh")
        self.setMinimumSize(800, 600)

        layout = QVBoxLayout()

        # Scroll area for image
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        label = QLabel()
        if os.path.exists(image_path):
            pixmap = QPixmap(image_path)
            label.setPixmap(pixmap)
        else:
            label.setText("Ảnh không tồn tại")

        scroll.setWidget(label)
        layout.addWidget(scroll)

        # Close button
        btn_close = QPushButton("Đóng")
        btn_close.clicked.connect(self.close)
        layout.addWidget(btn_close)

        self.setLayout(layout)


class HistoryTab(QWidget):
    def __init__(self, database):
        super().__init__()
        self.database = database

        self.init_ui()
        self.load_history()

    def init_ui(self):
        """Initialize UI components"""
        layout = QVBoxLayout()

        # Search/Filter controls
        filter_group = QGroupBox("Lọc & Tìm Kiếm")
        filter_layout = QHBoxLayout()

        # Date range
        filter_layout.addWidget(QLabel("Từ ngày:"))
        self.date_start = QDateEdit()
        self.date_start.setCalendarPopup(True)
        self.date_start.setDate(QDate.currentDate().addDays(-30))
        filter_layout.addWidget(self.date_start)

        filter_layout.addWidget(QLabel("Đến ngày:"))
        self.date_end = QDateEdit()
        self.date_end.setCalendarPopup(True)
        self.date_end.setDate(QDate.currentDate())
        filter_layout.addWidget(self.date_end)

        # Source type filter
        filter_layout.addWidget(QLabel("Nguồn:"))
        self.combo_source = QComboBox()
        self.combo_source.addItem("Tất cả", None)
        self.combo_source.addItem("Ảnh đơn", "image")
        self.combo_source.addItem("Camera", "camera")
        self.combo_source.addItem("Nhiều ảnh", "batch")
        filter_layout.addWidget(self.combo_source)

        # Search button
        self.btn_search = QPushButton("Tìm Kiếm")
        self.btn_search.clicked.connect(self.search_history)
        filter_layout.addWidget(self.btn_search)

        # Refresh button
        self.btn_refresh = QPushButton("Làm Mới")
        self.btn_refresh.clicked.connect(self.load_history)
        filter_layout.addWidget(self.btn_refresh)

        filter_layout.addStretch()
        filter_group.setLayout(filter_layout)
        layout.addWidget(filter_group)

        # Action buttons
        actions_layout = QHBoxLayout()

        self.btn_view = QPushButton("Xem Ảnh")
        self.btn_view.clicked.connect(self.view_image)
        self.btn_view.setEnabled(False)
        actions_layout.addWidget(self.btn_view)

        self.btn_delete = QPushButton("Xóa")
        self.btn_delete.clicked.connect(self.delete_record)
        self.btn_delete.setEnabled(False)
        actions_layout.addWidget(self.btn_delete)

        self.btn_clear_all = QPushButton("Xóa Tất Cả Lịch Sử")
        self.btn_clear_all.clicked.connect(self.clear_all_history)
        actions_layout.addWidget(self.btn_clear_all)

        actions_layout.addStretch()
        layout.addLayout(actions_layout)

        # History table
        history_group = QGroupBox("Lịch Sử Nhận Diện")
        history_layout = QVBoxLayout()

        self.table_history = QTableWidget()
        self.table_history.setColumnCount(7)
        self.table_history.setHorizontalHeaderLabels([
            "ID", "Thời Gian", "Nguồn", "Số Người", "Số Ghế", "Tổng", "Ngưỡng"
        ])

        # Set column widths
        header = self.table_history.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeToContents)

        self.table_history.setSelectionBehavior(QTableWidget.SelectRows)
        self.table_history.setSelectionMode(QTableWidget.SingleSelection)
        self.table_history.itemSelectionChanged.connect(self.on_selection_changed)
        self.table_history.doubleClicked.connect(self.view_image)

        history_layout.addWidget(self.table_history)

        history_group.setLayout(history_layout)
        layout.addWidget(history_group)

        # Statistics
        stats_group = QGroupBox("Thống Kê")
        stats_layout = QHBoxLayout()

        self.label_total_detections = QLabel("Tổng số lần nhận diện: 0")
        stats_layout.addWidget(self.label_total_detections)

        self.label_total_persons = QLabel("Tổng số người: 0")
        stats_layout.addWidget(self.label_total_persons)

        self.label_total_chairs = QLabel("Tổng số ghế: 0")
        stats_layout.addWidget(self.label_total_chairs)

        stats_layout.addStretch()
        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)

        # Status label
        self.label_status = QLabel("Sẵn sàng")
        self.label_status.setStyleSheet("QLabel { color: #aaa; }")
        layout.addWidget(self.label_status)

        self.setLayout(layout)

    def load_history(self, limit=100):
        """Load detection history"""
        try:
            self.table_history.setRowCount(0)

            records = self.database.get_all_history(limit=limit)

            for record in records:
                row = self.table_history.rowCount()
                self.table_history.insertRow(row)

                self.table_history.setItem(row, 0, QTableWidgetItem(str(record['id'])))
                self.table_history.setItem(row, 1, QTableWidgetItem(record['timestamp']))

                # Source type translation
                source_map = {'image': 'Ảnh đơn', 'camera': 'Camera', 'batch': 'Nhiều ảnh'}
                source = source_map.get(record['source_type'], record['source_type'])
                self.table_history.setItem(row, 2, QTableWidgetItem(source))

                self.table_history.setItem(row, 3, QTableWidgetItem(str(record['person_count'])))
                self.table_history.setItem(row, 4, QTableWidgetItem(str(record['chair_count'])))
                self.table_history.setItem(row, 5, QTableWidgetItem(str(record['total_count'])))
                self.table_history.setItem(row, 6, QTableWidgetItem(f"{record['confidence_threshold']:.2f}"))

            # Update statistics
            self.update_statistics()

            self.label_status.setText(f"Đã tải {len(records)} bản ghi")

        except Exception as e:
            self.label_status.setText(f"Lỗi tải lịch sử: {str(e)}")

    def search_history(self):
        """Search history with filters"""
        try:
            start_date = self.date_start.date().toString("yyyy-MM-dd")
            end_date = self.date_end.date().toString("yyyy-MM-dd")
            source_type = self.combo_source.currentData()

            self.table_history.setRowCount(0)

            records = self.database.search_history(
                start_date=start_date,
                end_date=end_date,
                source_type=source_type
            )

            for record in records:
                row = self.table_history.rowCount()
                self.table_history.insertRow(row)

                self.table_history.setItem(row, 0, QTableWidgetItem(str(record['id'])))
                self.table_history.setItem(row, 1, QTableWidgetItem(record['timestamp']))

                source_map = {'image': 'Ảnh đơn', 'camera': 'Camera', 'batch': 'Nhiều ảnh'}
                source = source_map.get(record['source_type'], record['source_type'])
                self.table_history.setItem(row, 2, QTableWidgetItem(source))

                self.table_history.setItem(row, 3, QTableWidgetItem(str(record['person_count'])))
                self.table_history.setItem(row, 4, QTableWidgetItem(str(record['chair_count'])))
                self.table_history.setItem(row, 5, QTableWidgetItem(str(record['total_count'])))
                self.table_history.setItem(row, 6, QTableWidgetItem(f"{record['confidence_threshold']:.2f}"))

            self.label_status.setText(f"Tìm thấy {len(records)} bản ghi")

        except Exception as e:
            self.label_status.setText(f"Lỗi tìm kiếm: {str(e)}")

    def update_statistics(self):
        """Update statistics display"""
        try:
            stats = self.database.get_statistics()

            self.label_total_detections.setText(f"Tổng số lần nhận diện: {stats['total_detections']}")
            self.label_total_persons.setText(f"Tổng số người: {stats['total_persons']}")
            self.label_total_chairs.setText(f"Tổng số ghế: {stats['total_chairs']}")

        except Exception as e:
            self.label_status.setText(f"Lỗi cập nhật thống kê: {str(e)}")

    def on_selection_changed(self):
        """Handle selection change"""
        has_selection = len(self.table_history.selectedItems()) > 0
        self.btn_view.setEnabled(has_selection)
        self.btn_delete.setEnabled(has_selection)

    def view_image(self):
        """View saved detection image"""
        selected_row = self.table_history.currentRow()
        if selected_row < 0:
            return

        try:
            # Get record ID
            record_id = int(self.table_history.item(selected_row, 0).text())

            # Get full record from database
            records = self.database.get_all_history(limit=1000)
            record = next((r for r in records if r['id'] == record_id), None)

            if not record:
                QMessageBox.warning(self, "Lỗi", "Không tìm thấy bản ghi")
                return

            if not record['saved_image_path']:
                QMessageBox.information(self, "Thông Báo", "Bản ghi này không có ảnh đã lưu")
                return

            if not os.path.exists(record['saved_image_path']):
                QMessageBox.warning(self, "Lỗi", "Ảnh không tồn tại trên đĩa")
                return

            # Show image viewer dialog
            dialog = ImageViewerDialog(record['saved_image_path'], self)
            dialog.exec_()

        except Exception as e:
            QMessageBox.warning(self, "Lỗi", f"Lỗi xem ảnh: {str(e)}")

    def delete_record(self):
        """Delete selected record"""
        selected_row = self.table_history.currentRow()
        if selected_row < 0:
            return

        try:
            # Get record ID
            record_id = int(self.table_history.item(selected_row, 0).text())

            # Confirm deletion
            reply = QMessageBox.question(
                self,
                "Xác Nhận",
                "Bạn có chắc chắn muốn xóa bản ghi này?",
                QMessageBox.Yes | QMessageBox.No
            )

            if reply == QMessageBox.Yes:
                self.database.delete_history(record_id)
                self.load_history()
                self.label_status.setText("Đã xóa bản ghi")

        except Exception as e:
            QMessageBox.warning(self, "Lỗi", f"Lỗi xóa bản ghi: {str(e)}")

    def clear_all_history(self):
        """Clear all history"""
        reply = QMessageBox.question(
            self,
            "Xác Nhận",
            "Bạn có chắc chắn muốn xóa TẤT CẢ lịch sử?\nHành động này không thể hoàn tác!",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            try:
                self.database.clear_all_history()
                self.load_history()
                self.label_status.setText("Đã xóa tất cả lịch sử")
            except Exception as e:
                QMessageBox.warning(self, "Lỗi", f"Lỗi xóa lịch sử: {str(e)}")
