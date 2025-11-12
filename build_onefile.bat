@echo off
cls
echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║       COUNTPY-COUNTER - BUILD ONEFILE EXE (FIXED)          ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo Build type: ONEFILE (All-in-one EXE + External Models)
echo Output: dist\CountPy-Counter.exe + models
echo.
pause

:: Clean
echo.
echo [1/4] Cleaning...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
echo   ✓ Cleaned

:: Build ONEFILE (collect_all is in spec file now!)
echo.
echo [2/4] Building ONEFILE EXE... (may take 10-15 min)
echo   Spec file has collect_all('customtkinter') built-in
echo.
pyinstaller CountPy-Counter-onefile.spec --clean --noconfirm

if %errorlevel% neq 0 (
    echo.
    echo ✗ BUILD FAILED!
    pause
    exit /b 1
)

:: Copy models and create structure
echo.
echo [3/4] Setting up external files...
copy yolov8x.pt dist\ >nul 2>&1
copy yolov8l.pt dist\ >nul 2>&1
copy README.md dist\ >nul 2>&1
copy QUICK_START.txt dist\ >nul 2>&1

if not exist dist\models mkdir dist\models
if not exist dist\history mkdir dist\history
if not exist dist\data mkdir dist\data

echo   ✓ Files copied

:: Create run script for users
echo.
echo [4/4] Creating launcher...
(
echo @echo off
echo cls
echo echo Starting CountPy-Counter...
echo echo.
echo CountPy-Counter.exe
echo pause
) > dist\RUN.bat

echo   ✓ Launcher created

:: Done
echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║               ✓ BUILD SUCCESSFUL!                          ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo Output: dist\
echo.
echo Structure:
echo   dist\
echo   ├── CountPy-Counter.exe    (~800MB - All-in-one!)
echo   ├── yolov8x.pt             (131MB)
echo   ├── yolov8l.pt             (84MB)
echo   ├── RUN.bat                (Quick launcher)
echo   ├── models\, history\, data\
echo   ├── README.md
echo   └── QUICK_START.txt
echo.
echo Total: ~1GB (compressed: ~400-500MB in ZIP)
echo.
echo To test:
echo   cd dist
echo   .\CountPy-Counter.exe
echo.
echo NOTE: First run may take 10-20s to extract files!
echo.
pause
