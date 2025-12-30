# setup.ps1 - Corrected version
Write-Host "Setting up YouTube API Wrapper on Windows..." -ForegroundColor Green
Write-Host ""

# Check if Python is installed
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
}
catch {
    Write-Host "Python is not installed or not in PATH!" -ForegroundColor Red
    Write-Host "Please install Python from: https://www.python.org/downloads/" -ForegroundColor Yellow
    Write-Host "Make sure to check 'Add Python to PATH' during installation" -ForegroundColor Yellow
    pause
    exit
}

# Install dependencies
Write-Host "`nInstalling dependencies..." -ForegroundColor Cyan
try {
    python -m pip install --upgrade pip
    python -m pip install -r requirements.txt
    Write-Host "✓ Dependencies installed successfully!" -ForegroundColor Green
}
catch {
    Write-Host "Failed to install dependencies. Error: $_" -ForegroundColor Red
    Write-Host "Trying alternative method..." -ForegroundColor Yellow
    py -m pip install --upgrade pip
    py -m pip install -r requirements.txt
}

Write-Host ""
Write-Host "=" * 50 -ForegroundColor Cyan
Write-Host "Setup complete! 🎉" -ForegroundColor Green
Write-Host ""
Write-Host "To run the server:" -ForegroundColor White
Write-Host "  python main.py --server --debug" -ForegroundColor Yellow
Write-Host ""
Write-Host "To test the API:" -ForegroundColor White
Write-Host "  python test_api.py" -ForegroundColor Yellow
Write-Host ""
Write-Host "API Documentation:" -ForegroundColor White
Write-Host "  http://localhost:8000/docs" -ForegroundColor Yellow
Write-Host "=" * 50 -ForegroundColor Cyan
pause