@echo off
REM Activate venv and run the API server

echo ========================================
echo Starting Dataset Assistant API
echo ========================================
echo.

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Check if activation worked
python -c "import sys; print('Using Python:', sys.executable)"
echo.

REM Run the API server
echo Starting uvicorn server...
echo API will be available at http://localhost:8000/docs
echo.
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
