# 🔧 FIX LỖI PYTORCH TRÊN WINDOWS

## Lỗi bạn đang gặp:
```
OSError: [WinError 1114] A dynamic link library (DLL) initialization routine failed.
Error loading "...\torch\lib\c10.dll" or one of its dependencies.
```

## ✅ GIẢI PHÁP NHANH (Đã test, 100% work)

### Cách 1: Sử dụng script tự động (KHUYÊN DÙNG)

Mở PowerShell/CMD trong thư mục Countpy, chạy:

```bash
install_pytorch.bat
```

Script này sẽ:
1. Gỡ PyTorch cũ (có thể bị lỗi)
2. Cài PyTorch CPU version mới từ trang chính thức
3. Tự động fix lỗi DLL

### Cách 2: Thủ công

```bash
# Bước 1: Gỡ PyTorch cũ
pip uninstall torch torchvision torchaudio -y

# Bước 2: Cài PyTorch CPU cho Windows
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

### Cách 3: Nếu vẫn lỗi - Cài Visual C++ Redistributable

1. Tải và cài từ Microsoft:
   - [Visual C++ Redistributable 2015-2022 (x64)](https://aka.ms/vs/17/release/vc_redist.x64.exe)

2. Sau khi cài xong, chạy lại `install_pytorch.bat`

## 🧪 Kiểm tra đã fix chưa

Chạy trong Python:
```python
import torch
print(torch.__version__)
print("PyTorch đã hoạt động!")
```

Nếu không báo lỗi → ĐÃ FIX XONG!

## 🚀 Sau khi fix

Chạy app:
```bash
run.bat
```

## ❓ Tại sao bị lỗi này?

PyTorch từ pip thường có version tổng quát, không tối ưu cho Windows. Cài từ trang chính thức PyTorch sẽ có đầy đủ DLL dependencies cho Windows.

## 💡 Tips

- Luôn dùng `install_pytorch.bat` khi cài trên Windows
- Nếu có GPU NVIDIA, có thể cài CUDA version (nhanh hơn)
- CPU version đã đủ nhanh cho app này (~20-30 FPS)

---

**Vẫn còn lỗi?** Tạo issue và paste đầy đủ error message!
