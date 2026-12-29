@echo off
setlocal
set "GAME=%~1"
if not defined GAME set /p "GAME=Paste the full path to the KCD2 game folder: "
if not defined GAME exit /b 1
set "GAME=%GAME:"=%"
where py >nul 2>nul
if errorlevel 1 (
  python "%~dp0build.py" "%GAME%"
) else (
  py -3 "%~dp0build.py" "%GAME%"
)
set "RESULT=%ERRORLEVEL%"
if not "%RESULT%"=="0" echo Build stopped. See the message above.
pause
exit /b %RESULT%
