$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$PythonExe = "C:\Users\HP\AppData\Local\Python\pythoncore-3.14-64\python.exe"
$NodeDir = "C:\Users\HP\GOAT\.tools\node-v24.20.0-win-x64"

if (Test-Path $NodeDir) {
    $env:PATH = "$NodeDir;" + $env:PATH
}

Write-Host "Starting StudyTrack FastAPI Backend on http://127.0.0.1:8000 ..." -ForegroundColor Cyan
$backend = Start-Process -FilePath $PythonExe -ArgumentList "-m uvicorn app.main:app --host 127.0.0.1 --port 8000" -WorkingDirectory (Join-Path $Root "backend") -PassThru

Write-Host "Starting StudyTrack React Frontend on http://localhost:5173 ..." -ForegroundColor Green
$frontend = Start-Process -FilePath "npm.cmd" -ArgumentList "run dev" -WorkingDirectory (Join-Path $Root "frontend") -PassThru

Write-Host "Both servers launched! Open http://localhost:5173 in your browser." -ForegroundColor Yellow
Write-Host "Press Ctrl+C or close those windows to stop."
