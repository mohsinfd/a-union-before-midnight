@echo off
setlocal
set "MODROOT=%~dp0"

echo.
echo ============================================================
echo  A Union Before Midnight - Validate, Build, and Deploy
echo ============================================================
echo.

python "%MODROOT%tools\apply_v33_force_safety.py"
if errorlevel 1 goto :failed

python "%MODROOT%tools\apply_v31_balance.py"
if errorlevel 1 goto :failed

python "%MODROOT%tools\apply_v341_research_budget.py"
if errorlevel 1 goto :failed

python "%MODROOT%tools\apply_v33_construction_caps.py"
if errorlevel 1 goto :failed

python "%MODROOT%tools\apply_india_unit_names.py"
if errorlevel 1 goto :failed

python "%MODROOT%tools\apply_india_province_overrides.py"
if errorlevel 1 goto :failed

python "%MODROOT%tools\generate_india_visuals.py"
if errorlevel 1 goto :failed

python "%MODROOT%tools\build_province_registry.py"
if errorlevel 1 goto :failed

python "%MODROOT%tools\audit_event_decisions.py"
if errorlevel 1 goto :failed

python "%MODROOT%tools\validate_v3.py"
if errorlevel 1 goto :failed

python "%MODROOT%tools\analyze_balance.py"
if errorlevel 1 goto :failed

python "%MODROOT%tools\analyze_economy.py"
if errorlevel 1 goto :failed

python "%MODROOT%tools\analyze_research_budget.py"
if errorlevel 1 goto :failed

python "%MODROOT%tools\analyze_force_plan.py"
if errorlevel 1 goto :failed

python "%MODROOT%tools\analyze_construction_caps.py"
if errorlevel 1 goto :failed

python "%MODROOT%tools\simulate_prewar_v3.py"
if errorlevel 1 goto :failed

powershell -NoProfile -ExecutionPolicy Bypass -File "%MODROOT%tools\deploy_v3.ps1" -SkipValidation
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
