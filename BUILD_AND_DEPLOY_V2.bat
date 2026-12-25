@echo off
setlocal
set "MODROOT=%~dp0"

echo.
echo ============================================================
echo  India Mod V2 - Validate, Build Manifest, and Deploy
echo ============================================================
echo.

python "%MODROOT%tools\build_province_registry.py"
if errorlevel 1 goto :failed

python "%MODROOT%tools\validate_v2.py"
if errorlevel 1 goto :failed

python "%MODROOT%tools\analyze_balance.py"
if errorlevel 1 goto :failed

powershell -NoProfile -ExecutionPolicy Bypass -File "%MODROOT%tools\deploy_v2.ps1" -SkipValidation
if errorlevel 1 goto :failed

echo.
echo Build and deployment completed successfully.
pause
exit /b 0

:failed
echo.
echo BUILD FAILED. The game folder was not updated with an invalid build.
pause
exit /b 1
