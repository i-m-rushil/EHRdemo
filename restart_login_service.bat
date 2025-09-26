@echo off
echo Restarting Login Service...

echo Stopping existing login service processes...
taskkill /F /IM python.exe /FI "WINDOWTITLE eq Login Service" >nul 2>&1

echo Starting Login Microservice (Port 5001)...
cd back-end\login_micro_service
start "Login Service" cmd /k "python app.py"
cd ..\..

echo Login service restarted successfully!
echo Check the new command window for the service status.
pause
