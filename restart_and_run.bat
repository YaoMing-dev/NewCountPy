@echo off
cls
echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║          COUNTPY - RESTART & AUTO-RUN SETUP                ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo Script này sẽ:
echo   1. Tạo Scheduled Task để auto-run sau restart
echo   2. Restart máy tính
echo   3. Tự động chạy CountPy sau khi restart
echo.
echo LƯU Ý: Cần quyền Administrator!
echo.
pause

echo.
echo [1/3] Tạo startup script...

:: Get current directory
set SCRIPT_DIR=%~dp0
set STARTUP_SCRIPT=%SCRIPT_DIR%auto_run.bat

:: Create auto-run script
echo @echo off > "%STARTUP_SCRIPT%"
echo cd /d "%SCRIPT_DIR%" >> "%STARTUP_SCRIPT%"
echo call run.bat >> "%STARTUP_SCRIPT%"

echo ✓ Startup script created: %STARTUP_SCRIPT%

echo.
echo [2/3] Tạo Windows Scheduled Task...

:: Create scheduled task to run on startup
schtasks /create /tn "CountPyAutoRun" /tr "%STARTUP_SCRIPT%" /sc onlogon /rl highest /f >nul 2>&1

if %errorlevel% equ 0 (
    echo ✓ Scheduled Task created successfully
) else (
    echo ✗ Failed to create task. Falling back to Startup folder...

    :: Fallback: Copy to Startup folder
    set STARTUP_FOLDER=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup
    copy "%STARTUP_SCRIPT%" "%STARTUP_FOLDER%\CountPyAutoRun.bat" >nul 2>&1
    echo ✓ Added to Startup folder
)

echo.
echo [3/3] Restart máy tính trong 10 giây...
echo.
echo Nhấn Ctrl+C để hủy
echo.

timeout /t 10

shutdown /r /t 0

exit
