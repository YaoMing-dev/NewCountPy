"""
Image Tab - Single image detection (OPTIMIZED)
"""
import os
import cv2
import threading
import time
from PIL import Image
import customtkinter as ctk
from tkinter import filedialog, messagebox
from utils import get_timestamp, draw_detections, save_image


class ImageTab:
    """Single image detection tab (optimized with threading)"""

    def __init__(self, parent, get_detector_func, database):
        self.parent = parent
        self.get_detector = get_detector_func
        self.database = database

        self.current_image = None
        self.current_image_path = None
        self.detections = None
        self.person_count = 0
        self.chair_count = 0

        # Threading
        self.detection_thread = None
        self.is_detecting = False
        self.cancel_detection = False

        # Debouncing
        self.slider_timer = None

        self.setup_ui()

    def setup_ui(self):
        """Setup UI components"""
        # Main container with 2 columns
        self.parent.grid_columnconfigure(0, weight=1)
        self.parent.grid_columnconfigure(1, weight=1)
        self.parent.grid_rowconfigure(1, weight=1)

        # Top controls
        controls_frame = ctk.CTkFrame(self.parent)
        controls_frame.grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky="ew")

        # Upload button
        self.upload_btn = ctk.CTkButton(
            controls_frame,
            text="📤 Chọn Ảnh",
            command=self.upload_image,
            font=("Arial", 14, "bold"),
            height=40
        )
        self.upload_btn.pack(side="left", padx=10, pady=10)

        # Threshold slider
        threshold_label = ctk.CTkLabel(controls_frame, text="Độ tin cậy:", font=("Arial", 12))
        threshold_label.pack(side="left", padx=(20, 5))

        self.threshold_slider = ctk.CTkSlider(
            controls_frame,
            from_=0.1,
            to=0.9,
            number_of_steps=80,
            command=self.on_threshold_change
        )
        self.threshold_slider.set(0.5)
        self.threshold_slider.pack(side="left", padx=5, fill="x", expand=True)

        self.threshold_value_label = ctk.CTkLabel(
            controls_frame,
            text="0.50",
            font=("Arial", 12, "bold")
        )
        self.threshold_value_label.pack(side="left", padx=5)

        # Detect button
        self.detect_btn = ctk.CTkButton(
            controls_frame,
            text="🔍 Detect",
            command=self.run_detection,
            font=("Arial", 14, "bold"),
            height=40,
            fg_color="green",
            state="disabled"
        )
        self.detect_btn.pack(side="left", padx=10)

        # Save button
        self.save_btn = ctk.CTkButton(
            controls_frame,
            text="💾 Lưu",
            command=self.save_result,
            font=("Arial", 14, "bold"),
            height=40,
            state="disabled"
        )
        self.save_btn.pack(side="left", padx=10)

        # Left panel - Original image
        left_panel = ctk.CTkFrame(self.parent)
        left_panel.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")

        left_title = ctk.CTkLabel(left_panel, text="Ảnh Gốc", font=("Arial", 14, "bold"))
        left_title.pack(pady=5)

        self.original_image_label = ctk.CTkLabel(
            left_panel,
            text="Chưa có ảnh\n\nBấm 'Chọn Ảnh' để bắt đầu",
            font=("Arial", 12)
        )
        self.original_image_label.pack(expand=True, fill="both", padx=10, pady=10)

        # Right panel - Detected image
        right_panel = ctk.CTkFrame(self.parent)
        right_panel.grid(row=1, column=1, padx=10, pady=10, sticky="nsew")

        right_title = ctk.CTkLabel(right_panel, text="Kết Quả", font=("Arial", 14, "bold"))
        right_title.pack(pady=5)

        self.result_image_label = ctk.CTkLabel(
            right_panel,
            text="Chờ detect...",
            font=("Arial", 12)
        )
        self.result_image_label.pack(expand=True, fill="both", padx=10, pady=10)

        # Bottom - Results info
        results_frame = ctk.CTkFrame(self.parent)
        results_frame.grid(row=2, column=0, columnspan=2, padx=10, pady=10, sticky="ew")

        self.results_label = ctk.CTkLabel(
            results_frame,
            text="👤 Người: 0  |  🪑 Ghế: 0  |  📊 Tổng: 0",
            font=("Arial", 16, "bold")
        )
        self.results_label.pack(pady=10)

    def upload_image(self):
        """Upload image file"""
        file_path = filedialog.askopenfilename(
            title="Chọn ảnh",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff *.webp"),
                ("All files", "*.*")
            ]
        )

        if not file_path:
            return

        # Load image
        self.current_image = cv2.imread(file_path)
        if self.current_image is None:
            messagebox.showerror("Lỗi", "Không thể đọc ảnh!")
            return

        self.current_image_path = file_path

        # Display original image (OPTIMIZED with CTkImage)
        self.display_image_optimized(self.current_image, self.original_image_label)

        # Enable detect button
        self.detect_btn.configure(state="normal")

        # Reset results
        self.result_image_label.configure(text="Bấm 'Detect' để phát hiện", image=None)
        self.results_label.configure(text="👤 Người: 0  |  🪑 Ghế: 0  |  📊 Tổng: 0")
        self.save_btn.configure(state="disabled")

    def display_image_optimized(self, cv_image, label_widget):
        """Display OpenCV image using CTkImage (FASTER)"""
        # Resize to fit (max 550x500)
        h, w = cv_image.shape[:2]
        max_w, max_h = 550, 500

        scale = min(max_w / w, max_h / h, 1.0)
        new_w, new_h = int(w * scale), int(h * scale)

        resized = cv2.resize(cv_image, (new_w, new_h), interpolation=cv2.INTER_AREA)

        # Convert BGR to RGB
        rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)

        # Convert to PIL Image
        pil_image = Image.fromarray(rgb)

        # Create CTkImage (better than PhotoImage!)
        ctk_image = ctk.CTkImage(
            light_image=pil_image,
            dark_image=pil_image,
            size=(new_w, new_h)
        )

        # Update label
        label_widget.configure(image=ctk_image, text="")
        label_widget.image = ctk_image  # Keep reference

    def on_threshold_change(self, value):
        """Handle threshold slider change with DEBOUNCING"""
        self.threshold_value_label.configure(text=f"{value:.2f}")

        # Cancel previous timer
        if self.slider_timer:
            self.slider_timer.cancel()

        # Auto re-detect after 500ms delay (debouncing)
        if self.current_image is not None and self.detections is not None:
            self.slider_timer = threading.Timer(0.5, self.run_detection)
            self.slider_timer.start()

    def run_detection(self):
        """Run detection in background thread (NON-BLOCKING)"""
        if self.current_image is None:
            return

        if self.is_detecting:
            # Cancel current detection
            self.cancel_detection = True
            return

        # Start detection in thread
        self.detection_thread = threading.Thread(target=self._detect_worker, daemon=True)
        self.detection_thread.start()

    def _detect_worker(self):
        """Worker thread for detection"""
        self.is_detecting = True
        self.cancel_detection = False

        # Show loading
        self.result_image_label.configure(text="⏳ Đang phát hiện...\nVui lòng đợi", image=None)
        self.detect_btn.configure(text="⏸ Hủy", fg_color="orange")

        try:
            # Get detector (lazy load)
            detector = self.get_detector()

            # Set threshold
            threshold = self.threshold_slider.get()
            detector.set_confidence_threshold(threshold)

            # Run detection (this takes time!)
            self.detections, self.person_count, self.chair_count = detector.detect(
                self.current_image
            )

            # Check if cancelled
            if self.cancel_detection:
                self.result_image_label.configure(text="❌ Đã hủy", image=None)
                return

            # Draw results
            result_image = draw_detections(
                self.current_image.copy(),
                self.detections,
                self.person_count,
                self.chair_count
            )

            # Display result (OPTIMIZED)
            self.display_image_optimized(result_image, self.result_image_label)

            # Update results
            total = self.person_count + self.chair_count
            self.results_label.configure(
                text=f"👤 Người: {self.person_count}  |  🪑 Ghế: {self.chair_count}  |  📊 Tổng: {total}"
            )

            # Enable save button
            self.save_btn.configure(state="normal")

        except Exception as e:
            messagebox.showerror("Lỗi", f"Lỗi khi detect: {str(e)}")
            self.result_image_label.configure(text=f"❌ Lỗi:\n{str(e)}", image=None)

        finally:
            self.is_detecting = False
            self.detect_btn.configure(text="🔍 Detect", fg_color="green")

    def save_result(self):
        """Save detection result to database and history folder"""
        if self.detections is None:
            return

        try:
            # Draw annotated image
            annotated = draw_detections(
                self.current_image.copy(),
                self.detections,
                self.person_count,
                self.chair_count
            )

            # Save to history folder
            from utils import get_project_root
            history_dir = os.path.join(get_project_root(), 'history')
            timestamp = get_timestamp()
            filename = f"detect_{timestamp}.jpg"
            saved_path = save_image(annotated, history_dir, filename)

            # Save to database
            self.database.add_detection(
                source_type='image',
                source_path=self.current_image_path,
                person_count=self.person_count,
                chair_count=self.chair_count,
                total_count=self.person_count + self.chair_count,
                confidence_threshold=self.threshold_slider.get(),
                saved_image_path=saved_path,
                detections=self.detections
            )

            messagebox.showinfo("Thành công", f"Đã lưu kết quả!\n{saved_path}")

        except Exception as e:
            messagebox.showerror("Lỗi", f"Lỗi khi lưu: {str(e)}")
