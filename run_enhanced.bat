@echo off
echo ========================================
echo CountPy-Counter - ENHANCED MODE
echo ========================================
echo.
echo Using: Enhanced Detection (YOLOv8s)
echo   • Faster, lighter
echo   • Good accuracy
echo   • Recommended for real-time camera
echo.

:: Disable Ultra engine
set COUNTPY_ULTRA=0

python src\main.py

pause
