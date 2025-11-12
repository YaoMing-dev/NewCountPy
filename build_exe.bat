@echo off
cls
echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║          COUNTPY-COUNTER - BUILD EXE v2.0                  ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo Build type: EXE + External Data Folder
echo Target: dist/CountPy-Counter/
echo.
pause

:: Step 1: Install PyInstaller if not installed
echo.
echo [1/6] Checking PyInstaller...
pip show pyinstaller >nul 2>&1
if %errorlevel% neq 0 (
    echo   ⬇ Installing PyInstaller...
    pip install pyinstaller>=6.0.0
) else (
    echo   ✓ PyInstaller already installed
)

:: Step 2: Clean previous builds
echo.
echo [2/6] Cleaning previous builds...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
echo   ✓ Cleaned

:: Step 3: Run PyInstaller
echo.
echo [3/6] Building EXE with PyInstaller...
echo   This may take 5-10 minutes...
echo.
pyinstaller CountPy-Counter.spec --clean --noconfirm

if %errorlevel% neq 0 (
    echo.
    echo ╔════════════════════════════════════════════════════════════╗
    echo ║                   ✗ BUILD FAILED                           ║
    echo ╚════════════════════════════════════════════════════════════╝
    pause
    exit /b 1
)

:: Step 4: Copy model files
echo.
echo [4/6] Copying model files...
if not exist "dist\CountPy-Counter\models" mkdir "dist\CountPy-Counter\models"
copy yolov8x.pt "dist\CountPy-Counter\" >nul 2>&1
copy yolov8l.pt "dist\CountPy-Counter\" >nul 2>&1
echo   ✓ Models copied

:: Step 5: Create empty folders
echo.
echo [5/6] Creating data folders...
if not exist "dist\CountPy-Counter\history" mkdir "dist\CountPy-Counter\history"
if not exist "dist\CountPy-Counter\data" mkdir "dist\CountPy-Counter\data"
echo   ✓ Folders created

:: Step 6: Copy documentation
echo.
echo [6/6] Copying documentation...
copy README.md "dist\CountPy-Counter\README.md" >nul 2>&1
copy QUICK_START.txt "dist\CountPy-Counter\QUICK_START.txt" >nul 2>&1
echo   ✓ Documentation copied

:: Done
echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║               ✓ BUILD SUCCESSFUL!                          ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo Output: dist\CountPy-Counter\
echo.
echo Structure:
echo   CountPy-Counter\
echo   ├── CountPy-Counter.exe    (Main executable)
echo   ├── yolov8x.pt             (Model 1)
echo   ├── yolov8l.pt             (Model 2)
echo   ├── _internal\             (Dependencies)
echo   ├── models\                (Empty - for cache)
echo   ├── history\               (Empty - for saved images)
echo   ├── data\                  (Empty - for database)
echo   └── README.md              (Documentation)
echo.
echo Total size: ~600-700 MB
echo.
echo To test: cd dist\CountPy-Counter ^&^& CountPy-Counter.exe
echo.
pause
