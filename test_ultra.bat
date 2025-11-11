@echo off
cls
echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║          COUNTPY - ULTRA DETECTION ENGINE TEST             ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo This will test the MOST POWERFUL detection configuration:
echo   • Ensemble of multiple YOLO models
echo   • Test Time Augmentation (TTA)
echo   • Ultra-low threshold for chairs (0.15)
echo   • Advanced preprocessing
echo.
echo NOTE: First run will download large models (~90MB)
echo       This may take 5-10 minutes depending on connection
echo.
pause

python test_ultra.py

echo.
echo ════════════════════════════════════════════════════════════
echo Test completed! Check ultra_test_*.jpg for visual results
echo ════════════════════════════════════════════════════════════
echo.
pause
