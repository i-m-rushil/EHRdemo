from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import uuid
from datetime import datetime
import logging

app = Flask(__name__)
CORS(app)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# FHIR R4 Resources Storage (In-memory for demo)
fhir_resources = {
    'patients': [],
    'practitioners': [],
    'observations': []
}

class FHIRResourceManager:
    @staticmethod
    def create_patient(patient_data):
        """Create a FHIR Patient resource"""
        logger.info(f"[FHIR] Creating Patient resource for: {patient_data.get('name', 'Unknown')}")
        
        patient = {
            "resourceType": "Patient",
            "id": str(uuid.uuid4()),
            "identifier": [
                {
                    "use": "official",
                    "type": {
                        "coding": [
                            {
                                "system": "http://terminology.hl7.org/CodeSystem/v2-0203",
                                "code": "MR",
                                "display": "Medical Record Number"
                            }
                        ]
                    },
                    "value": f"MR{datetime.now().strftime('%Y%m%d%H%M%S')}"
                }
            ],
            "active": True,
            "name": [
                {
                    "use": "official",
                    "family": patient_data.get('family', ''),
                    "given": [patient_data.get('given', '')]
                }
            ],
            "telecom": [
                {
                    "system": "phone",
                    "value": patient_data.get('phone', ''),
                    "use": "mobile"
                },
                {
                    "system": "email",
                    "value": patient_data.get('email', ''),
                    "use": "home"
                }
            ],
            "gender": patient_data.get('gender', 'unknown'),
            "birthDate": patient_data.get('birthDate', ''),
            "address": [
                {
                    "use": "home",
                    "line": [patient_data.get('address', '')],
                    "city": patient_data.get('city', ''),
                    "state": patient_data.get('state', ''),
                    "postalCode": patient_data.get('postalCode', ''),
                    "country": "US"
                }
            ],
            "meta": {
                "lastUpdated": datetime.now().isoformat() + "Z",
                "versionId": "1"
            }
        }
        
        fhir_resources['patients'].append(patient)
        logger.info(f"[FHIR] Patient resource created with ID: {patient['id']}")
        return patient

    @staticmethod
    def create_practitioner(practitioner_data):
        """Create a FHIR Practitioner resource"""
        logger.info(f"[FHIR] Creating Practitioner resource for: {practitioner_data.get('name', 'Unknown')}")
        
        practitioner = {
            "resourceType": "Practitioner",
            "id": str(uuid.uuid4()),
            "identifier": [
                {
                    "use": "official",
                    "type": {
                        "coding": [
                            {
                                "system": "http://terminology.hl7.org/CodeSystem/v2-0203",
                                "code": "NPI",
                                "display": "National Provider Identifier"
                            }
                        ]
                    },
                    "value": practitioner_data.get('npi', '')
                }
            ],
            "active": True,
            "name": [
                {
                    "use": "official",
                    "family": practitioner_data.get('family', ''),
                    "given": [practitioner_data.get('given', '')],
                    "prefix": [practitioner_data.get('prefix', 'Dr.')]
                }
            ],
            "telecom": [
                {
                    "system": "phone",
                    "value": practitioner_data.get('phone', ''),
                    "use": "work"
                },
                {
                    "system": "email",
                    "value": practitioner_data.get('email', ''),
                    "use": "work"
                }
            ],
            "gender": practitioner_data.get('gender', 'unknown'),
            "qualification": [
                {
                    "identifier": [
                        {
                            "system": "http://example.org/qualification-ids",
                            "value": practitioner_data.get('license', '')
                        }
                    ],
                    "code": {
                        "coding": [
                            {
                                "system": "http://terminology.hl7.org/CodeSystem/v2-0360",
                                "code": "MD",
                                "display": "Doctor of Medicine"
                            }
                        ]
                    }
                }
            ],
            "meta": {
                "lastUpdated": datetime.now().isoformat() + "Z",
                "versionId": "1"
            }
        }
        
        fhir_resources['practitioners'].append(practitioner)
        logger.info(f"[FHIR] Practitioner resource created with ID: {practitioner['id']}")
        return practitioner

    @staticmethod
    def create_observation(observation_data):
        """Create a FHIR Observation resource"""
        logger.info(f"[FHIR] Creating Observation resource for: {observation_data.get('code', 'Unknown')}")
        
        observation = {
            "resourceType": "Observation",
            "id": str(uuid.uuid4()),
            "status": "final",
            "category": [
                {
                    "coding": [
                        {
                            "system": "http://terminology.hl7.org/CodeSystem/observation-category",
                            "code": observation_data.get('category', 'vital-signs'),
                            "display": observation_data.get('category_display', 'Vital Signs')
                        }
                    ]
                }
            ],
            "code": {
                "coding": [
                    {
                        "system": "http://loinc.org",
                        "code": observation_data.get('loinc_code', ''),
                        "display": observation_data.get('code_display', '')
                    }
                ],
                "text": observation_data.get('code_display', '')
            },
            "subject": {
                "reference": f"Patient/{observation_data.get('patient_id', '')}",
                "display": observation_data.get('patient_name', '')
            },
            "effectiveDateTime": observation_data.get('effectiveDateTime', datetime.now().isoformat() + "Z"),
            "valueQuantity": {
                "value": observation_data.get('value', 0),
                "unit": observation_data.get('unit', ''),
                "system": "http://unitsofmeasure.org",
                "code": observation_data.get('unit_code', '')
            },
            "interpretation": [
                {
                    "coding": [
                        {
                            "system": "http://terminology.hl7.org/CodeSystem/v3-ObservationInterpretation",
                            "code": observation_data.get('interpretation', 'N'),
                            "display": observation_data.get('interpretation_display', 'Normal')
                        }
                    ]
                }
            ],
            "meta": {
                "lastUpdated": datetime.now().isoformat() + "Z",
                "versionId": "1"
            }
        }
        
        fhir_resources['observations'].append(observation)
        logger.info(f"[FHIR] Observation resource created with ID: {observation['id']}")
        return observation

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "FHIR Microservice",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat()
    })

