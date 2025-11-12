@echo off
cls
echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║          COUNTPY-COUNTER - CÀI ĐẶT TỰ ĐỘNG                 ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo Script này sẽ tự động cài đặt:
echo   ✓ PyTorch 2.1.2 (CPU, tương thích Windows)
echo   ✓ NumPy 1.x (tương thích PyTorch)
echo   ✓ YOLOv8 Enhanced (Model tốt hơn cho ghế)
echo   ✓ PyQt5, OpenCV và các dependencies
echo.
echo Thời gian: ~3-5 phút (tùy tốc độ mạng)
echo.
pause

echo.
echo [1/5] Gỡ packages cũ...
pip uninstall torch torchvision torchaudio numpy -y >nul 2>&1

echo [2/5] Cài NumPy 1.x...
pip install "numpy<2.0" --quiet

echo [3/5] Cài PyTorch 2.1.2...
pip install torch==2.1.2 torchvision==0.16.2 torchaudio==2.1.2 --index-url https://download.pytorch.org/whl/cpu --quiet

echo [4/5] Cài dependencies còn lại...
pip install ultralytics opencv-python customtkinter Pillow pandas openpyxl python-dateutil --quiet

echo [5/5] Kiểm tra...
python -c "import torch, numpy, cv2, customtkinter; from ultralytics import YOLO; print('\n✓ Tất cả đã cài đặt thành công!')" 2>nul

if %errorlevel% equ 0 (
    echo.
    echo ╔════════════════════════════════════════════════════════════╗
    echo ║               ✓ CÀI ĐẶT THÀNH CÔNG!                        ║
    echo ╚════════════════════════════════════════════════════════════╝
    echo.
    echo Chạy ứng dụng: run.bat
    echo.
) else (
    echo.
    echo ╔════════════════════════════════════════════════════════════╗
    echo ║               ✗ CÓ LỖI XẢY RA                              ║
    echo ╚════════════════════════════════════════════════════════════╝
    echo.
    echo Vui lòng kiểm tra lại kết nối mạng và Python version
    echo.
)

pause
