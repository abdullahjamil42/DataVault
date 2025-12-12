# Activate venv and run the API server

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Starting Dataset Assistant API" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"

# Check if activation worked
Write-Host "Using Python: " -NoNewline
python -c "import sys; print(sys.executable)"
Write-Host ""

# Run the API server
Write-Host "Starting uvicorn server..." -ForegroundColor Green
Write-Host "API will be available at http://localhost:8000/docs" -ForegroundColor Green
Write-Host ""

uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
