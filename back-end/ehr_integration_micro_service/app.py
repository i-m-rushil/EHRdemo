from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import uuid
from datetime import datetime
import logging
import base64

app = Flask(__name__)
CORS(app)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EHRIntegrationManager:
    def __init__(self):
        self.ehr_systems = {
            'epic': {
                'name': 'Epic MyChart',
                'base_url': 'https://api.epic.com',
                'oauth_endpoint': '/oauth2/authorize',
                'token_endpoint': '/oauth2/token',
                'api_version': 'v1',
                'supported_resources': ['Patient', 'Observation', 'DiagnosticReport', 'Medication']
            },
            'cerner': {
                'name': 'Cerner HealtheLife',
                'base_url': 'https://fhir.cerner.com',
                'oauth_endpoint': '/oauth2/authorize',
                'token_endpoint': '/oauth2/token',
                'api_version': 'R4',
                'supported_resources': ['Patient', 'Observation', 'DiagnosticReport', 'Medication']
            },
            'allscripts': {
                'name': 'Allscripts FollowMyHealth',
                'base_url': 'https://api.allscripts.com',
                'oauth_endpoint': '/oauth2/authorize',
                'token_endpoint': '/oauth2/token',
                'api_version': 'v1',
                'supported_resources': ['Patient', 'Observation', 'DiagnosticReport']
            }
        }
        
        self.active_connections = {}
        self.sync_logs = []

    def authenticate_ehr_system(self, ehr_type, credentials):
        """Authenticate with EHR system using OAuth2"""
        logger.info(f"[EHR] Authenticating with {ehr_type.upper()}")
        
        if ehr_type not in self.ehr_systems:
            raise ValueError(f"Unsupported EHR system: {ehr_type}")
        
        ehr_config = self.ehr_systems[ehr_type]
        
        # Simulate OAuth2 flow
        auth_code = self._simulate_oauth2_flow(ehr_type, credentials)
        access_token = self._exchange_code_for_token(ehr_type, auth_code)
        
        connection = {
            'ehr_type': ehr_type,
            'system_name': ehr_config['name'],
            'access_token': access_token,
            'token_type': 'Bearer',
            'expires_in': 3600,
            'connected_at': datetime.now().isoformat(),
            'status': 'active'
        }
        
        self.active_connections[ehr_type] = connection
        
        logger.info(f"[EHR] Successfully authenticated with {ehr_type.upper()}")
        return connection

    def _simulate_oauth2_flow(self, ehr_type, credentials):
        """Simulate OAuth2 authorization flow"""
        logger.info(f"[EHR] Simulating OAuth2 flow for {ehr_type}")
        
        # In real implementation, this would redirect to EHR's OAuth endpoint
        # For demo, we'll simulate successful authentication
        auth_code = f"auth_code_{ehr_type}_{uuid.uuid4().hex[:8]}"
        
        return auth_code

    def _exchange_code_for_token(self, ehr_type, auth_code):
        """Exchange authorization code for access token"""
        logger.info(f"[EHR] Exchanging auth code for access token: {ehr_type}")
        
        # In real implementation, this would make HTTP request to token endpoint
        # For demo, we'll generate a mock token
        token_data = {
            'ehr_type': ehr_type,
            'timestamp': datetime.now().isoformat(),
            'code': auth_code
        }
        
        token_string = json.dumps(token_data)
        access_token = base64.b64encode(token_string.encode()).decode()
        
        return access_token

    def sync_patient_data(self, ehr_type, patient_id):
        """Sync patient data from EHR system"""
        logger.info(f"[EHR] Syncing patient data from {ehr_type}: {patient_id}")
        
        if ehr_type not in self.active_connections:
            raise ValueError(f"No active connection to {ehr_type}")
        
        connection = self.active_connections[ehr_type]
        
        # Simulate API call to EHR system
        patient_data = self._simulate_patient_fetch(ehr_type, patient_id)
        
        sync_log = {
            'sync_id': str(uuid.uuid4()),
            'ehr_type': ehr_type,
            'patient_id': patient_id,
            'sync_type': 'patient_data',
            'status': 'success',
            'timestamp': datetime.now().isoformat(),
            'data_synced': patient_data
        }
        
        self.sync_logs.append(sync_log)
        
        logger.info(f"[EHR] Patient data synced successfully from {ehr_type}")
        return sync_log

    def _simulate_patient_fetch(self, ehr_type, patient_id):
        """Simulate fetching patient data from EHR"""
        logger.info(f"[EHR] Simulating patient fetch from {ehr_type}")
        
        # Mock patient data based on EHR type
        mock_patients = {
            'epic': {
                'patient_id': patient_id,
                'name': 'John Smith',
                'dob': '1985-06-15',
                'gender': 'Male',
                'mrn': 'EPIC123456',
                'last_visit': '2024-01-15',
                'diagnoses': ['Hypertension', 'Diabetes Type 2'],
                'medications': ['Lisinopril 10mg', 'Metformin 500mg'],
                'vital_signs': {
                    'bp': '120/80',
                    'hr': '72',
                    'temp': '98.6°F'
                }
            },
            'cerner': {
                'patient_id': patient_id,
                'name': 'Jane Doe',
                'dob': '1990-03-22',
                'gender': 'Female',
                'mrn': 'CERN789012',
                'last_visit': '2024-01-10',
                'diagnoses': ['Asthma', 'Allergic Rhinitis'],
                'medications': ['Albuterol Inhaler', 'Loratadine 10mg'],
                'vital_signs': {
                    'bp': '110/70',
                    'hr': '68',
                    'temp': '98.4°F'
                }
            },
            'allscripts': {
                'patient_id': patient_id,
                'name': 'Bob Johnson',
                'dob': '1975-12-08',
                'gender': 'Male',
                'mrn': 'ALL345678',
                'last_visit': '2024-01-12',
                'diagnoses': ['Hyperlipidemia', 'GERD'],
                'medications': ['Atorvastatin 20mg', 'Omeprazole 20mg'],
                'vital_signs': {
                    'bp': '125/82',
                    'hr': '75',
                    'temp': '98.7°F'
                }
            }
        }
        
        return mock_patients.get(ehr_type, {})

    def get_connection_status(self):
        """Get status of all EHR connections"""
        logger.info("[EHR] Retrieving connection status")
        
        status = {
            'total_connections': len(self.active_connections),
            'connections': []
        }
        
        for ehr_type, connection in self.active_connections.items():
            ehr_config = self.ehr_systems[ehr_type]
            connection_status = {
                'ehr_type': ehr_type,
                'system_name': ehr_config['name'],
                'status': connection['status'],
                'connected_at': connection['connected_at'],
                'supported_resources': ehr_config['supported_resources']
            }
            status['connections'].append(connection_status)
        
        return status

