@echo off
cls
echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║          COUNTPY-COUNTER - ULTRA MODE (DEFAULT)            ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo Detection: Ultra Engine (Ensemble + TTA)
echo   ✓ Maximum accuracy for ALL chair types
echo   ✓ Multi-model ensemble
echo   ✓ Test Time Augmentation
echo   ✓ Ultra-low threshold for chairs (0.15)
echo.
echo NOTE: Use run_enhanced.bat for faster mode
echo.

:: Default to Ultra engine
if not defined COUNTPY_ULTRA set COUNTPY_ULTRA=1

python src\main.py

pause
