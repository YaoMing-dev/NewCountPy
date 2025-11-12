@echo off
cls
echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║       CREATE RELEASE ZIP FOR DISTRIBUTION                  ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

:: Check if dist exists
if not exist dist\CountPy-Counter.exe (
    echo ERROR: dist\CountPy-Counter.exe not found!
    echo Please run build_onefile.bat first.
    pause
    exit /b 1
)

:: Get version
set VERSION=v2.0

:: Create release filename
set ZIPNAME=CountPy-Counter-%VERSION%-Release.zip

echo Creating release package...
echo.
echo Source: dist\
echo Output: %ZIPNAME%
echo.

:: Clean old release
if exist %ZIPNAME% del %ZIPNAME%

:: Create ZIP using tar (built-in Windows 10+)
echo Compressing files...
cd dist
tar -a -c -f ..\%ZIPNAME% *
cd ..

if %errorlevel% neq 0 (
    echo.
    echo ERROR: Failed to create ZIP
    echo.
    echo Try manually:
    echo 1. Right-click dist folder
    echo 2. Send to ^> Compressed (zipped) folder
    pause
    exit /b 1
)

:: Get file size
for %%A in (%ZIPNAME%) do set SIZE=%%~zA

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║               ✓ RELEASE CREATED!                           ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo File: %ZIPNAME%
echo Size: %SIZE% bytes
echo.
echo Next steps:
echo 1. Test: Extract ZIP and run CountPy-Counter.exe
echo 2. Share: Upload to Google Drive / Send via email
echo.
echo User instructions:
echo 1. Giải nén ZIP
echo 2. Double-click CountPy-Counter.exe
echo 3. Đợi 10-20s lần đầu
echo 4. Done!
echo.
pause
