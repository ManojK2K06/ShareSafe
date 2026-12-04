@echo off
setlocal
pushd "%~dp0" || exit /b 1
if not exist "tests\tmp\" mkdir "tests\tmp"
set "REPORT=tests\tmp\sandbox-live-%RANDOM%-%RANDOM%.log"
call :test >"%REPORT%" 2>&1
set "RESULT=%ERRORLEVEL%"
type "%REPORT%"
echo.
echo Report: "%CD%\%REPORT%"
if /i not "%~1"=="/quiet" pause
popd
exit /b %RESULT%

:test
echo Checking access to the local Docker engine...
docker --host npipe:////./pipe/docker_engine info --format "{{.OSType}}" || exit /b 1
if not exist ".venv\Scripts\python.exe" (
    echo ShareSafe's Python environment is missing. Run scripts\build-windows.ps1 first.
    exit /b 1
)
docker --host npipe:////./pipe/docker_engine image inspect sharesafe-agent:local >nul 2>&1
if errorlevel 1 (
    echo Building the ShareSafe sandbox image...
    powershell -NoProfile -ExecutionPolicy Bypass -File "scripts\build-sandbox.ps1" || exit /b 1
)
echo Running live isolation and workload checks...
set "SHARESAFE_DOCKER_TEST=1"
".venv\Scripts\python.exe" "tests\docker_isolation.py"
exit /b %ERRORLEVEL%
