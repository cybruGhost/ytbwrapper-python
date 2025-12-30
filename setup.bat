@echo off
echo Setting up YouTube API Wrapper on Windows...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Python is not installed. Please install Python 3.8 or higher.
    echo Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Create necessary directories
echo Creating directories...
if not exist "config" mkdir config
if not exist "core" mkdir core
if not exist "endpoints" mkdir endpoints
if not exist "models" mkdir models
if not exist "utils" mkdir utils
if not exist "database" mkdir database
if not exist "server" mkdir server
if not exist "tests" mkdir tests
if not exist "scripts" mkdir scripts
if not exist "data\cache" mkdir data\cache
if not exist "logs" mkdir logs

REM Create __init__.py files
echo. > config\__init__.py
echo. > core\__init__.py
echo. > endpoints\__init__.py
echo. > models\__init__.py
echo. > utils\__init__.py
echo. > database\__init__.py
echo. > server\__init__.py
echo. > tests\__init__.py
echo. > scripts\__init__.py

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo Failed to install dependencies. Trying with pip3...
    pip3 install -r requirements.txt
    if errorlevel 1 (
        echo Failed to install dependencies.
        pause
        exit /b 1
    )
)

echo.
echo Setup complete!
echo.
echo To run the server:
echo   python main.py --server --debug
echo.
echo To test the API:
echo   curl http://localhost:8000/api/v1/video/dQw4w9WgXcQ
echo.
pause