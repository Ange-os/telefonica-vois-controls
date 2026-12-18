@echo off
echo Aplicando ExecutionPolicy RemoteSigned (CurrentUser)...
reg import "%~dp0fix-powershell-policy.reg"
echo Listo. Cerra y reabri Cursor, luego ejecuta scripts\dev-up.bat
pause
