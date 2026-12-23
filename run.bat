@echo off
cd /d "%~dp0"
py src\main.py
if %errorlevel% neq 0 pause
