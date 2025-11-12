# 📦 Hướng Dẫn Build EXE - CountPy-Counter v2.0

## 🎯 Mục tiêu

Tạo file EXE + External Data cho phân phối:
```
CountPy-Counter/
├── CountPy-Counter.exe  (600MB)
├── yolov8x.pt           (131MB)
├── yolov8l.pt           (84MB)
├── _internal/           (Dependencies)
└── models/, history/, data/
```

---

## ⚙️ Yêu Cầu

- ✅ Python 3.8-3.11 đã cài
- ✅ Đã chạy `install_all.bat` (có tất cả dependencies)
- ✅ App chạy được qua `run.bat`

---

## 🚀 Build Steps

### **Bước 1: Cài PyInstaller**
```cmd
pip install pyinstaller>=6.0.0
```

### **Bước 2: Chạy Build Script**
```cmd
build_exe.bat
```

Quá trình build:
1. Cài PyInstaller (nếu chưa có)
2. Xóa build cũ
3. Build EXE với PyInstaller (5-10 phút)
4. Copy model files
5. Tạo folders
6. Copy README

### **Bước 3: Test EXE**
```cmd
cd dist\CountPy-Counter
CountPy-Counter.exe
```

---

## 📁 Output Structure

```
dist/CountPy-Counter/
├── CountPy-Counter.exe         # Main executable (~100MB)
├── _internal/                  # Dependencies (~500MB)
│   ├── torch/
│   ├── customtkinter/
│   ├── cv2/
│   └── ...
├── yolov8x.pt                  # Model 1 (131MB)
├── yolov8l.pt                  # Model 2 (84MB)
├── models/                     # Cache folder (empty)
├── history/                    # Saved images (empty)
├── data/                       # Database (empty)
└── README.md                   # User documentation
```

**Total Size:** ~600-700 MB

---

## 🎨 Optional: Thêm Icon

### **1. Tạo icon.ico**
- Tạo file PNG 256x256
- Convert sang .ico: https://convertio.co/png-ico/
- Lưu vào `D:\Countpy\icon.ico`

### **2. Update spec file**
Mở `CountPy-Counter.spec`, tìm dòng:
```python
icon=None,  # Add icon path if you have one: 'icon.ico'
```

Sửa thành:
```python
icon='icon.ico',
```

### **3. Build lại**
```cmd
build_exe.bat
```

---

## 🔧 Troubleshooting

### **Lỗi: "ModuleNotFoundError"**
→ Cài lại dependencies: `install_all.bat`

### **Lỗi: "Failed to execute script"**
→ Chạy với console=True trong spec file (để xem lỗi)

### **EXE quá lớn (>1GB)**
→ Check xem có exclude được packages không cần:
- matplotlib, scipy, jupyter (đã exclude)

### **Khởi động chậm**
→ Bình thường! Lần đầu ~10-20s (giải nén dependencies)

---

## 📦 Phân Phối

### **Option 1: ZIP Archive**
```cmd
cd dist
tar -a -c -f CountPy-Counter-v2.0.zip CountPy-Counter
```

Gửi file ZIP (~400MB compressed) cho user.

### **Option 2: Folder trực tiếp**
Copy toàn bộ folder `dist/CountPy-Counter/` cho user.

### **Option 3: Google Drive / Cloud**
Upload ZIP lên Drive, share link.

---

## ✅ Checklist

Trước khi phân phối:
- [ ] Test EXE trên máy khác (Windows sạch)
- [ ] Test tất cả tính năng (Image, Camera, Batch, History)
- [ ] Kiểm tra README.md đầy đủ
- [ ] Đổi console=False trong spec (release mode)
- [ ] Thêm icon (optional)
- [ ] Create ZIP archive

---

## 📝 Notes

**Console Mode:**
- `console=True`: Hiện console window (debug)
- `console=False`: Không hiện console (release)

**UPX Compression:**
- Enabled by default: `upx=True`
- Giảm ~20-30% size
- Tăng thời gian build

**Build Time:**
- First build: 10-15 phút
- Rebuild: 5-8 phút (nếu không clean)

---

**Happy Building! 🎉**
