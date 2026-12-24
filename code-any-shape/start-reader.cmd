@echo off
cd /d "%~dp0"
where pythonw >nul 2>nul
if errorlevel 1 (
  python "%~dp0serve.py" --open
) else (
  start "" /b pythonw "%~dp0serve.py" --open
)
