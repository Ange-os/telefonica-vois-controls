@echo off
setlocal EnableExtensions
cd /d "%~dp0.."

if not exist ".env" copy ".env.example" ".env" >nul

echo === Docker compose up --build -d ===
docker compose up --build -d
if errorlevel 1 (
  echo DOCKER_COMPOSE_FAILED
  exit /b 1
)

echo.
echo === Wait for /health ===
set /a tries=0
:wait_loop
set /a tries+=1
curl -s -o "%TEMP%\telefonica_health.json" -w "%%{http_code}" http://localhost:8000/health > "%TEMP%\telefonica_health_code.txt" 2>NUL
set /p code=<"%TEMP%\telefonica_health_code.txt"
if "%code%"=="200" goto healthy
if %tries% GEQ 60 (
  echo HEALTH_TIMEOUT
  docker compose ps
  docker compose logs backend --tail 80
  exit /b 1
)
echo waiting... try %tries% http=%code%
timeout /t 3 /nobreak >NUL
goto wait_loop

:healthy
echo HEALTH_OK

echo.
echo === Smoke via container ===
docker compose --profile smoke run --rm smoke
if errorlevel 1 (
  echo SMOKE_FAILED
  exit /b 1
)

echo.
echo === DONE ===
echo Frontend: http://localhost:5173
echo API docs: http://localhost:8000/docs
endlocal
