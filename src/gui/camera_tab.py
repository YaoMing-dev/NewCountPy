"""
Camera Tab - Real-time webcam with on-demand detection (OPTIMIZED)
Video: 30 FPS | Detection: On user request
"""
import cv2
import threading
import time
from PIL import Image
import customtkinter as ctk
from tkinter import messagebox
from utils import get_timestamp, save_image, get_project_root
import os
import numpy as np


class CameraTab:
    """Real-time camera tab with on-demand detection (OPTIMIZED)"""

    def __init__(self, parent, get_detector_func, database):
        self.parent = parent
        self.get_detector = get_detector_func
        self.database = database

        # Camera state
        self.camera = None
        self.is_running = False
        self.current_frame = None
        self.display_frame = None

        # Detection state
        self.last_detections = []
        self.last_person_count = 0
        self.last_chair_count = 0
        self.last_detection_time = None
        self.is_detecting = False

        # FPS tracking
        self.fps = 0
        self.frame_count = 0
        self.start_time = None

        self.setup_ui()

    def setup_ui(self):
        """Setup UI components"""
        # Top controls
        controls_frame = ctk.CTkFrame(self.parent)
        controls_frame.pack(padx=20, pady=20, fill="x")

        # Camera selection
        camera_label = ctk.CTkLabel(controls_frame, text="Camera:", font=("Arial", 12))
        camera_label.pack(side="left", padx=10)

        self.camera_combo = ctk.CTkComboBox(
            controls_frame,
            values=["Camera 0", "Camera 1", "Camera 2"],
            width=120
        )
        self.camera_combo.set("Camera 0")
        self.camera_combo.pack(side="left", padx=5)

        # Start button
        self.start_btn = ctk.CTkButton(
            controls_frame,
            text="▶️ Start",
            command=self.start_camera,
            font=("Arial", 13, "bold"),
            height=35,
            fg_color="green",
            width=100
        )
        self.start_btn.pack(side="left", padx=10)

        # Stop button
        self.stop_btn = ctk.CTkButton(
            controls_frame,
            text="⏹️ Stop",
            command=self.stop_camera,
            font=("Arial", 13, "bold"),
            height=35,
            fg_color="red",
            width=100,
            state="disabled"
        )
        self.stop_btn.pack(side="left", padx=5)

        # Detect button (NEW!)
        self.detect_btn = ctk.CTkButton(
            controls_frame,
            text="🔍 Detect Frame",
            command=self.detect_current_frame,
            font=("Arial", 13, "bold"),
            height=35,
            fg_color="#0078d4",
            width=140,
            state="disabled"
        )
        self.detect_btn.pack(side="left", padx=10)

        # Snapshot button
        self.snapshot_btn = ctk.CTkButton(
            controls_frame,
            text="📸 Snapshot",
            command=self.take_snapshot,
            font=("Arial", 13, "bold"),
            height=35,
            width=120,
            state="disabled"
        )
        self.snapshot_btn.pack(side="left", padx=5)

        # FPS label
        self.fps_label = ctk.CTkLabel(
            controls_frame,
            text="FPS: 0",
            font=("Arial", 12, "bold"),
            text_color="#00ff00"
        )
        self.fps_label.pack(side="right", padx=20)

        # Video display
        video_frame = ctk.CTkFrame(self.parent)
        video_frame.pack(padx=20, pady=10, fill="both", expand=True)

        self.video_label = ctk.CTkLabel(
            video_frame,
            text="📹 Chưa khởi động camera\n\nBấm 'Start' để bắt đầu\n\nVideo sẽ chạy 30 FPS real-time\nBấm 'Detect Frame' khi cần phát hiện",
            font=("Arial", 12),
            justify="center"
        )
        self.video_label.pack(expand=True, fill="both", padx=10, pady=10)

        # Info panel
        info_frame = ctk.CTkFrame(self.parent)
        info_frame.pack(padx=20, pady=10, fill="x")

        # Detection status
        self.status_label = ctk.CTkLabel(
            info_frame,
            text="⚪ Chưa có detection",
            font=("Arial", 11),
            text_color="#888888"
        )
        self.status_label.pack(pady=3)

        # Results
        self.info_label = ctk.CTkLabel(
            info_frame,
            text="👤 Người: 0  |  🪑 Ghế: 0  |  📊 Tổng: 0",
            font=("Arial", 15, "bold")
        )
        self.info_label.pack(pady=5)

    def start_camera(self):
        """Start camera capture"""
        if self.is_running:
            return

        # Get camera index
        camera_idx = int(self.camera_combo.get().split()[-1])

        # Open camera
        self.camera = cv2.VideoCapture(camera_idx)

        if not self.camera.isOpened():
            messagebox.showerror("Lỗi", f"Không thể mở Camera {camera_idx}!")
            return

        # Set camera properties for best performance
        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.camera.set(cv2.CAP_PROP_FPS, 30)
        self.camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Minimize latency

        self.is_running = True
        self.start_time = time.time()
        self.frame_count = 0

        # Reset detection
        self.last_detections = []
        self.last_detection_time = None

        # Update buttons
        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.detect_btn.configure(state="normal")
        self.snapshot_btn.configure(state="normal")
        self.camera_combo.configure(state="disabled")

        # Update status
        self.status_label.configure(
            text="🟢 Camera đang chạy - Video real-time 30 FPS",
            text_color="#00ff00"
        )

        # Start capture thread (ONLY CAPTURE, NO DETECTION!)
        thread = threading.Thread(target=self.capture_loop, daemon=True)
        thread.start()

    def capture_loop(self):
        """Main capture loop - ONLY CAPTURE AND DISPLAY (30 FPS)"""
        while self.is_running:
            ret, frame = self.camera.read()

            if not ret:
                break

            # Save current frame
            self.current_frame = frame.copy()
            self.frame_count += 1

            # Draw detection overlay if exists
            if self.last_detections:
                frame = self.draw_overlay(frame)

            # Display frame (FAST!)
            self.display_frame_fast(frame)

            # Update FPS
            elapsed = time.time() - self.start_time
            if elapsed > 0:
                self.fps = self.frame_count / elapsed
                if self.frame_count % 10 == 0:  # Update every 10 frames
                    self.fps_label.configure(text=f"FPS: {self.fps:.1f}")

            # Small delay to prevent CPU overload
            time.sleep(0.01)  # ~100 FPS max

    def draw_overlay(self, frame):
        """Draw detection boxes overlay on frame"""
        overlay = frame.copy()

        for det in self.last_detections:
            x1, y1, x2, y2 = det['bbox']
            label = det['class']
            conf = det['confidence']

            # Color based on class
            if label == 'person':
                color = (0, 255, 0)  # Green
            else:  # chair
                color = (0, 0, 255)  # Red

            # Draw box
            cv2.rectangle(overlay, (x1, y1), (x2, y2), color, 2)

            # Draw label
            text = f"{label}: {conf:.2f}"
            (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
            cv2.rectangle(overlay, (x1, y1 - th - 4), (x1 + tw, y1), color, -1)
            cv2.putText(overlay, text, (x1, y1 - 2),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

        # Add semi-transparent overlay
        frame = cv2.addWeighted(frame, 0.7, overlay, 0.3, 0)

        # Add summary text
        summary = f"Nguoi: {self.last_person_count} | Ghe: {self.last_chair_count}"
        cv2.putText(frame, summary, (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

        return frame

    def display_frame_fast(self, frame):
        """Display frame using CTkImage (OPTIMIZED)"""
        try:
            # Resize for display
            h, w = frame.shape[:2]
            max_w, max_h = 800, 600
            scale = min(max_w / w, max_h / h, 1.0)
            new_w, new_h = int(w * scale), int(h * scale)

            resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LINEAR)

            # Convert BGR to RGB
            rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)

            # Create CTkImage
            pil_image = Image.fromarray(rgb)
            ctk_image = ctk.CTkImage(
                light_image=pil_image,
                dark_image=pil_image,
                size=(new_w, new_h)
            )

            # Update label
            self.video_label.configure(image=ctk_image, text="")
            self.video_label.image = ctk_image

        except Exception as e:
            pass  # Ignore display errors

    def detect_current_frame(self):
        """Detect on current frame (ON-DEMAND)"""
        if self.current_frame is None or self.is_detecting:
            return

        # Run detection in background thread
        thread = threading.Thread(target=self._detect_worker, daemon=True)
        thread.start()

    def _detect_worker(self):
        """Worker thread for detection"""
        self.is_detecting = True

        # Update UI
        self.detect_btn.configure(text="⏳ Detecting...", state="disabled")
        self.status_label.configure(
            text="🟡 Đang phát hiện... (có thể mất vài giây)",
            text_color="#ffaa00"
        )

        try:
            # Get detector
            detector = self.get_detector()

            # Run detection on current frame
            detections, person_count, chair_count = detector.detect(self.current_frame)

            # Save results
            self.last_detections = detections
            self.last_person_count = person_count
            self.last_chair_count = chair_count
            self.last_detection_time = time.time()

            # Update UI
            total = person_count + chair_count
            self.info_label.configure(
                text=f"👤 Người: {person_count}  |  🪑 Ghế: {chair_count}  |  📊 Tổng: {total}"
            )

            # Update status
            time_ago = "Vừa xong"
            self.status_label.configure(
                text=f"🟢 Detection thành công | {time_ago}",
                text_color="#00ff00"
            )

        except Exception as e:
            messagebox.showerror("Lỗi", f"Lỗi khi detect: {str(e)}")
            self.status_label.configure(
                text=f"🔴 Lỗi detection: {str(e)}",
                text_color="#ff0000"
            )

        finally:
            self.is_detecting = False
            self.detect_btn.configure(text="🔍 Detect Frame", state="normal")

    def take_snapshot(self):
        """Take snapshot and save to history"""
        if self.current_frame is None:
            messagebox.showwarning("Cảnh báo", "Chưa có frame để chụp!")
            return

        # If no detection, ask user
        if not self.last_detections:
            response = messagebox.askyesno(
                "Chưa detect",
                "Chưa có detection cho frame này.\nBạn có muốn detect trước khi lưu không?"
            )
            if response:
                # Detect first
                self.detect_current_frame()
                # Wait a bit (not ideal, but simple)
                messagebox.showinfo("Thông báo", "Đang detect... Vui lòng đợi và bấm Snapshot lại sau khi xong.")
                return

        try:
            # Draw detections on frame
            annotated = self.current_frame.copy()
            if self.last_detections:
                annotated = self.draw_overlay(annotated)

            # Save to history folder
            history_dir = os.path.join(get_project_root(), 'history')
            timestamp = get_timestamp()
            filename = f"camera_{timestamp}.jpg"
            saved_path = save_image(annotated, history_dir, filename)

            # Save to database
            self.database.add_detection(
                source_type='camera',
                source_path=f"Camera {self.camera_combo.get().split()[-1]}",
                person_count=self.last_person_count,
                chair_count=self.last_chair_count,
                total_count=self.last_person_count + self.last_chair_count,
                confidence_threshold=0.5,
                saved_image_path=saved_path,
                detections=self.last_detections
            )

            messagebox.showinfo("Thành công", f"Đã chụp và lưu!\n{saved_path}")

        except Exception as e:
            messagebox.showerror("Lỗi", f"Lỗi khi chụp: {str(e)}")

    def stop_camera(self):
        """Stop camera capture"""
        self.is_running = False

        if self.camera:
            time.sleep(0.1)  # Wait for thread to stop
            self.camera.release()
            self.camera = None

        # Update buttons
        self.start_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        self.detect_btn.configure(state="disabled")
        self.snapshot_btn.configure(state="disabled")
        self.camera_combo.configure(state="normal")

        # Clear display
        self.video_label.configure(
            image=None,
            text="📹 Camera đã dừng\n\nBấm 'Start' để khởi động lại"
        )

        # Update status
        self.status_label.configure(
            text="⚪ Camera đã dừng",
            text_color="#888888"
        )
        self.info_label.configure(text="👤 Người: 0  |  🪑 Ghế: 0  |  📊 Tổng: 0")
        self.fps_label.configure(text="FPS: 0")

        # Reset detection
        self.last_detections = []

    def cleanup(self):
        """Cleanup when tab is closed"""
        self.stop_camera()
