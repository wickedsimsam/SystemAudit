@echo off
echo Starting Windows System Audit and Repair (Command Line)...
echo This will perform a full audit and attempt to repair all issues found.
echo.
pause
python main.py --audit --repair --verbose
pause
