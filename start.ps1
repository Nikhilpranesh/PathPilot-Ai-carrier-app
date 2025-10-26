# PathPilot Startup Script
# Run this script to start the application

Write-Host "Starting PathPilot Career Advisor..." -ForegroundColor Green

# Activate virtual environment
Write-Host "`nActivating virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1

# Check if activation was successful
if ($LASTEXITCODE -eq 0) {
    Write-Host "Virtual environment activated successfully!" -ForegroundColor Green
} else {
    Write-Host "Failed to activate virtual environment. Please check if venv exists." -ForegroundColor Red
    exit 1
}

# Run the application
Write-Host "`nStarting Flask application..." -ForegroundColor Yellow
Write-Host "Application will be available at: http://127.0.0.1:5008" -ForegroundColor Cyan
Write-Host "Press Ctrl+C to stop the server`n" -ForegroundColor Cyan

python run.py
