@echo off
echo Starting OpenVoice UI...
echo.

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Run the Gradio UI
python ui\main.py

pause
