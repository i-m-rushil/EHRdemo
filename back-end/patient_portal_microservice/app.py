from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error
import json
import uuid
from datetime import datetime, timedelta
import logging

app = Flask(__name__)
CORS(app)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PatientPortal:
    def __init__(self):
        self.connection = None
        self.config = {
            'host': 'localhost',
            'user': 'root',
            'password': 'root',
            'port': 3306,
            'database': 'ehrsample',
            'charset': 'utf8mb4'
        }

    def connect(self):
        """Connect to MySQL database"""
        try:
            self.connection = mysql.connector.connect(**self.config)
            logger.info("Connected to MySQL database")
            return True
        except Error as e:
            logger.error(f"Error connecting to MySQL: {e}")
            return False

    def disconnect(self):
        """Disconnect from MySQL database"""
        if self.connection and self.connection.is_connected():
            self.connection.close()

    def create_fhir_patient_resource(self, patient_data):
        """Create FHIR Patient resource"""
        try:
            resource_id = str(uuid.uuid4())
            
            fhir_patient = {
                "resourceType": "Patient",
                "id": resource_id,
                "identifier": [
                    {
                        "use": "usual",
                        "type": {
                            "coding": [
                                {
                                    "system": "http://terminology.hl7.org/CodeSystem/v2-0203",
                                    "code": "MR",
                                    "display": "Medical Record Number"
                                }
                            ]
                        },
                        "value": patient_data.get('mrn', '')
                    }
                ],
                "name": [
                    {
                        "use": "official",
                        "family": patient_data.get('last_name', ''),
                        "given": [patient_data.get('first_name', '')]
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
                "birthDate": patient_data.get('date_of_birth', ''),
                "address": [
                    {
                        "use": "home",
                        "line": [patient_data.get('address', '')],
                        "city": patient_data.get('city', ''),
                        "state": patient_data.get('state', ''),
                        "postalCode": patient_data.get('postal_code', ''),
                        "country": "US"
                    }
                ],
                "contact": [
                    {
                        "relationship": [
                            {
                                "coding": [
                                    {
                                        "system": "http://terminology.hl7.org/CodeSystem/v2-0131",
                                        "code": "EP",
                                        "display": "Emergency contact"
                                    }
                                ]
                            }
                        ],
                        "name": {
                            "text": patient_data.get('emergency_contact_name', '')
                        },
                        "telecom": [
                            {
                                "system": "phone",
                                "value": patient_data.get('emergency_contact_phone', '')
                            }
                        ]
                    }
                ],
                "extension": [
                    {
                        "url": "http://hl7.org/fhir/StructureDefinition/patient-insurance",
                        "valueString": patient_data.get('insurance_provider', '')
                    },
                    {
                        "url": "http://hl7.org/fhir/StructureDefinition/patient-insuranceNumber",
                        "valueString": patient_data.get('insurance_number', '')
                    }
                ],
                "meta": {
                    "versionId": "1",
                    "lastUpdated": datetime.now().isoformat(),
                    "profile": ["http://hl7.org/fhir/us/core/StructureDefinition/us-core-patient"]
                }
            }
            
            # Store FHIR resource in database
            self.store_fhir_resource(resource_id, 'Patient', patient_data.get('id'), fhir_patient)
            
            return fhir_patient
            
        except Exception as e:
            logger.error(f"Error creating FHIR Patient resource: {str(e)}")
            return None

    def create_fhir_appointment_resource(self, appointment_data):
        """Create FHIR Appointment resource"""
        try:
            resource_id = str(uuid.uuid4())
            
            fhir_appointment = {
                "resourceType": "Appointment",
                "id": resource_id,
                "identifier": [
                    {
                        "use": "usual",
                        "value": str(appointment_data.get('id', ''))
                    }
                ],
                "status": self.map_appointment_status_to_fhir(appointment_data.get('status', 'scheduled')),
                "serviceCategory": [
                    {
                        "coding": [
                            {
                                "system": "http://terminology.hl7.org/CodeSystem/service-category",
                                "code": "AMB",
                                "display": "Ambulatory"
                            }
                        ]
                    }
                ],
                "serviceType": [
                    {
                        "coding": [
                            {
                                "system": "http://terminology.hl7.org/CodeSystem/service-type",
                                "code": self.map_appointment_type_to_fhir(appointment_data.get('appointment_type', 'consultation')),
                                "display": appointment_data.get('appointment_type', 'consultation').replace('_', ' ').title()
                            }
                        ]
                    }
                ],
                "start": appointment_data.get('appointment_date', '').isoformat() if appointment_data.get('appointment_date') else '',
                "minutesDuration": appointment_data.get('duration_minutes', 30),
                "participant": [
                    {
                        "actor": {
                            "reference": f"Patient/{appointment_data.get('patient_id', '')}",
                            "display": f"{appointment_data.get('patient_first_name', '')} {appointment_data.get('patient_last_name', '')}"
                        },
                        "required": "required",
                        "status": "accepted"
                    },
                    {
                        "actor": {
                            "reference": f"Practitioner/{appointment_data.get('doctor_id', '')}",
                            "display": f"Dr. {appointment_data.get('doctor_first_name', '')} {appointment_data.get('doctor_last_name', '')}"
                        },
                        "required": "required",
                        "status": "accepted"
                    }
                ],
                "created": datetime.now().isoformat(),
                "comment": appointment_data.get('notes', ''),
                "meta": {
                    "versionId": "1",
                    "lastUpdated": datetime.now().isoformat(),
                    "profile": ["http://hl7.org/fhir/us/core/StructureDefinition/us-core-appointment"]
                }
            }
            
            # Store FHIR resource in database
            self.store_fhir_resource(resource_id, 'Appointment', appointment_data.get('patient_id'), fhir_appointment)
            
            return fhir_appointment
            
        except Exception as e:
            logger.error(f"Error creating FHIR Appointment resource: {str(e)}")
            return None

    def create_fhir_observation_resource(self, observation_data):
        """Create FHIR Observation resource for medical records"""
        try:
            resource_id = str(uuid.uuid4())
            
            fhir_observation = {
                "resourceType": "Observation",
                "id": resource_id,
                "identifier": [
                    {
                        "use": "usual",
                        "value": str(observation_data.get('id', ''))
                    }
                ],
                "status": "final",
                "category": [
                    {
                        "coding": [
                            {
                                "system": "http://terminology.hl7.org/CodeSystem/observation-category",
                                "code": self.map_record_type_to_fhir(observation_data.get('record_type', 'note')),
                                "display": observation_data.get('record_type', 'note').replace('_', ' ').title()
                            }
                        ]
                    }
                ],
                "code": {
                    "coding": [
                        {
                            "system": "http://loinc.org",
                            "code": self.get_loinc_code_for_record_type(observation_data.get('record_type', 'note')),
                            "display": observation_data.get('title', '')
                        }
                    ],
                    "text": observation_data.get('title', '')
                },
                "subject": {
                    "reference": f"Patient/{observation_data.get('patient_id', '')}"
                },
                "performer": [
                    {
                        "reference": f"Practitioner/{observation_data.get('doctor_id', '')}"
                    }
                ],
                "valueString": observation_data.get('description', ''),
                "component": [
                    {
                        "code": {
                            "text": "Additional Data"
                        },
                        "valueString": json.dumps(observation_data.get('data', {}))
                    }
                ],
                "effectiveDateTime": observation_data.get('created_at', '').isoformat() if observation_data.get('created_at') else datetime.now().isoformat(),
                "meta": {
                    "versionId": "1",
                    "lastUpdated": datetime.now().isoformat(),
                    "profile": ["http://hl7.org/fhir/us/core/StructureDefinition/us-core-observation"]
                }
            }
            
            # Store FHIR resource in database
            self.store_fhir_resource(resource_id, 'Observation', observation_data.get('patient_id'), fhir_observation)
            
            return fhir_observation
            
        except Exception as e:
            logger.error(f"Error creating FHIR Observation resource: {str(e)}")
            return None

    def store_fhir_resource(self, resource_id, resource_type, patient_id, resource_data):
        """Store FHIR resource in database"""
        try:
            cursor = self.connection.cursor()
            insert_query = """
                INSERT INTO fhir_resources (resource_id, resource_type, patient_id, data, version)
                VALUES (%s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                data = VALUES(data),
                version = version + 1,
                updated_at = CURRENT_TIMESTAMP
            """
            cursor.execute(insert_query, (resource_id, resource_type, patient_id, json.dumps(resource_data), 1))
            self.connection.commit()
            cursor.close()
        except Error as e:
            logger.error(f"Error storing FHIR resource: {e}")

    def map_appointment_status_to_fhir(self, status):
        """Map appointment status to FHIR status"""
        status_map = {
            'scheduled': 'confirmed',
            'confirmed': 'confirmed',
            'in_progress': 'fulfilled',
            'completed': 'fulfilled',
            'cancelled': 'cancelled',
            'no_show': 'noshow'
        }
        return status_map.get(status, 'proposed')

    def map_appointment_type_to_fhir(self, appointment_type):
        """Map appointment type to FHIR service type"""
        type_map = {
            'consultation': 'CONS',
            'follow_up': 'FOLLOW',
            'emergency': 'EMER',
            'routine_checkup': 'ROUTINE',
            'specialist_visit': 'SPEC'
        }
        return type_map.get(appointment_type, 'CONS')

    def map_record_type_to_fhir(self, record_type):
        """Map record type to FHIR observation category"""
        type_map = {
            'diagnosis': 'exam',
            'prescription': 'therapy',
            'lab_result': 'laboratory',
            'imaging': 'imaging',
            'vital_signs': 'vital-signs',
            'procedure': 'procedure',
            'note': 'clinical-note'
        }
        return type_map.get(record_type, 'clinical-note')

    def get_loinc_code_for_record_type(self, record_type):
        """Get LOINC code for record type"""
        loinc_codes = {
            'diagnosis': '11450-4',
            'prescription': '11452-0',
            'lab_result': '11502-2',
            'imaging': '18748-4',
            'vital_signs': '8302-2',
            'procedure': '11488-4',
            'note': '11449-6'
        }
        return loinc_codes.get(record_type, '11449-6')

    def get_patient_info(self, patient_id):
        """Get patient information"""
        try:
            cursor = self.connection.cursor(dictionary=True)
            query = """
                SELECT 
                    p.id, p.mrn, p.admission_status, p.admission_date, p.discharge_date,
                    p.room_number, p.bed_number, p.diagnosis, p.allergies, p.medications,
                    p.medical_history, p.created_at, p.updated_at,
                    u.first_name, u.last_name, u.email, u.phone, u.date_of_birth, u.gender,
                    u.address, u.city, u.state, u.postal_code, u.emergency_contact_name,
                    u.emergency_contact_phone, u.insurance_provider, u.insurance_number,
                    d.first_name as doctor_first_name, d.last_name as doctor_last_name,
                    d.specialization
                FROM patients p
                JOIN users u ON p.user_id = u.id
                LEFT JOIN users d ON p.primary_physician_id = d.id
                WHERE p.id = %s AND u.is_active = TRUE
            """
            cursor.execute(query, (patient_id,))
            patient = cursor.fetchone()
            cursor.close()
            return patient
        except Error as e:
            logger.error(f"Error fetching patient info: {e}")
            return None

    def get_patient_appointments(self, patient_id):
        """Get patient appointments"""
        try:
            cursor = self.connection.cursor(dictionary=True)
            query = """
                SELECT 
                    a.id, a.appointment_date, a.duration_minutes, a.status,
                    a.appointment_type, a.notes, a.diagnosis, a.prescription,
                    a.follow_up_required, a.follow_up_date, a.created_at,
                    d.first_name as doctor_first_name, d.last_name as doctor_last_name,
                    d.specialization, d.phone as doctor_phone
                FROM appointments a
                JOIN users d ON a.doctor_id = d.id
                WHERE a.patient_id = %s
                ORDER BY a.appointment_date ASC
            """
            cursor.execute(query, (patient_id,))
            appointments = cursor.fetchall()
            cursor.close()
            return appointments
        except Error as e:
            logger.error(f"Error fetching patient appointments: {e}")
            return []

    def get_patient_medical_records(self, patient_id):
        """Get patient medical records"""
        try:
            cursor = self.connection.cursor(dictionary=True)
            query = """
                SELECT 
                    mr.id, mr.record_type, mr.title, mr.description, mr.data,
                    mr.attachments, mr.is_urgent, mr.created_at,
                    d.first_name as doctor_first_name, d.last_name as doctor_last_name,
                    d.specialization
                FROM medical_records mr
                JOIN users d ON mr.doctor_id = d.id
                WHERE mr.patient_id = %s
                ORDER BY mr.created_at DESC
            """
            cursor.execute(query, (patient_id,))
            records = cursor.fetchall()
            cursor.close()
            return records
        except Error as e:
            logger.error(f"Error fetching medical records: {e}")
            return []

    def get_doctors(self):
        """Get all doctors"""
        try:
            cursor = self.connection.cursor(dictionary=True)
            query = """
                SELECT 
                    u.id, u.first_name, u.last_name, u.email, u.phone,
                    u.department, u.specialization, u.license_number
                FROM users u
                WHERE u.role = 'doctor' AND u.is_active = TRUE
                ORDER BY u.specialization, u.last_name
            """
            cursor.execute(query)
            doctors = cursor.fetchall()
            cursor.close()
            return doctors
        except Error as e:
            logger.error(f"Error fetching doctors: {e}")
            return []

    def book_appointment(self, patient_id, doctor_id, appointment_date, appointment_type, notes):
        """Book appointment for patient"""
        try:
            cursor = self.connection.cursor()
            
            # Insert appointment
            insert_query = """
                INSERT INTO appointments (patient_id, doctor_id, appointment_date, duration_minutes, 
                                        status, appointment_type, notes, follow_up_required)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(insert_query, (
                patient_id, doctor_id, appointment_date, 30, 'scheduled',
                appointment_type, notes, False
            ))
            
            appointment_id = cursor.lastrowid
            self.connection.commit()
            cursor.close()
            
            # Get appointment data for FHIR resource
            appointment_data = {
                'id': appointment_id,
                'patient_id': patient_id,
                'doctor_id': doctor_id,
                'appointment_date': appointment_date,
                'appointment_type': appointment_type,
                'notes': notes,
                'status': 'scheduled'
            }
            
            # Create FHIR Appointment resource (with error handling)
            fhir_appointment = None
            try:
                fhir_appointment = self.create_fhir_appointment_resource(appointment_data)
            except Exception as e:
                logger.error(f"Error creating FHIR resource: {e}")
                # Don't fail the entire operation if FHIR creation fails
                fhir_appointment = None
            
            logger.info(f"Appointment booked successfully: {appointment_id}")
            return appointment_id, fhir_appointment
            
        except Error as e:
            logger.error(f"Database error booking appointment: {e}")
            if self.connection:
                self.connection.rollback()
            return None, None
        except Exception as e:
            logger.error(f"General error booking appointment: {e}")
            if self.connection:
                self.connection.rollback()
            return None, None

    def delete_appointment(self, appointment_id, patient_id):
        """Delete appointment"""
        try:
            cursor = self.connection.cursor()
            
            # Delete appointment (only if it belongs to the patient)
            delete_query = """
                DELETE FROM appointments 
                WHERE id = %s AND patient_id = %s
            """
            cursor.execute(delete_query, (appointment_id, patient_id))
            
            if cursor.rowcount > 0:
                self.connection.commit()
                cursor.close()
                logger.info(f"Appointment {appointment_id} deleted successfully")
                return True
            else:
                cursor.close()
                logger.warning(f"Appointment {appointment_id} not found or not owned by patient {patient_id}")
                return False
                
        except Error as e:
            logger.error(f"Error deleting appointment: {e}")
            self.connection.rollback()
            return False

    def get_fhir_resources(self, patient_id, resource_type=None):
        """Get FHIR resources for patient"""
        try:
            cursor = self.connection.cursor(dictionary=True)
            
            if resource_type:
                query = """
                    SELECT resource_id, resource_type, data, version, created_at, updated_at
                    FROM fhir_resources
                    WHERE patient_id = %s AND resource_type = %s
                    ORDER BY created_at DESC
                """
                cursor.execute(query, (patient_id, resource_type))
            else:
                query = """
                    SELECT resource_id, resource_type, data, version, created_at, updated_at
                    FROM fhir_resources
                    WHERE patient_id = %s
                    ORDER BY created_at DESC
                """
                cursor.execute(query, (patient_id,))
            
            resources = cursor.fetchall()
            cursor.close()
            
            # Parse JSON data
            for resource in resources:
                resource['data'] = json.loads(resource['data'])
            
            return resources
            
        except Error as e:
            logger.error(f"Error fetching FHIR resources: {e}")
            return []

# Initialize patient portal
patient_portal = PatientPortal()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "patient_portal_microservice",
        "timestamp": datetime.now().isoformat()
    })

@app.route('/patient/<int:patient_id>/info', methods=['GET'])
def get_patient_info(patient_id):
    """Get patient information"""
    try:
        if not patient_portal.connect():
            return jsonify({"error": "Database connection failed"}), 500
        
        patient = patient_portal.get_patient_info(patient_id)
        patient_portal.disconnect()
        
        if patient:
            # Create FHIR Patient resource
            fhir_patient = patient_portal.create_fhir_patient_resource(patient)
            
            return jsonify({
                "success": True,
                "patient": patient,
                "fhir_resource": fhir_patient
            })
        else:
            return jsonify({"error": "Patient not found"}), 404
            
    except Exception as e:
        logger.error(f"Error in get_patient_info: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/patient/<int:patient_id>/appointments', methods=['GET'])
def get_patient_appointments(patient_id):
    """Get patient appointments"""
    try:
        if not patient_portal.connect():
            return jsonify({"error": "Database connection failed"}), 500
        
        appointments = patient_portal.get_patient_appointments(patient_id)
        patient_portal.disconnect()
        
        # Create FHIR Appointment resources
        fhir_appointments = []
        for appointment in appointments:
            fhir_appointment = patient_portal.create_fhir_appointment_resource(appointment)
            if fhir_appointment:
                fhir_appointments.append(fhir_appointment)
        
        return jsonify({
            "success": True,
            "appointments": appointments,
            "fhir_resources": fhir_appointments,
            "count": len(appointments)
        })
        
    except Exception as e:
        logger.error(f"Error in get_patient_appointments: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/patient/<int:patient_id>/medical-records', methods=['GET'])
def get_patient_medical_records(patient_id):
    """Get patient medical records"""
    try:
        if not patient_portal.connect():
            return jsonify({"error": "Database connection failed"}), 500
        
        records = patient_portal.get_patient_medical_records(patient_id)
        patient_portal.disconnect()
        
        # Create FHIR Observation resources
        fhir_observations = []
        for record in records:
            fhir_observation = patient_portal.create_fhir_observation_resource(record)
            if fhir_observation:
                fhir_observations.append(fhir_observation)
        
        return jsonify({
            "success": True,
            "medical_records": records,
            "fhir_resources": fhir_observations,
            "count": len(records)
        })
        
    except Exception as e:
        logger.error(f"Error in get_patient_medical_records: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/doctors', methods=['GET'])
def get_doctors():
    """Get all doctors"""
    try:
        if not patient_portal.connect():
            return jsonify({"error": "Database connection failed"}), 500
        
        doctors = patient_portal.get_doctors()
        patient_portal.disconnect()
        
        return jsonify({
            "success": True,
            "doctors": doctors,
            "count": len(doctors)
        })
        
    except Exception as e:
        logger.error(f"Error in get_doctors: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/appointments/book', methods=['POST'])
def book_appointment():
    """Book appointment for patient"""
    try:
        data = request.get_json()
        
        patient_id = data.get('patient_id')
        doctor_id = data.get('doctor_id')
        appointment_date = data.get('appointment_date')
        appointment_type = data.get('appointment_type', 'consultation')
        notes = data.get('notes', '')
        
        if not patient_portal.connect():
            return jsonify({"error": "Database connection failed"}), 500
        
        appointment_id, fhir_appointment = patient_portal.book_appointment(
            patient_id, doctor_id, appointment_date, appointment_type, notes
        )
        patient_portal.disconnect()
        
        if appointment_id:
            return jsonify({
                "success": True,
                "appointment_id": appointment_id,
                "message": "Appointment booked successfully",
                "fhir_resource": fhir_appointment
            })
        else:
            return jsonify({"error": "Failed to book appointment"}), 500
            
    except Exception as e:
        logger.error(f"Error in book_appointment: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/patient/<int:patient_id>/fhir-resources', methods=['GET'])
def get_fhir_resources(patient_id):
    """Get FHIR resources for patient"""
    try:
        resource_type = request.args.get('resource_type')
        
        if not patient_portal.connect():
            return jsonify({"error": "Database connection failed"}), 500
        
        resources = patient_portal.get_fhir_resources(patient_id, resource_type)
        patient_portal.disconnect()
        
        return jsonify({
            "success": True,
            "resources": resources,
            "count": len(resources)
        })
        
    except Exception as e:
        logger.error(f"Error in get_fhir_resources: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/appointments/<int:appointment_id>', methods=['DELETE'])
def delete_appointment(appointment_id):
    """Delete appointment"""
    try:
        data = request.get_json()
        patient_id = data.get('patient_id')
        
        if not patient_portal.connect():
            return jsonify({"error": "Database connection failed"}), 500
        
        success = patient_portal.delete_appointment(appointment_id, patient_id)
        patient_portal.disconnect()
        
        if success:
            return jsonify({
                "success": True,
                "message": "Appointment deleted successfully"
            })
        else:
            return jsonify({"error": "Failed to delete appointment"}), 500
            
    except Exception as e:
        logger.error(f"Error in delete_appointment: {str(e)}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    logger.info("Starting Patient Portal Microservice on port 5011")
    app.run(host='0.0.0.0', port=5011, debug=True)
