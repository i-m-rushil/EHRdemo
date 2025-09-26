@echo off
echo ========================================
echo Healthcare Interoperability EHR System
echo Quick Start Script
echo ========================================

echo.
echo [1/6] Installing Python dependencies...

echo Installing Login Service dependencies...
cd back-end\login_micro_service
pip install -r requirements.txt >nul 2>&1
cd ..\..

echo Installing FHIR Service dependencies...
cd back-end\fhir_micro_service
pip install -r requirements.txt >nul 2>&1
cd ..\..

echo Installing HL7 Service dependencies...
cd back-end\hl7_micro_service
pip install -r requirements.txt >nul 2>&1
cd ..\..

echo Installing EHR Integration Service dependencies...
cd back-end\ehr_integration_micro_service
pip install -r requirements.txt >nul 2>&1
cd ..\..

echo.
echo [2/6] Installing Node.js dependencies...
cd front-end
if not exist node_modules (
    echo Installing React dependencies...
    npm install >nul 2>&1
) else (
    echo Dependencies already installed.
)
cd ..

echo.
echo [3/6] Starting Login Microservice (Port 5001)...
cd back-end\login_micro_service
start "Login Service" cmd /k "python app.py"
cd ..\..

echo [4/6] Starting FHIR Microservice (Port 5006)...
cd back-end\fhir_micro_service
start "FHIR Service" cmd /k "python app.py"
cd ..\..

echo [5/6] Starting HL7 Microservice (Port 5007)...
cd back-end\hl7_micro_service
start "HL7 Service" cmd /k "python app.py"
cd ..\..

echo [6/6] Starting EHR Integration Microservice (Port 5008)...
cd back-end\ehr_integration_micro_service
start "EHR Integration Service" cmd /k "python app.py"
cd ..\..

echo.
echo ========================================
echo All microservices are starting...
echo ========================================
echo.
echo Starting Frontend in 5 seconds...
timeout /t 5 /nobreak >nul

echo Starting React Frontend (Port 3000)...
cd front-end
start "Frontend" cmd /k "npm start"
cd ..

echo.
echo ========================================
echo 🎉 Healthcare EHR System is Starting!
echo ========================================
echo.
echo Service URLs:
echo - Frontend:        http://localhost:3000
echo - Login Service:   http://localhost:5001
echo - FHIR Service:    http://localhost:5006
echo - HL7 Service:     http://localhost:5007
echo - EHR Integration: http://localhost:5008
echo.
echo Demo Credentials:
echo - Doctor:    doctor1 / doc123
echo - Patient:   patient1 / pat123
echo - Supervisor: supervisor1 / sup123
echo.
echo Press any key to open the application in your browser...
pause >nul

start http://localhost:3000

echo.
echo The application will open in your browser shortly.
echo All services are running in separate command windows.
echo Close those windows to stop the services.
echo.
pause
