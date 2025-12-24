@echo off
cd /d "%~dp0"
call venv\Scripts\activate
python visualize_sr4rs.py
pause