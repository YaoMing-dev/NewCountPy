@echo off
cls
echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║       COUNTPY-COUNTER - ULTIMATE MODE v4.0 (BEST)         ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo Detection: Ultimate Hybrid Engine (AI + Classical CV)
echo   ✓ MAXIMUM accuracy for ALL chair types and angles
echo   ✓ Multi-scale tiling (2x2, 3x3, 4x4 grids)
echo   ✓ Resolution pyramid (1x, 1.5x, 2x, 3x)
echo   ✓ Classical CV row detection (Hough lines)
echo   ✓ Smart fusion with weighted voting
echo   ✓ Ultra-low threshold for chairs (0.12)
echo.
echo NOTE: This is the BEST mode for dense, high-angle chairs
echo       Use run_ultra.bat for faster mode with 95%% accuracy
echo       Use run_enhanced.bat for real-time camera
echo.

:: Set engine mode to ultimate
set COUNTPY_ENGINE=ultimate

python src\main.py

pause
