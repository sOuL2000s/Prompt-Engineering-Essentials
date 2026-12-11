@echo off
Title Smart Power and Task Manager Launcher
color 0B
echo ========================================================
echo       Starting Smart Power ^& Task Manager...
echo ========================================================

cd /d "%~dp0" 2>nul
cd /d "D:\72 projects of python\Prompt Engineering Essentials"

python smart_shutdown_manager.py
if errorlevel 1 (
    echo.
    echo [ERROR] Python or required libraries (psutil) not found or failed.
    echo Installing required library 'psutil' automatically...
    pip install psutil
    echo.
    echo Retrying launch...
    python smart_shutdown_manager.py
)

if errorlevel 1 (
    echo.
    echo [ERROR] Could not start the application. Please ensure Python is installed.
    pause
)
