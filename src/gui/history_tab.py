"""
History Tab - View detection history
"""
import os
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image


class HistoryTab:
    """History viewing tab"""

    def __init__(self, parent, database):
        self.parent = parent
        self.database = database

        self.history_data = []

        self.setup_ui()
        self.load_history()

    def setup_ui(self):
        """Setup UI components"""
        # Top controls
        controls_frame = ctk.CTkFrame(self.parent)
        controls_frame.pack(padx=20, pady=20, fill="x")

        # Refresh button
        self.refresh_btn = ctk.CTkButton(
            controls_frame,
            text="🔄 Refresh",
            command=self.load_history,
            font=("Arial", 14, "bold"),
            height=40
        )
        self.refresh_btn.pack(side="left", padx=10, pady=10)

        # Clear button
        self.clear_btn = ctk.CTkButton(
            controls_frame,
            text="🗑️ Xóa Tất Cả",
            command=self.clear_history,
            font=("Arial", 14, "bold"),
            height=40,
            fg_color="red"
        )
        self.clear_btn.pack(side="right", padx=10)

        # History text area
        history_frame = ctk.CTkFrame(self.parent)
        history_frame.pack(padx=20, pady=10, fill="both", expand=True)

        history_title = ctk.CTkLabel(
            history_frame,
            text="Lịch Sử Phát Hiện",
            font=("Arial", 14, "bold")
        )
        history_title.pack(pady=5)

        self.history_text = ctk.CTkTextbox(
            history_frame,
            font=("Consolas", 10),
            height=500
        )
        self.history_text.pack(fill="both", expand=True, padx=10, pady=10)

    def load_history(self):
        """Load history from database"""
        try:
            self.history_data = self.database.get_all_history()

            # Clear text
            self.history_text.delete("1.0", "end")

            if not self.history_data:
                self.history_text.insert("1.0", "Chưa có lịch sử phát hiện nào.\n\nHãy detect ảnh và lưu kết quả!")
                return

            # Display header
            header = f"{'ID':<6} {'Thời gian':<20} {'Loại':<10} {'Người':<8} {'Ghế':<8} {'Tổng':<8} {'File'}\n"
            separator = "=" * 100 + "\n"

            self.history_text.insert("end", header)
            self.history_text.insert("end", separator)

            # Display each record
            for record in self.history_data:
                line = (
                    f"{record['id']:<6} "
                    f"{record['timestamp']:<20} "
                    f"{record['source_type']:<10} "
                    f"{record['person_count']:<8} "
                    f"{record['chair_count']:<8} "
                    f"{record['total_count']:<8} "
                    f"{os.path.basename(record['source_path']) if record['source_path'] else 'N/A'}\n"
                )
                self.history_text.insert("end", line)

            # Summary
            total_records = len(self.history_data)
            total_persons = sum(r['person_count'] for r in self.history_data)
            total_chairs = sum(r['chair_count'] for r in self.history_data)

            summary = (
                f"\n{separator}"
                f"📊 TỔNG KẾT: {total_records} lần phát hiện | "
                f"Người: {total_persons} | Ghế: {total_chairs}\n"
            )
            self.history_text.insert("end", summary)

        except Exception as e:
            messagebox.showerror("Lỗi", f"Lỗi khi tải lịch sử: {str(e)}")

    def clear_history(self):
        """Clear all history"""
        if not self.history_data:
            messagebox.showinfo("Thông báo", "Lịch sử đã trống!")
            return

        confirm = messagebox.askyesno(
            "Xác nhận",
            f"Bạn có chắc muốn xóa tất cả {len(self.history_data)} bản ghi?\n\nHành động này không thể hoàn tác!"
        )

        if confirm:
            try:
                self.database.clear_all_history()
                self.load_history()
                messagebox.showinfo("Thành công", "Đã xóa toàn bộ lịch sử!")
            except Exception as e:
                messagebox.showerror("Lỗi", f"Lỗi khi xóa: {str(e)}")