@app.route('/fhir/metadata', methods=['GET'])
def fhir_capability_statement():
    """FHIR Capability Statement"""
    logger.info("[FHIR] Returning Capability Statement")
    
    capability_statement = {
        "resourceType": "CapabilityStatement",
        "id": "fhir-server",
        "version": "4.0.1",
        "name": "Healthcare EHR FHIR Server",
        "status": "active",
        "experimental": False,
        "publisher": "Healthcare EHR System",
        "date": datetime.now().isoformat(),
        "kind": "instance",
        "software": {
            "name": "FHIR Microservice",
            "version": "1.0.0"
        },
        "fhirVersion": "4.0.1",
        "format": ["application/fhir+json"],
        "rest": [
            {
                "mode": "server",
                "resource": [
                    {
                        "type": "Patient",
                        "interaction": [
                            {"code": "read"},
                            {"code": "search-type"}
                        ]
                    },
                    {
                        "type": "Practitioner",
                        "interaction": [
                            {"code": "read"},
                            {"code": "search-type"}
                        ]
                    },
                    {
                        "type": "Observation",
                        "interaction": [
                            {"code": "read"},
                            {"code": "search-type"}
                        ]
                    }
                ]
            }
        ]
    }
    
    return jsonify(capability_statement)

@app.route('/fhir/Patient', methods=['POST'])
def create_patient():
    """Create a new FHIR Patient resource"""
    try:
        patient_data = request.get_json()
        logger.info(f"[FHIR] Creating Patient: {patient_data}")
        
        patient = FHIRResourceManager.create_patient(patient_data)
        
        return jsonify({
            "success": True,
            "message": "Patient created successfully",
            "resource": patient
        }), 201
        
    except Exception as e:
        logger.error(f"[FHIR] Error creating Patient: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

@app.route('/fhir/Patient', methods=['GET'])
def search_patients():
    """Search FHIR Patient resources"""
    logger.info("[FHIR] Searching Patients")
    
    patients = fhir_resources['patients']
    
    return jsonify({
        "resourceType": "Bundle",
        "type": "searchset",
        "total": len(patients),
        "entry": [
            {
                "resource": patient
            } for patient in patients
        ]
    })

@app.route('/fhir/Practitioner', methods=['POST'])
def create_practitioner():
    """Create a new FHIR Practitioner resource"""
    try:
        practitioner_data = request.get_json()
        logger.info(f"[FHIR] Creating Practitioner: {practitioner_data}")
        
        practitioner = FHIRResourceManager.create_practitioner(practitioner_data)
        
        return jsonify({
            "success": True,
            "message": "Practitioner created successfully",
            "resource": practitioner
        }), 201
        
    except Exception as e:
        logger.error(f"[FHIR] Error creating Practitioner: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

@app.route('/fhir/Practitioner', methods=['GET'])
def search_practitioners():
    """Search FHIR Practitioner resources"""
    logger.info("[FHIR] Searching Practitioners")
    
    practitioners = fhir_resources['practitioners']
    
    return jsonify({
        "resourceType": "Bundle",
        "type": "searchset",
        "total": len(practitioners),
        "entry": [
            {
                "resource": practitioner
            } for practitioner in practitioners
        ]
    })

@app.route('/fhir/Observation', methods=['POST'])
def create_observation():
    """Create a new FHIR Observation resource"""
    try:
        observation_data = request.get_json()
        logger.info(f"[FHIR] Creating Observation: {observation_data}")
        
        observation = FHIRResourceManager.create_observation(observation_data)
        
        return jsonify({
            "success": True,
            "message": "Observation created successfully",
            "resource": observation
        }), 201
        
    except Exception as e:
        logger.error(f"[FHIR] Error creating Observation: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

@app.route('/fhir/Observation', methods=['GET'])
def search_observations():
    """Search FHIR Observation resources"""
    logger.info("[FHIR] Searching Observations")
    
    observations = fhir_resources['observations']
    
    return jsonify({
        "resourceType": "Bundle",
        "type": "searchset",
        "total": len(observations),
        "entry": [
            {
                "resource": observation
            } for observation in observations
        ]
    })

@app.route('/fhir/demo-data', methods=['POST'])
def create_demo_data():
    """Create demo FHIR resources"""
    logger.info("[FHIR] Creating demo FHIR resources")
    
    try:
        # Create demo patient
        patient_data = {
            "family": "Smith",
            "given": "John",
            "gender": "male",
            "birthDate": "1985-06-15",
            "phone": "+1-555-0123",
            "email": "john.smith@email.com",
            "address": "123 Main St",
            "city": "Boston",
            "state": "MA",
            "postalCode": "02101"
        }
        patient = FHIRResourceManager.create_patient(patient_data)
        
        # Create demo practitioner
        practitioner_data = {
            "family": "Johnson",
            "given": "Sarah",
            "prefix": "Dr.",
            "gender": "female",
            "npi": "1234567890",
            "license": "MD12345",
            "phone": "+1-555-0456",
            "email": "sarah.johnson@hospital.com"
        }
        practitioner = FHIRResourceManager.create_practitioner(practitioner_data)
        
        # Create demo observations
        observations_data = [
            {
                "patient_id": patient['id'],
                "patient_name": "John Smith",
                "loinc_code": "8480-6",
                "code_display": "Systolic Blood Pressure",
                "category": "vital-signs",
                "category_display": "Vital Signs",
                "value": 120,
                "unit": "mmHg",
                "unit_code": "mm[Hg]",
                "interpretation": "N",
                "interpretation_display": "Normal"
            },
            {
                "patient_id": patient['id'],
                "patient_name": "John Smith",
                "loinc_code": "8310-5",
                "code_display": "Body Temperature",
                "category": "vital-signs",
                "category_display": "Vital Signs",
                "value": 98.6,
                "unit": "°F",
                "unit_code": "[degF]",
                "interpretation": "N",
                "interpretation_display": "Normal"
            }
        ]
        
        observations = []
        for obs_data in observations_data:
            obs = FHIRResourceManager.create_observation(obs_data)
            observations.append(obs)
        
        return jsonify({
            "success": True,
            "message": "Demo FHIR resources created successfully",
            "resources": {
                "patient": patient,
                "practitioner": practitioner,
                "observations": observations
            }
        })
        
    except Exception as e:
        logger.error(f"[FHIR] Error creating demo data: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

if __name__ == '__main__':
    logger.info("Starting FHIR Microservice on port 5006")
    app.run(host='0.0.0.0', port=5006, debug=True)
