@echo off
REM Startar TCL Root Helper. Kräver Python 3 med tkinter (python.org).
setlocal
cd /d "%~dp0"

where py >nul 2>&1
if %errorlevel%==0 (
    py -3 app.py
    goto :eof
)

where python >nul 2>&1
if %errorlevel%==0 (
    python app.py
    goto :eof
)

echo Python hittades inte. Installera fran https://www.python.org/downloads/
echo (kryssa i "Add python.exe to PATH" och tkinter).
pause
