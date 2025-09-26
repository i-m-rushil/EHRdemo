from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error
import json
import uuid
from datetime import datetime, timedelta
import logging
from hl7apy.core import Message
from hl7apy import parser

app = Flask(__name__)
CORS(app)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PatientManager:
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

    def create_hl7_message(self, message_type, patient_data, doctor_data, action_type):
        """Create HL7 v2 message for patient actions"""
        try:
            message_id = str(uuid.uuid4())
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            
            # Try to create HL7 message using hl7apy, fallback to string format
            try:
                # Create HL7 message using hl7apy
                message = Message(message_type)
                
                # MSH - Message Header
                message.msh.msh_1 = '^~\\&'
                message.msh.msh_2 = 'EHR_SYSTEM'
                message.msh.msh_3 = 'HOSPITAL'
                message.msh.msh_4 = 'PATIENT_MGMT'
                message.msh.msh_5 = 'HOSPITAL'
                message.msh.msh_6 = timestamp
                message.msh.msh_7 = ''
                message.msh.msh_9_1 = 'ADT'
                message.msh.msh_9_2 = message_type.split('_')[1] if '_' in message_type else 'A01'
                message.msh.msh_9_3 = message_type
                message.msh.msh_10 = message_id
                message.msh.msh_11 = 'P'
                message.msh.msh_12 = '2.5'
                
                # EVN - Event Type
                message.evn.evn_1 = message_type.split('_')[1] if '_' in message_type else 'A01'
                message.evn.evn_2 = timestamp
                message.evn.evn_5 = doctor_data.get('username', 'SYSTEM')
                
                # PID - Patient Identification
                message.pid.pid_3_1 = patient_data.get('mrn', 'UNKNOWN')
                message.pid.pid_3_4_1 = 'MR'
                message.pid.pid_5_1 = patient_data.get('last_name', '')
                message.pid.pid_5_2 = patient_data.get('first_name', '')
                message.pid.pid_7 = patient_data.get('date_of_birth', '')
                message.pid.pid_8 = patient_data.get('gender', 'U').upper()
                message.pid.pid_11_1 = patient_data.get('address', '')
                message.pid.pid_11_3 = patient_data.get('city', '')
                message.pid.pid_11_4 = patient_data.get('state', '')
                message.pid.pid_11_5 = patient_data.get('postal_code', '')
                message.pid.pid_13_1 = patient_data.get('phone', '')
                message.pid.pid_19 = patient_data.get('insurance_number', '')
                
                # PV1 - Patient Visit
                admission_status_map = {
                    'outpatient': 'O',
                    'admitted': 'I',
                    'discharged': 'D',
                    'transferred': 'T'
                }
                message.pv1.pv1_1 = '1'
                message.pv1.pv1_2 = admission_status_map.get(patient_data.get('admission_status', 'outpatient'), 'O')
                message.pv1.pv1_3_1 = patient_data.get('room_number', 'ICU')
                message.pv1.pv1_3_2 = patient_data.get('bed_number', '01')
                message.pv1.pv1_7_1 = doctor_data.get('license_number', '')
                message.pv1.pv1_7_2 = doctor_data.get('last_name', '')
                message.pv1.pv1_44 = patient_data.get('admission_date', timestamp)
                message.pv1.pv1_45 = patient_data.get('discharge_date', '')
                
                raw_message = str(message)
                
            except Exception as hl7_error:
                logger.warning(f"HL7 library error, using fallback: {hl7_error}")
                # Fallback to string-based HL7 message
                raw_message = self.create_fallback_hl7_message(message_type, patient_data, doctor_data, timestamp, message_id)
            
            # Store HL7 message in database
            self.store_hl7_message(message_id, message_type, patient_data.get('id'), doctor_data.get('id'), raw_message)
            
            return {
                'message_id': message_id,
                'message_type': message_type,
                'timestamp': timestamp,
                'raw_message': raw_message,
                'action_type': action_type
            }
            
        except Exception as e:
            logger.error(f"Error creating HL7 message: {str(e)}")
            return None

    def store_hl7_message(self, message_id, message_type, patient_id, doctor_id, raw_message):
        """Store HL7 message in database"""
        try:
            cursor = self.connection.cursor()
            insert_query = """
                INSERT INTO hl7_messages (message_id, message_type, patient_id, doctor_id, raw_message, status)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            cursor.execute(insert_query, (message_id, message_type, patient_id, doctor_id, raw_message, 'sent'))
            self.connection.commit()
            cursor.close()
        except Error as e:
            logger.error(f"Error storing HL7 message: {e}")

    def create_fallback_hl7_message(self, message_type, patient_data, doctor_data, timestamp, message_id):
        """Create fallback HL7 message using string formatting"""
        try:
            # Create a simple HL7 message format
            hl7_message = f"""MSH|^~\\&|EHR_SYSTEM|HOSPITAL|PATIENT_MGMT|HOSPITAL|{timestamp}||{message_type}|{message_id}|P|2.5