# Initialize EHR Integration Manager
ehr_manager = EHRIntegrationManager()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "EHR Integration Microservice",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat()
    })

@app.route('/ehr/systems', methods=['GET'])
def get_ehr_systems():
    """Get available EHR systems"""
    logger.info("[EHR] Retrieving available EHR systems")
    
    systems = []
    for ehr_type, config in ehr_manager.ehr_systems.items():
        systems.append({
            'ehr_type': ehr_type,
            'name': config['name'],
            'supported_resources': config['supported_resources'],
            'api_version': config['api_version']
        })
    
    return jsonify({
        "success": True,
        "ehr_systems": systems
    })

@app.route('/ehr/connect/<ehr_type>', methods=['POST'])
def connect_ehr_system(ehr_type):
    """Connect to EHR system"""
    try:
        credentials = request.get_json()
        logger.info(f"[EHR] Connecting to {ehr_type.upper()}")
        
        connection = ehr_manager.authenticate_ehr_system(ehr_type, credentials)
        
        return jsonify({
            "success": True,
            "message": f"Successfully connected to {ehr_type.upper()}",
            "connection": connection
        }), 201
        
    except Exception as e:
        logger.error(f"[EHR] Error connecting to {ehr_type}: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

@app.route('/ehr/connections', methods=['GET'])
def get_connections():
    """Get active EHR connections"""
    logger.info("[EHR] Retrieving active connections")
    
    status = ehr_manager.get_connection_status()
    
    return jsonify({
        "success": True,
        "connection_status": status
    })

@app.route('/ehr/sync/<ehr_type>/patient/<patient_id>', methods=['POST'])
def sync_patient(ehr_type, patient_id):
    """Sync patient data from EHR"""
    try:
        logger.info(f"[EHR] Syncing patient {patient_id} from {ehr_type}")
        
        sync_log = ehr_manager.sync_patient_data(ehr_type, patient_id)
        
        return jsonify({
            "success": True,
            "message": f"Patient data synced successfully from {ehr_type.upper()}",
            "sync_log": sync_log
        })
        
    except Exception as e:
        logger.error(f"[EHR] Error syncing patient: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

@app.route('/ehr/sync-logs', methods=['GET'])
def get_sync_logs():
    """Get synchronization logs"""
    logger.info("[EHR] Retrieving sync logs")
    
    return jsonify({
        "success": True,
        "total_logs": len(ehr_manager.sync_logs),
        "sync_logs": ehr_manager.sync_logs[-10:]  # Return last 10 logs
    })

@app.route('/ehr/demo-connect', methods=['POST'])
def demo_connect_all():
    """Demo: Connect to all EHR systems"""
    logger.info("[EHR] Demo: Connecting to all EHR systems")
    
    try:
        connections = []
        
        for ehr_type in ehr_manager.ehr_systems.keys():
            credentials = {'demo': True}
            connection = ehr_manager.authenticate_ehr_system(ehr_type, credentials)
            connections.append(connection)
        
        return jsonify({
            "success": True,
            "message": "Connected to all EHR systems for demo",
            "connections": connections
        })
        
    except Exception as e:
        logger.error(f"[EHR] Error in demo connect: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

@app.route('/ehr/demo-sync', methods=['POST'])
def demo_sync_all():
    """Demo: Sync data from all connected EHR systems"""
    logger.info("[EHR] Demo: Syncing data from all EHR systems")
    
    try:
        sync_results = []
        
        for ehr_type in ehr_manager.active_connections.keys():
            patient_id = f"DEMO_{ehr_type.upper()}_001"
            sync_log = ehr_manager.sync_patient_data(ehr_type, patient_id)
            sync_results.append(sync_log)
        
        return jsonify({
            "success": True,
            "message": "Data synced from all EHR systems",
            "sync_results": sync_results
        })
        
    except Exception as e:
        logger.error(f"[EHR] Error in demo sync: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

if __name__ == '__main__':
    logger.info("Starting EHR Integration Microservice on port 5008")
    app.run(host='0.0.0.0', port=5008, debug=True)
