@echo off
cls
echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║     TEST ULTIMATE ENGINE v4.0 - HYBRID AI + CV            ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo Testing Ultimate Detection Engine on sample images...
echo.
echo Priority: High-angle dense chairs (520930511...)
echo Expected: 90+ chairs detected (vs ~100 actual)
echo.
echo This will take 10-15 seconds per image.
echo Please wait...
echo.

python test_ultimate.py

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║                    TEST COMPLETE                           ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo Check the output images:
echo   - ultimate_test_CRITICAL.jpg (the main test)
echo   - ultimate_test_*.jpg (other samples)
echo.

pause