EVN|{message_type.split('_')[1] if '_' in message_type else 'A01'}|{timestamp}|||{doctor_data.get('username', 'SYSTEM')}
PID|1||{patient_data.get('mrn', 'UNKNOWN')}||{patient_data.get('last_name', '')}^{patient_data.get('first_name', '')}||{patient_data.get('date_of_birth', '')}|{patient_data.get('gender', 'U').upper()}||{patient_data.get('address', '')}^{patient_data.get('city', '')}^{patient_data.get('state', '')}^{patient_data.get('postal_code', '')}||{patient_data.get('phone', '')}||||||||||||||||||{patient_data.get('insurance_number', '')}
PV1|1|{patient_data.get('admission_status', 'outpatient')[0].upper()}|{patient_data.get('room_number', 'ICU')}^{patient_data.get('bed_number', '01')}||||{doctor_data.get('license_number', '')}^{doctor_data.get('last_name', '')}|||||||||||{patient_data.get('admission_date', timestamp)}|{patient_data.get('discharge_date', '')}"""
            
            return hl7_message
        except Exception as e:
            logger.error(f"Error creating fallback HL7 message: {e}")
            return f"MSH|^~\\&|EHR_SYSTEM|HOSPITAL|PATIENT_MGMT|HOSPITAL|{timestamp}||{message_type}|{message_id}|P|2.5"

    def get_all_patients(self):
        """Get all patients with their details"""
        try:
            cursor = self.connection.cursor(dictionary=True)
            query = """
                SELECT 
                    u.id, 
                    COALESCE(p.mrn, CONCAT('MRN', u.id)) as mrn,
                    COALESCE(p.admission_status, 'outpatient') as admission_status,
                    p.admission_date, p.discharge_date,
                    p.room_number, p.bed_number, p.diagnosis, p.allergies, p.medications,
                    p.medical_history, u.created_at, u.updated_at,
                    u.first_name, u.last_name, u.email, u.phone, u.date_of_birth, u.gender,
                    u.address, u.city, u.state, u.postal_code, u.emergency_contact_name,
                    u.emergency_contact_phone, u.insurance_provider, u.insurance_number,
                    d.first_name as doctor_first_name, d.last_name as doctor_last_name,
                    d.specialization
                FROM users u
                LEFT JOIN patients p ON u.id = p.user_id
                LEFT JOIN users d ON p.primary_physician_id = d.id
                WHERE u.role = 'patient'
                ORDER BY u.created_at DESC
            """
            cursor.execute(query)
            patients = cursor.fetchall()
            cursor.close()
            return patients
        except Error as e:
            logger.error(f"Error fetching patients: {e}")
            return []

    def get_patient_by_id(self, patient_id):
        """Get patient by ID"""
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
                WHERE p.id = %s
            """
            cursor.execute(query, (patient_id,))
            patient = cursor.fetchone()
            cursor.close()
            return patient
        except Error as e:
            logger.error(f"Error fetching patient: {e}")
            return None

    def create_patient(self, patient_data, doctor_data):
        """Create new patient"""
        try:
            cursor = self.connection.cursor()
            
            # Insert user first
            user_query = """
                INSERT INTO users (username, password, email, first_name, last_name, role, phone, 
                                 date_of_birth, gender, address, city, state, postal_code, 
                                 emergency_contact_name, emergency_contact_phone, insurance_provider, insurance_number)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(user_query, (
                patient_data['username'], patient_data['password'], patient_data['email'],
                patient_data['first_name'], patient_data['last_name'], 'patient',
                patient_data['phone'], patient_data['date_of_birth'], patient_data['gender'],
                patient_data['address'], patient_data['city'], patient_data['state'],
                patient_data['postal_code'], patient_data['emergency_contact_name'],
                patient_data['emergency_contact_phone'], patient_data['insurance_provider'],
                patient_data['insurance_number']
            ))
            
            user_id = cursor.lastrowid
            
            # Insert patient
            patient_query = """
                INSERT INTO patients (user_id, mrn, admission_status, primary_physician_id, 
                                    allergies, medications, medical_history)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(patient_query, (
                user_id, patient_data['mrn'], 'outpatient', doctor_data['id'],
                patient_data.get('allergies', ''), patient_data.get('medications', ''),
                patient_data.get('medical_history', '')
            ))
            
            patient_id = cursor.lastrowid
            self.connection.commit()
            cursor.close()
            
            # Create HL7 ADT^A01 message
            hl7_message = self.create_hl7_message('ADT_A01', 
                                                 {**patient_data, 'id': patient_id}, 
                                                 doctor_data, 'PATIENT_REGISTRATION')
            
            logger.info(f"Patient created successfully: {patient_data['mrn']}")
            return patient_id, hl7_message
            
        except Error as e:
            logger.error(f"Error creating patient: {e}")
            self.connection.rollback()
            return None, None

    def update_patient_status(self, patient_id, new_status, doctor_data):
        """Update patient admission status"""
        try:
            cursor = self.connection.cursor(dictionary=True)
            
            # Get current patient data from users table
            cursor.execute("""
                SELECT u.*, p.mrn, p.admission_status, p.admission_date, p.discharge_date, 
                       p.room_number, p.bed_number, p.allergies, p.medications, p.medical_history
                FROM users u
                LEFT JOIN patients p ON u.id = p.user_id
                WHERE u.id = %s AND u.role = 'patient'
            """, (patient_id,))
            patient_data = cursor.fetchone()
            
            if not patient_data:
                logger.error(f"Patient not found: {patient_id}")
                return False, None
            
            # Update patient status in users table
            current_time = datetime.now()
            
            # Update the users table with status information
            cursor.execute("""
                UPDATE users 
                SET updated_at = %s
                WHERE id = %s AND role = 'patient'
            """, (current_time, patient_id))
            
            # Check if update was successful
            if cursor.rowcount == 0:
                logger.error(f"No rows updated for patient_id: {patient_id}")
                cursor.close()
                return False, None
            
            # Also update or insert into patients table if it exists
            cursor.execute("SELECT id FROM patients WHERE user_id = %s", (patient_id,))
            patient_exists = cursor.fetchone()
            
            if patient_exists:
                # Update existing patient record
                update_fields = {'admission_status': new_status}
                
                if new_status == 'admitted':
                    update_fields['admission_date'] = current_time
                    update_fields['room_number'] = f"ICU-{patient_id % 100 + 1}"
                    update_fields['bed_number'] = f"Bed-{patient_id % 10 + 1}"
                elif new_status == 'discharged':
                    update_fields['discharge_date'] = current_time
                    update_fields['room_number'] = None
                    update_fields['bed_number'] = None
                elif new_status == 'transferred':
                    update_fields['room_number'] = f"WARD-{patient_id % 50 + 1}"
                    update_fields['bed_number'] = f"Bed-{patient_id % 10 + 1}"
                
                set_clause = ', '.join([f"{key} = %s" for key in update_fields.keys()])
                values = list(update_fields.values()) + [patient_id]
                
                cursor.execute(f"""
                    UPDATE patients 
                    SET {set_clause}, updated_at = %s
                    WHERE user_id = %s
                """, values + [current_time])
            else:
                # Create new patient record
                cursor.execute("""
                    INSERT INTO patients (user_id, mrn, admission_status, primary_physician_id, 
                                        admission_date, room_number, bed_number, created_at, updated_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    patient_id, 
                    patient_data.get('mrn', f'MRN{patient_id}'), 
                    new_status, 
                    doctor_data.get('id', 1),
                    current_time if new_status == 'admitted' else None,
                    f"ICU-{patient_id % 100 + 1}" if new_status == 'admitted' else None,
                    f"Bed-{patient_id % 10 + 1}" if new_status == 'admitted' else None,
                    current_time,
                    current_time
                ))
            
            self.connection.commit()
            cursor.close()
            
            # Create appropriate HL7 message
            hl7_message_type = {
                'admitted': 'ADT_A01',
                'discharged': 'ADT_A03',
                'transferred': 'ADT_A02'
            }.get(new_status, 'ADT_A08')
            
            updated_patient_data = {**patient_data, **update_fields}
            
            # Create HL7 message (with error handling)
            try:
                hl7_message = self.create_hl7_message(hl7_message_type, updated_patient_data, doctor_data, f'STATUS_CHANGE_{new_status.upper()}')
            except Exception as e:
                logger.error(f"Error creating HL7 message: {e}")
                hl7_message = None
            
            logger.info(f"Patient status updated: {patient_data['mrn']} -> {new_status}")
            return True, hl7_message
            
        except Error as e:
            logger.error(f"Error updating patient status: {e}")
            self.connection.rollback()
            return False, None

    def delete_patient(self, patient_id, doctor_data):
        """Delete patient (soft delete by deactivating user)"""
        try:
            cursor = self.connection.cursor(dictionary=True)
            
            # Get patient data for HL7 message
            cursor.execute("""
                SELECT p.*, u.first_name, u.last_name, u.date_of_birth, u.gender, 
                       u.address, u.city, u.state, u.postal_code, u.phone, u.insurance_number
                FROM patients p
                JOIN users u ON p.user_id = u.id
                WHERE p.id = %s
            """, (patient_id,))
            patient_data = cursor.fetchone()
            
            if not patient_data:
                return False, None
            
            # Soft delete by deactivating user
            cursor.execute("""
                UPDATE users 
                SET is_active = FALSE, updated_at = %s
                WHERE id = %s
            """, (datetime.now(), patient_data['user_id']))
            
            self.connection.commit()
            cursor.close()
            
            # Create HL7 ADT^A08 message (patient update)
            hl7_message = self.create_hl7_message('ADT_A08', patient_data, doctor_data, 'PATIENT_DEACTIVATION')
            
            logger.info(f"Patient deactivated: {patient_data['mrn']}")
            return True, hl7_message
            
        except Error as e:
            logger.error(f"Error deleting patient: {e}")
            self.connection.rollback()
            return False, None

    def get_appointments(self, doctor_id=None):
        """Get appointments for a doctor or all appointments"""
        try:
            cursor = self.connection.cursor(dictionary=True)
            
            if doctor_id:
                query = """
                    SELECT 
                        a.id, a.appointment_date, a.duration_minutes, a.status,
                        a.appointment_type, a.notes, a.diagnosis, a.prescription,
                        a.follow_up_required, a.follow_up_date, a.created_at,
                        p.first_name as patient_first_name, p.last_name as patient_last_name,
                        p.phone as patient_phone,
                        d.first_name as doctor_first_name, d.last_name as doctor_last_name,
                        d.specialization
                    FROM appointments a
                    JOIN users p ON a.patient_id = p.id
                    JOIN users d ON a.doctor_id = d.id
                    WHERE a.doctor_id = %s
                    ORDER BY a.appointment_date ASC
                """
                cursor.execute(query, (doctor_id,))
            else:
                query = """
                    SELECT 
                        a.id, a.appointment_date, a.duration_minutes, a.status,
                        a.appointment_type, a.notes, a.diagnosis, a.prescription,
                        a.follow_up_required, a.follow_up_date, a.created_at,
                        p.first_name as patient_first_name, p.last_name as patient_last_name,
                        p.phone as patient_phone,
                        d.first_name as doctor_first_name, d.last_name as doctor_last_name,
                        d.specialization
                    FROM appointments a
                    JOIN users p ON a.patient_id = p.id
                    JOIN users d ON a.doctor_id = d.id
                    ORDER BY a.appointment_date ASC
                """
                cursor.execute(query)
            
            appointments = cursor.fetchall()
            cursor.close()
            return appointments
            
        except Error as e:
            logger.error(f"Error fetching appointments: {e}")
            return []

    def delete_appointment(self, appointment_id, doctor_id):
        """Delete appointment"""
        try:
            cursor = self.connection.cursor()
            
            # Delete appointment (only if it belongs to the doctor)
            delete_query = """
                DELETE FROM appointments 
                WHERE id = %s AND doctor_id = %s
            """
            cursor.execute(delete_query, (appointment_id, doctor_id))
            
            if cursor.rowcount > 0:
                self.connection.commit()
                cursor.close()
                logger.info(f"Appointment {appointment_id} deleted successfully")
                return True
            else:
                cursor.close()
                logger.warning(f"Appointment {appointment_id} not found or not owned by doctor {doctor_id}")
                return False
                
        except Error as e:
            logger.error(f"Error deleting appointment: {e}")
            self.connection.rollback()
            return False

# Initialize patient manager
patient_manager = PatientManager()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "patient_management_microservice",
        "timestamp": datetime.now().isoformat()
    })

@app.route('/patients', methods=['GET'])
def get_all_patients():
    """Get all patients"""
    try:
        if not patient_manager.connect():
            return jsonify({"error": "Database connection failed"}), 500
        
        patients = patient_manager.get_all_patients()
        patient_manager.disconnect()
        
        return jsonify({
            "success": True,
            "patients": patients,
            "count": len(patients)
        })
        
    except Exception as e:
        logger.error(f"Error in get_all_patients: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/patients/<int:patient_id>', methods=['GET'])
def get_patient(patient_id):
    """Get patient by ID"""
    try:
        if not patient_manager.connect():
            return jsonify({"error": "Database connection failed"}), 500
        
        patient = patient_manager.get_patient_by_id(patient_id)
        patient_manager.disconnect()
        
        if patient:
            return jsonify({
                "success": True,
                "patient": patient
            })
        else:
            return jsonify({"error": "Patient not found"}), 404
            
    except Exception as e:
        logger.error(f"Error in get_patient: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/patients', methods=['POST'])
def create_patient():
    """Create new patient"""
    try:
        data = request.get_json()
        
        # Extract doctor data from request headers or body
        doctor_data = {
            'id': data.get('doctor_id'),
            'username': data.get('doctor_username', 'system'),
            'license_number': data.get('doctor_license', 'MD00000'),
            'last_name': data.get('doctor_last_name', 'System')
        }
        
        if not patient_manager.connect():
            return jsonify({"error": "Database connection failed"}), 500
        
        patient_id, hl7_message = patient_manager.create_patient(data, doctor_data)
        patient_manager.disconnect()
        
        if patient_id:
            return jsonify({
                "success": True,
                "patient_id": patient_id,
                "message": "Patient created successfully",
                "hl7_message": hl7_message
            })
        else:
            return jsonify({"error": "Failed to create patient"}), 500
            
    except Exception as e:
        logger.error(f"Error in create_patient: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/patients/<int:patient_id>/status', methods=['PUT'])
def update_patient_status(patient_id):
    """Update patient admission status"""
    try:
        data = request.get_json()
        new_status = data.get('status')
        
        if new_status not in ['outpatient', 'admitted', 'discharged', 'transferred']:
            return jsonify({"error": "Invalid status"}), 400
        
        # Extract doctor data
        doctor_data = {
            'id': data.get('doctor_id'),
            'username': data.get('doctor_username', 'system'),
            'license_number': data.get('doctor_license', 'MD00000'),
            'last_name': data.get('doctor_last_name', 'System')
        }
        
        if not patient_manager.connect():
            return jsonify({"error": "Database connection failed"}), 500
        
        success, hl7_message = patient_manager.update_patient_status(patient_id, new_status, doctor_data)
        patient_manager.disconnect()
        
        if success:
            return jsonify({
                "success": True,
                "message": f"Patient status updated to {new_status}",
                "hl7_message": hl7_message
            })
        else:
            return jsonify({"error": "Failed to update patient status"}), 500
            
    except Exception as e:
        logger.error(f"Error in update_patient_status: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/patients/<int:patient_id>', methods=['DELETE'])
def delete_patient(patient_id):
    """Delete patient"""
    try:
        data = request.get_json() or {}
        
        # Extract doctor data
        doctor_data = {
            'id': data.get('doctor_id'),
            'username': data.get('doctor_username', 'system'),
            'license_number': data.get('doctor_license', 'MD00000'),
            'last_name': data.get('doctor_last_name', 'System')
        }
        
        if not patient_manager.connect():
            return jsonify({"error": "Database connection failed"}), 500
        
        success, hl7_message = patient_manager.delete_patient(patient_id, doctor_data)
        patient_manager.disconnect()
        
        if success:
            return jsonify({
                "success": True,
                "message": "Patient deactivated successfully",
                "hl7_message": hl7_message
            })
        else:
            return jsonify({"error": "Failed to delete patient"}), 500
            
    except Exception as e:
        logger.error(f"Error in delete_patient: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/appointments', methods=['GET'])
def get_appointments():
    """Get appointments for a doctor or all appointments"""
    try:
        doctor_id = request.args.get('doctor_id', type=int)
        
        if not patient_manager.connect():
            return jsonify({"error": "Database connection failed"}), 500
        
        appointments = patient_manager.get_appointments(doctor_id)
        patient_manager.disconnect()
        
        return jsonify({
            "success": True,
            "appointments": appointments,
            "count": len(appointments)
        })
        
    except Exception as e:
        logger.error(f"Error in get_appointments: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/hl7-messages', methods=['GET'])
def get_hl7_messages():
    """Get HL7 messages"""
    try:
        if not patient_manager.connect():
            return jsonify({"error": "Database connection failed"}), 500
        
        cursor = patient_manager.connection.cursor(dictionary=True)
        query = """
            SELECT 
                h.id, h.message_id, h.message_type, h.patient_id, h.doctor_id,
                h.raw_message, h.status, h.created_at,
                p.first_name as patient_first_name, p.last_name as patient_last_name,
                d.first_name as doctor_first_name, d.last_name as doctor_last_name
            FROM hl7_messages h
            LEFT JOIN users p ON h.patient_id = p.id
            LEFT JOIN users d ON h.doctor_id = d.id
            ORDER BY h.created_at DESC
            LIMIT 50
        """
        cursor.execute(query)
        messages = cursor.fetchall()
        cursor.close()
        patient_manager.disconnect()
        
        return jsonify({
            "success": True,
            "messages": messages,
            "count": len(messages)
        })
        
    except Exception as e:
        logger.error(f"Error in get_hl7_messages: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/appointments/<int:appointment_id>', methods=['DELETE'])
def delete_appointment(appointment_id):
    """Delete appointment"""
    try:
        data = request.get_json()
        doctor_id = data.get('doctor_id')
        
        if not patient_manager.connect():
            return jsonify({"error": "Database connection failed"}), 500
        
        success = patient_manager.delete_appointment(appointment_id, doctor_id)
        patient_manager.disconnect()
        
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
    logger.info("Starting Patient Management Microservice on port 5010")
    app.run(host='0.0.0.0', port=5010, debug=True)
