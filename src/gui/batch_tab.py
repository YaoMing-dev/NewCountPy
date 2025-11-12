"""
Batch Tab - Process multiple images
"""
import os
import cv2
import threading
import customtkinter as ctk
from tkinter import filedialog, messagebox
import pandas as pd
from utils import get_timestamp, is_image_file


class BatchTab:
    """Batch processing tab"""

    def __init__(self, parent, get_detector_func, database):
        self.parent = parent
        self.get_detector = get_detector_func
        self.database = database

        self.image_files = []
        self.results = []
        self.is_processing = False

        self.setup_ui()

    def setup_ui(self):
        """Setup UI components"""
        # Top controls
        controls_frame = ctk.CTkFrame(self.parent)
        controls_frame.pack(padx=20, pady=20, fill="x")

        # Select files button
        self.select_files_btn = ctk.CTkButton(
            controls_frame,
            text="📂 Chọn Files",
            command=self.select_files,
            font=("Arial", 14, "bold"),
            height=40
        )
        self.select_files_btn.pack(side="left", padx=10, pady=10)

        # Select folder button
        self.select_folder_btn = ctk.CTkButton(
            controls_frame,
            text="📁 Chọn Folder",
            command=self.select_folder,
            font=("Arial", 14, "bold"),
            height=40
        )
        self.select_folder_btn.pack(side="left", padx=10)

        # File count label
        self.file_count_label = ctk.CTkLabel(
            controls_frame,
            text="Chưa chọn file",
            font=("Arial", 12)
        )
        self.file_count_label.pack(side="left", padx=20)

        # Process button
        self.process_btn = ctk.CTkButton(
            controls_frame,
            text="▶️ Xử Lý",
            command=self.start_processing,
            font=("Arial", 14, "bold"),
            height=40,
            fg_color="green",
            state="disabled"
        )
        self.process_btn.pack(side="right", padx=10)

        # Progress frame
        progress_frame = ctk.CTkFrame(self.parent)
        progress_frame.pack(padx=20, pady=10, fill="x")

        self.progress_label = ctk.CTkLabel(
            progress_frame,
            text="Chưa bắt đầu",
            font=("Arial", 12)
        )
        self.progress_label.pack(pady=5)

        self.progress_bar = ctk.CTkProgressBar(progress_frame)
        self.progress_bar.pack(fill="x", padx=20, pady=5)
        self.progress_bar.set(0)

        # Results text area
        results_frame = ctk.CTkFrame(self.parent)
        results_frame.pack(padx=20, pady=10, fill="both", expand=True)

        results_title = ctk.CTkLabel(
            results_frame,
            text="Kết Quả",
            font=("Arial", 14, "bold")
        )
        results_title.pack(pady=5)

        self.results_text = ctk.CTkTextbox(
            results_frame,
            font=("Consolas", 10),
            height=300
        )
        self.results_text.pack(fill="both", expand=True, padx=10, pady=10)

        # Export buttons
        export_frame = ctk.CTkFrame(self.parent)
        export_frame.pack(padx=20, pady=10, fill="x")

        self.export_csv_btn = ctk.CTkButton(
            export_frame,
            text="📊 Export CSV",
            command=lambda: self.export_results('csv'),
            state="disabled"
        )
        self.export_csv_btn.pack(side="left", padx=10)

        self.export_excel_btn = ctk.CTkButton(
            export_frame,
            text="📈 Export Excel",
            command=lambda: self.export_results('excel'),
            state="disabled"
        )
        self.export_excel_btn.pack(side="left", padx=10)

    def select_files(self):
        """Select multiple image files"""
        files = filedialog.askopenfilenames(
            title="Chọn ảnh",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff *.webp"),
                ("All files", "*.*")
            ]
        )

        if files:
            self.image_files = list(files)
            self.update_file_count()

    def select_folder(self):
        """Select folder containing images"""
        folder = filedialog.askdirectory(title="Chọn folder")

        if folder:
            # Find all image files in folder
            self.image_files = []
            for filename in os.listdir(folder):
                filepath = os.path.join(folder, filename)
                if os.path.isfile(filepath) and is_image_file(filepath):
                    self.image_files.append(filepath)

            self.update_file_count()

    def update_file_count(self):
        """Update file count label"""
        count = len(self.image_files)
        self.file_count_label.configure(text=f"Đã chọn: {count} file")

        if count > 0:
            self.process_btn.configure(state="normal")
        else:
            self.process_btn.configure(state="disabled")

    def start_processing(self):
        """Start batch processing in background thread"""
        if self.is_processing:
            return

        self.is_processing = True
        self.results = []

        # Disable buttons
        self.select_files_btn.configure(state="disabled")
        self.select_folder_btn.configure(state="disabled")
        self.process_btn.configure(state="disabled")

        # Clear results
        self.results_text.delete("1.0", "end")

        # Start processing thread
        thread = threading.Thread(target=self.process_batch, daemon=True)
        thread.start()

    def process_batch(self):
        """Process all images"""
        detector = self.get_detector()
        total = len(self.image_files)

        for i, filepath in enumerate(self.image_files):
            try:
                # Update progress
                self.progress_label.configure(text=f"Đang xử lý: {i+1}/{total} - {os.path.basename(filepath)}")
                self.progress_bar.set((i + 1) / total)

                # Load and detect
                image = cv2.imread(filepath)
                if image is None:
                    self.add_result_line(f"❌ {os.path.basename(filepath)} - Lỗi đọc file")
                    continue

                detections, person_count, chair_count = detector.detect(image)

                # Save result
                result = {
                    'filename': os.path.basename(filepath),
                    'path': filepath,
                    'person_count': person_count,
                    'chair_count': chair_count,
                    'total': person_count + chair_count
                }
                self.results.append(result)

                # Display result
                self.add_result_line(
                    f"✅ {result['filename']}: Người={person_count}, Ghế={chair_count}, Tổng={result['total']}"
                )

            except Exception as e:
                self.add_result_line(f"❌ {os.path.basename(filepath)} - Lỗi: {str(e)}")

        # Done
        self.progress_label.configure(text=f"✅ Hoàn thành! Xử lý {len(self.results)}/{total} file")
        self.progress_bar.set(1.0)

        # Enable buttons
        self.select_files_btn.configure(state="normal")
        self.select_folder_btn.configure(state="normal")
        self.process_btn.configure(state="normal")
        self.export_csv_btn.configure(state="normal")
        self.export_excel_btn.configure(state="normal")

        self.is_processing = False

    def add_result_line(self, text):
        """Add line to results text"""
        self.results_text.insert("end", text + "\n")
        self.results_text.see("end")

    def export_results(self, format_type):
        """Export results to CSV or Excel"""
        if not self.results:
            messagebox.showwarning("Cảnh báo", "Chưa có kết quả để export!")
            return

        try:
            # Create DataFrame
            df = pd.DataFrame(self.results)

            # Choose save location
            if format_type == 'csv':
                filepath = filedialog.asksaveasfilename(
                    defaultextension=".csv",
                    filetypes=[("CSV files", "*.csv")],
                    initialfile=f"batch_results_{get_timestamp()}.csv"
                )
                if filepath:
                    df.to_csv(filepath, index=False, encoding='utf-8-sig')
            else:  # excel
                filepath = filedialog.asksaveasfilename(
                    defaultextension=".xlsx",
                    filetypes=[("Excel files", "*.xlsx")],
                    initialfile=f"batch_results_{get_timestamp()}.xlsx"
                )
                if filepath:
                    df.to_excel(filepath, index=False)

            if filepath:
                messagebox.showinfo("Thành công", f"Đã lưu kết quả!\n{filepath}")

        except Exception as e:
            messagebox.showerror("Lỗi", f"Lỗi khi export: {str(e)}")
