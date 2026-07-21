Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "   AI Fraud Investigation Agent Runner   " -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan

# 1. Determine Python command to use
$PythonCmd = "python"
if (Test-Path "backend\venv") {
    Write-Host "[Python] Local virtual environment detected." -ForegroundColor Green
    $PythonCmd = ".\backend\venv\Scripts\python.exe"
} else {
    Write-Host "[Python] Virtual environment not found, using global python." -ForegroundColor Yellow
}

# 2. Let user choose the frontend type
Write-Host "`nChoose your interface:" -ForegroundColor Yellow
Write-Host "1. Streamlit Dashboard (Pure Python - Recommended & Fast)" -ForegroundColor White
Write-Host "2. Next.js Frontend + FastAPI Backend (React + Python API)" -ForegroundColor White
$choice = Read-Host "`nEnter option (1 or 2)"

if ($choice -eq "2") {
    # Verify Node.js dependencies
    if (!(Test-Path "frontend\node_modules")) {
        Write-Host "[Node.js] Installing packages in frontend directory..." -ForegroundColor Yellow
        cd frontend
        npm install
        cd ..
    } else {
        Write-Host "[Node.js] node_modules exists in frontend, proceeding." -ForegroundColor Green
    }

    # Start FastAPI Backend in a new window using the python module directly (fixes missing uvicorn path errors)
    Write-Host "[FastAPI] Starting FastAPI backend on port 8000..." -ForegroundColor Cyan
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "Write-Host 'Starting FastAPI backend...' -ForegroundColor Cyan; cd '$PSScriptRoot'; & '$PythonCmd' -m uvicorn backend.app.main:app --reload --port 8000"

    # Start Next.js frontend in current terminal
    Write-Host "[Next.js] Starting Next.js frontend dev server..." -ForegroundColor Cyan
    cd frontend
    npm run dev
} else {
    # Default to Streamlit Dashboard
    Write-Host "[Streamlit] Checking for streamlit library..." -ForegroundColor Cyan
    
    # Try importing streamlit to check if it's already installed
    & $PythonCmd -c "import streamlit" 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[Streamlit] Requirements not fully installed. Installing now..." -ForegroundColor Yellow
        & $PythonCmd -m pip install -r backend\requirements.txt
    } else {
        Write-Host "[Streamlit] All requirements satisfied." -ForegroundColor Green
    }
    
    Write-Host "[Streamlit] Launching Streamlit web application on port 8501..." -ForegroundColor Green
    & $PythonCmd -m streamlit run streamlit_app.py
}
