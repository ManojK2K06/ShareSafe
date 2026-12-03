@echo off
set "SHARESAFE_EXE=%~dp0WindowsApp\bin\ShareSafe.Windows.exe"
if exist "%~dp0WindowsApp\bin\ShareSafe.Windows.Pending.exe" (
  copy /Y "%~dp0WindowsApp\bin\ShareSafe.Windows.Pending.exe" "%SHARESAFE_EXE%" >nul 2>&1
  if errorlevel 1 (
    echo ShareSafe is still running. Quit it from the tray menu, then open this launcher again to apply the update.
    pause
    exit /b 1
  )
  if exist "%~dp0WindowsApp\bin\ShareSafe.Windows.Pending.exe.config" copy /Y "%~dp0WindowsApp\bin\ShareSafe.Windows.Pending.exe.config" "%SHARESAFE_EXE%.config" >nul
  del "%~dp0WindowsApp\bin\ShareSafe.Windows.Pending.exe"
  if exist "%~dp0WindowsApp\bin\ShareSafe.Windows.Pending.exe.config" del "%~dp0WindowsApp\bin\ShareSafe.Windows.Pending.exe.config"
)
if not exist "%SHARESAFE_EXE%" (
  powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\build-windows.ps1"
  if errorlevel 1 (
    echo ShareSafe could not be built. Check the setup error above and open this launcher again.
    pause
    exit /b 1
  )
)
start "" "%SHARESAFE_EXE%" %*
