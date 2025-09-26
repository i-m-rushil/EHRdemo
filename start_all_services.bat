@echo off
echo Starting Healthcare EHR System...
echo.

echo Starting Database Initialization Service...
start "Database Init" cmd /k "cd back-end\database_init_microservice && pip install -r requirements.txt && python app.py"

echo Starting Login Service...
start "Login Service" cmd /k "cd back-end\login_micro_service && pip install -r requirements.txt && python app.py"

echo Starting Patient Management Service...
start "Patient Management" cmd /k "cd back-end\patient_management_microservice && pip install -r requirements.txt && python app.py"

echo Starting Patient Portal Service...
start "Patient Portal" cmd /k "cd back-end\patient_portal_microservice && pip install -r requirements.txt && python app.py"

echo Starting FHIR Service...
start "FHIR Service" cmd /k "cd back-end\fhir_micro_service && pip install -r requirements.txt && python app.py"

echo Starting HL7 Service...
start "HL7 Service" cmd /k "cd back-end\hl7_micro_service && pip install -r requirements.txt && python app.py"

echo Starting EHR Integration Service...
start "EHR Integration" cmd /k "cd back-end\ehr_integration_micro_service && pip install -r requirements.txt && python app.py"

echo.
echo Waiting 10 seconds for services to start...
timeout /t 10 /nobreak > nul

echo Starting Frontend...
start "Frontend" cmd /k "cd front-end && npm install && npm start"

echo.
echo All services started!
echo.
echo Service URLs:
echo - Frontend: http://localhost:3000
echo - Database Init: http://localhost:5009
echo - Login Service: http://localhost:5001
echo - Patient Management: http://localhost:5010
echo - Patient Portal: http://localhost:5011
echo - FHIR Service: http://localhost:5006
echo - HL7 Service: http://localhost:5007
echo - EHR Integration: http://localhost:5008
echo.
echo Demo Credentials:
echo - Doctor: dr_smith / doc123
echo - Patient: patient1 / pat123
echo.
pause