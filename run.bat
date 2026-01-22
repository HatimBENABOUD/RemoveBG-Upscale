@echo off
echo Starting Image Upscaler and Background Remover...
echo.
call .venv\Scripts\activate.bat
echo Installing dependencies...
pip install -r requirements.txt
echo.
python main.py
pause
