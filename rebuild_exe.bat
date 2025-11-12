@echo off
cls
echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║          COUNTPY-COUNTER - REBUILD EXE (QUICK)             ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo Rebuilding with FIXED spec file...
echo.

:: Clean
echo [1/3] Cleaning...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

:: Build
echo.
echo [2/3] Building EXE (may take 5-10 min)...
pyinstaller CountPy-Counter.spec --clean --noconfirm

if %errorlevel% neq 0 (
    echo.
    echo ✗ BUILD FAILED
    pause
    exit /b 1
)

:: Copy files
echo.
echo [3/3] Copying files...
copy yolov8x.pt "dist\CountPy-Counter\" >nul 2>&1
copy yolov8l.pt "dist\CountPy-Counter\" >nul 2>&1
copy README.md "dist\CountPy-Counter\" >nul 2>&1
copy QUICK_START.txt "dist\CountPy-Counter\" >nul 2>&1

if not exist "dist\CountPy-Counter\models" mkdir "dist\CountPy-Counter\models"
if not exist "dist\CountPy-Counter\history" mkdir "dist\CountPy-Counter\history"
if not exist "dist\CountPy-Counter\data" mkdir "dist\CountPy-Counter\data"

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║               ✓ BUILD SUCCESS!                             ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo Output: dist\CountPy-Counter\
echo.
echo Test: cd dist\CountPy-Counter ^&^& .\CountPy-Counter.exe
echo.
pause
