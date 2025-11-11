@echo off
echo ========================================
echo CountPy-Counter - ULTRA MODE
echo ========================================
echo.
echo Using: Ultra Detection (Ensemble + TTA)
echo   • Maximum accuracy
echo   • Slower (3-5x)
echo   • Best for batch processing
echo.
echo NOTE: First run downloads large models
echo.

:: Enable Ultra engine
set COUNTPY_ULTRA=1

python src\main.py

pause
