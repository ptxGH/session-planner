@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  python planner.py
) else (
  py -3 planner.py
)
if errorlevel 1 pause
