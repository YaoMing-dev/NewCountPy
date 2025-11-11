# CountPy-Counter 🎯

Ứng dụng desktop đếm người và ghế tự động sử dụng AI (YOLOv8) - Đơn giản, Nhanh, Chính xác.

![Version](https://img.shields.io/badge/version-1.0-blue)
![Python](https://img.shields.io/badge/python-3.8+-green)
![License](https://img.shields.io/badge/license-MIT-orange)

## ✨ Tính Năng

- **Nhận diện cực chính xác**: YOLOv8s + Enhanced Detection Engine
  - Multi-threshold detection (ngưỡng khác nhau cho người/ghế)
  - Image preprocessing (CLAHE + sharpening) cho ghế tối màu
  - NMS duplicate removal
  - **ĐẶC BIỆT**: Nhận diện tốt ghế đen, ghế bị che khuất
- **Đa dạng loại ghế**: Ghế bọc vải (trắng/đen), ghế sự kiện, ghế nhựa, ghế hội trường
- **4 chế độ hoạt động**:
  - 📸 **Ảnh Đơn**: Upload và phân tích từng ảnh
  - 📹 **Camera**: Nhận diện real-time từ webcam/camera
  - 📁 **Nhiều Ảnh**: Xử lý hàng loạt nhiều ảnh cùng lúc
  - 📊 **Lịch Sử**: Xem lại kết quả đã lưu
- **Điều chỉnh ngưỡng tin cậy**: Tùy chỉnh độ chính xác theo nhu cầu (0.1 - 0.9)
- **Xuất kết quả**: Export sang CSV, Excel (XLSX), và JSON
- **Giao diện đẹp**: Dark theme hiện đại, dễ sử dụng
- **Lưu lịch sử**: Tất cả kết quả được lưu vào database SQLite

## 📋 Yêu Cầu Hệ Thống

- **Hệ điều hành**: Windows 10/11, macOS, hoặc Linux
- **Python**: 3.8 trở lên
- **RAM**: Tối thiểu 4GB (khuyên dùng 8GB+)
- **GPU**: Không bắt buộc (có GPU sẽ nhanh hơn)

## 🚀 Cài Đặt

### Bước 1: Clone hoặc tải project

```bash
git clone <repository-url>
cd Countpy
```

### Bước 2: Tạo môi trường ảo (khuyến nghị)

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Bước 3: Cài đặt dependencies

**Windows (Khuyên dùng - Tự động fix PyTorch):**
```bash
setup.bat
```

**Hoặc cài thủ công:**
```bash
# Cài dependencies
pip install -r requirements.txt

# Cài PyTorch riêng (FIX lỗi DLL trên Windows)
install_pytorch.bat
```

**macOS/Linux:**
```bash
pip install -r requirements.txt
pip install torch torchvision torchaudio
```

**Lưu ý**:
- Lần đầu chạy, YOLOv8 sẽ tự động tải model (~6MB) từ internet
- Trên Windows, PyTorch cần cài đặt riêng để tránh lỗi DLL

## 💡 Cách Sử Dụng

### Chạy ứng dụng

**Cách 1: Sử dụng file run.bat (Windows)**
```bash
run.bat
```

**Cách 2: Chạy trực tiếp**
```bash
python src/main.py
```

### Hướng dẫn sử dụng từng tab

#### 📸 Tab Ảnh Đơn

1. Click nút **"Chọn Ảnh"** để upload ảnh
2. Điều chỉnh **ngưỡng tin cậy** bằng thanh trượt (mặc định 0.50)
3. Click **"Nhận Diện"** để phân tích
4. Xem kết quả: số người (xanh), số ghế (đỏ)
5. Click **"Lưu Kết Quả"** để lưu vào lịch sử

**Tips:**
- Ngưỡng thấp (0.3-0.4): Phát hiện nhiều hơn, có thể bị nhầm
- Ngưỡng cao (0.6-0.8): Chính xác hơn, bỏ sót ít hơn

#### 📹 Tab Camera

1. Chọn camera từ dropdown (nếu có nhiều camera)
2. Click **"Bắt Đầu"** để khởi động camera
3. Xem kết quả real-time với FPS counter
4. Click **"Chụp & Lưu"** để lưu snapshot hiện tại
5. Click **"Dừng"** khi hoàn thành

**Tips:**
- Đảm bảo đủ ánh sáng để phát hiện tốt hơn
- Camera sẽ chạy ở ~20-30 FPS tùy cấu hình máy

#### 📁 Tab Nhiều Ảnh

1. Click **"Chọn Nhiều Ảnh"** hoặc **"Chọn Thư Mục"**
2. Tích chọn **"Lưu ảnh đã nhận diện"** nếu muốn
3. Click **"Bắt Đầu Xử Lý"**
4. Theo dõi tiến trình qua progress bar
5. Xem bảng kết quả chi tiết
6. Click **"Xuất Kết Quả"** để export ra file

**Format xuất:**
- **CSV**: Dễ mở bằng Excel/Google Sheets
- **JSON**: Dữ liệu có cấu trúc, dễ xử lý bằng code
- **XLSX**: File Excel chuyên nghiệp

#### 📊 Tab Lịch Sử

1. Xem toàn bộ lịch sử nhận diện
2. Lọc theo ngày hoặc nguồn (Ảnh đơn/Camera/Nhiều ảnh)
3. Double-click để xem lại ảnh đã lưu
4. Xóa từng bản ghi hoặc xóa toàn bộ lịch sử
5. Xem thống kê tổng quan

## 📁 Cấu Trúc Project

```
Countpy/
├── src/
│   ├── main.py              # Entry point
│   ├── detection_engine.py  # YOLOv8 detection logic
│   ├── database.py          # SQLite database
│   ├── utils.py             # Helper functions
│   └── ui/
│       ├── main_window.py   # Main window
│       ├── image_tab.py     # Single image tab
│       ├── camera_tab.py    # Camera tab
│       ├── batch_tab.py     # Batch processing tab
│       └── history_tab.py   # History tab
├── models/                  # YOLOv8 models (auto-downloaded)
├── images/                  # Sample images
├── history/                 # Saved detection results
├── data/                    # SQLite database
├── requirements.txt         # Python dependencies
├── run.bat                  # Quick run script (Windows)
└── README.md               # This file
```

## ⚙️ Cấu Hình Nâng Cao

### Thay đổi model YOLO

Mở file `src/detection_engine.py` và thay đổi:

```python
# Thay vì yolov8n.pt (nano - nhanh nhưng kém chính xác)
# Có thể dùng:
# - yolov8s.pt (small - cân bằng)
# - yolov8m.pt (medium - chính xác hơn)
# - yolov8l.pt (large - rất chính xác nhưng chậm)
# - yolov8x.pt (extra large - chính xác nhất nhưng rất chậm)
```

### Thay đổi ngưỡng mặc định

Mở file `src/main.py` dòng:

```python
detector = DetectionEngine(model_name='yolov8n.pt', confidence_threshold=0.5)
```

Thay `0.5` thành giá trị mong muốn (0.1 - 0.9)

## ❓ Câu Hỏi Thường Gặp

**Q: Ứng dụng không nhận diện được ghế?**
A: YOLOv8 được train trên COCO dataset, có thể nhận diện hầu hết các loại ghế. Nếu không nhận diện được:
- Thử giảm ngưỡng tin cậy xuống 0.3-0.4
- Đảm bảo ghế rõ ràng trong ảnh, không bị che khuất

**Q: Tốc độ xử lý chậm?**
A:
- Đảm bảo đã cài đặt đúng PyTorch với CUDA nếu có GPU
- Thử model nhỏ hơn (yolov8n.pt)
- Giảm độ phân giải ảnh input

**Q: Lỗi "DLL initialization routine failed" hoặc "Error loading c10.dll"? (Windows)**
A: Đây là lỗi PyTorch trên Windows. Fix bằng cách:
```bash
# Gỡ PyTorch cũ
pip uninstall torch torchvision torchaudio -y

# Cài lại đúng cách
install_pytorch.bat
```
Hoặc nếu vẫn lỗi, cài Visual C++ Redistributable từ Microsoft.

**Q: Lỗi "No module named 'ultralytics'"?**
A: Chạy lại `pip install -r requirements.txt`

**Q: Camera không hoạt động?**
A:
- Kiểm tra quyền truy cập camera
- Đảm bảo không có ứng dụng nào khác đang dùng camera
- Thử chọn camera khác từ dropdown

## 🐛 Báo Lỗi

Nếu gặp lỗi, vui lòng:
1. Kiểm tra lại yêu cầu hệ thống và dependencies
2. Tạo issue với đầy đủ thông tin:
   - Hệ điều hành
   - Python version
   - Error message đầy đủ
   - Steps để reproduce

## 📝 Changelog

### v2.0 (2025-01-11) - Enhanced Detection
- 🚀 **MAJOR UPDATE**: Enhanced Detection Engine
  - YOLOv8s model (chính xác hơn 30-40% so với YOLOv8n)
  - Multi-threshold detection (người: 0.45, ghế: 0.25)
  - Image preprocessing cho ghế tối màu
  - NMS duplicate removal
- ✅ Phát hiện tốt ghế đen bọc vải (giải quyết vấn đề chính)
- ✅ Test script: `test.bat` để verify độ chính xác

### v1.0 (2025-01-11)
- ✨ Release đầu tiên
- ✅ 4 chế độ: Ảnh đơn, Camera, Nhiều ảnh, Lịch sử
- ✅ Xuất kết quả CSV/JSON/Excel
- ✅ Dark theme UI
- ✅ SQLite database

## 📄 License

MIT License - Tự do sử dụng cho mọi mục đích

## 🙏 Credits

- **YOLOv8**: [Ultralytics](https://github.com/ultralytics/ultralytics)
- **PyQt5**: Qt Framework
- **OpenCV**: Computer Vision Library

---

**Phát triển bởi**: CountPy Team
**Version**: 1.0
**Ngày**: 11/01/2025

🌟 Nếu thấy hữu ích, đừng quên star repo này!
