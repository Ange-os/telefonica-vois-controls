@echo off
REM Desbloquea scripts locales para Cursor/PowerShell y levanta el demo
powershell -NoProfile -ExecutionPolicy Bypass -Command "Set-ExecutionPolicy -Scope CurrentUser RemoteSigned -Force"
cd /d "%~dp0.."
if not exist ".env" copy ".env.example" ".env"
docker compose up --build -d
echo.
echo Esperando backend...
timeout /t 15 /nobreak >nul
curl -s http://localhost:8000/health
echo.
curl -s -X POST http://localhost:8000/auth/login -H "Content-Type: application/json" -d "{\"nro_socio\":\"1001\",\"password\":\"demo1234\"}"
echo.
echo Listo. Frontend: http://localhost:5173  API: http://localhost:8000/docs
pause
