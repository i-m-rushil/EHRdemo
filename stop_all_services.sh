#!/bin/bash

echo "========================================"
echo "Stopping All Healthcare EHR Services"
echo "========================================"

# Stop services using PID files
services=("login_service" "fhir_service" "hl7_service" "ehr_service" "frontend")

for service in "${services[@]}"; do
    pid_file="logs/${service}.pid"
    if [ -f "$pid_file" ]; then
        pid=$(cat "$pid_file")
        if kill -0 "$pid" 2>/dev/null; then
            echo "Stopping $service (PID: $pid)..."
            kill "$pid"
            rm "$pid_file"
        else
            echo "$service already stopped"
            rm "$pid_file"
        fi
    else
        echo "$service PID file not found"
    fi
done

# Kill any remaining Python processes running our services
echo ""
echo "Cleaning up remaining processes..."
pkill -f "python app.py" 2>/dev/null || true
pkill -f "npm start" 2>/dev/null || true

echo ""
echo "All services stopped successfully!"
echo "========================================"
