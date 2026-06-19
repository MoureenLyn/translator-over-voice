@echo off
echo ============================================================
echo  Voice Translator — Setup
echo ============================================================
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not on PATH.
    echo Download from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/4] Creating virtual environment...
python -m venv venv
if errorlevel 1 ( echo Failed to create venv. & pause & exit /b 1 )

echo [2/4] Checking for PyTorch...
venv\Scripts\python -c "import torch; print('  PyTorch', torch.__version__, 'already installed — skipping download.')" 2>nul
if errorlevel 1 (
    echo   Not found. Installing PyTorch (CPU only, ~250 MB^)...
    venv\Scripts\pip install torch --index-url https://download.pytorch.org/whl/cpu
    if errorlevel 1 ( echo Failed to install PyTorch. & pause & exit /b 1 )
) else (
    echo   Skipping PyTorch install.
)

echo [3/4] Installing other dependencies...
venv\Scripts\pip install -r requirements.txt
if errorlevel 1 ( echo Failed to install dependencies. & pause & exit /b 1 )

echo [4/4] Done!
echo.
echo ============================================================
echo  To run the translator:
echo    venv\Scripts\python main.py
echo.
echo  Options:
echo    --model tiny    (fastest, less accurate)
echo    --model small   (default, good balance)
echo    --model medium  (slower, more accurate)
echo    --chunk 5       (seconds per translation chunk)
echo.
echo  Example:
echo    venv\Scripts\python main.py --model small --chunk 5
echo ============================================================
echo.
echo NOTE: The Whisper model (~244 MB for "small") downloads on
echo       FIRST RUN, not during setup.
echo.
pause
