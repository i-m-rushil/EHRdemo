#!/bin/bash

echo "Starting Healthcare EHR System..."
echo

# Function to start a service
start_service() {
    local service_name=$1
    local service_path=$2
    local port=$3
    
    echo "Starting $service_name..."
    cd "$service_path" || exit 1
    
    # Install dependencies if requirements.txt exists
    if [ -f "requirements.txt" ]; then
        pip install -r requirements.txt
    fi
    
    # Start the service in background
    python app.py &
    echo "Started $service_name on port $port"
    
    cd - > /dev/null
}

# Start all microservices
start_service "Database Init" "back-end/database_init_microservice" "5009"
start_service "Login Service" "back-end/login_micro_service" "5001"
start_service "Patient Management" "back-end/patient_management_microservice" "5010"
start_service "Patient Portal" "back-end/patient_portal_microservice" "5011"
start_service "FHIR Service" "back-end/fhir_micro_service" "5006"
start_service "HL7 Service" "back-end/hl7_micro_service" "5007"
start_service "EHR Integration" "back-end/ehr_integration_micro_service" "5008"

echo
echo "Waiting 10 seconds for services to start..."
sleep 10

echo "Starting Frontend..."
cd front-end || exit 1
npm install
npm start &
cd - > /dev/null

echo
echo "All services started!"
echo
echo "Service URLs:"
echo "- Frontend: http://localhost:3000"
echo "- Database Init: http://localhost:5009"
echo "- Login Service: http://localhost:5001"
echo "- Patient Management: http://localhost:5010"
echo "- Patient Portal: http://localhost:5011"
echo "- FHIR Service: http://localhost:5006"
echo "- HL7 Service: http://localhost:5007"
echo "- EHR Integration: http://localhost:5008"
echo
echo "Demo Credentials:"
echo "- Doctor: dr_smith / doc123"
echo "- Patient: patient1 / pat123"
echo
echo "Press Ctrl+C to stop all services"
echo

# Wait for user to stop
wait