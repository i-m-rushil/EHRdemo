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

class DatabaseManager:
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
            # First connect without database to create it if needed
            config_without_db = self.config.copy()
            del config_without_db['database']
            
            temp_connection = mysql.connector.connect(**config_without_db)
            cursor = temp_connection.cursor()
            
            # Create database if it doesn't exist
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.config['database']} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
            cursor.close()
            temp_connection.close()
            
            # Now connect with database
            self.connection = mysql.connector.connect(**self.config)
            logger.info("Successfully connected to MySQL database")
            return True
            
        except Error as e:
            logger.error(f"Error connecting to MySQL: {e}")
            logger.error(f"Connection config: {self.config}")
            # Try with empty password
            try:
                config_no_pass = self.config.copy()
                config_no_pass['password'] = ''
                temp_connection = mysql.connector.connect(**config_no_pass)
                cursor = temp_connection.cursor()
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.config['database']} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
                cursor.close()
                temp_connection.close()
                
                self.connection = mysql.connector.connect(**config_no_pass)
                logger.info("Successfully connected to MySQL database with empty password")
                return True
            except Error as e2:
                logger.error(f"Error connecting with empty password: {e2}")
                return False

    def disconnect(self):
        """Disconnect from MySQL database"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            logger.info("MySQL connection closed")

    def create_tables(self):
        """Create all database tables"""
        try:
            cursor = self.connection.cursor()
            
            # Users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) UNIQUE NOT NULL,
                    password VARCHAR(255) NOT NULL,
                    email VARCHAR(100) UNIQUE NOT NULL,
                    first_name VARCHAR(50) NOT NULL,
                    last_name VARCHAR(50) NOT NULL,
                    role ENUM('doctor', 'patient', 'admin') NOT NULL,
                    phone VARCHAR(20),
                    department VARCHAR(100),
                    specialization VARCHAR(100),
                    license_number VARCHAR(50),
                    date_of_birth DATE,
                    gender ENUM('male', 'female', 'other'),
                    address TEXT,
                    city VARCHAR(50),
                    state VARCHAR(50),
                    postal_code VARCHAR(20),
                    emergency_contact_name VARCHAR(100),
                    emergency_contact_phone VARCHAR(20),
                    insurance_provider VARCHAR(100),
                    insurance_number VARCHAR(50),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    is_active BOOLEAN DEFAULT TRUE
                )
            """)
            
            # Patients table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS patients (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT NOT NULL,
                    mrn VARCHAR(50) UNIQUE NOT NULL,
                    admission_status ENUM('outpatient', 'admitted', 'discharged', 'transferred') DEFAULT 'outpatient',
                    primary_physician_id INT,
                    admission_date DATETIME,
                    discharge_date DATETIME,
                    room_number VARCHAR(20),
                    bed_number VARCHAR(20),
                    diagnosis TEXT,
                    allergies TEXT,
                    medications TEXT,
                    medical_history TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY (primary_physician_id) REFERENCES users(id) ON DELETE SET NULL
                )
            """)
            
            # Appointments table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS appointments (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    patient_id INT NOT NULL,
                    doctor_id INT NOT NULL,
                    appointment_date DATETIME NOT NULL,
                    duration_minutes INT DEFAULT 30,
                    status ENUM('scheduled', 'confirmed', 'in_progress', 'completed', 'cancelled', 'no_show') DEFAULT 'scheduled',
                    appointment_type ENUM('consultation', 'follow_up', 'emergency', 'routine_checkup', 'specialist_visit') DEFAULT 'consultation',
                    notes TEXT,
                    diagnosis TEXT,
                    prescription TEXT,
                    follow_up_required BOOLEAN DEFAULT FALSE,
                    follow_up_date DATETIME,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    FOREIGN KEY (patient_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY (doctor_id) REFERENCES users(id) ON DELETE CASCADE
                )
            """)
            
            # Medical Records table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS medical_records (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    patient_id INT NOT NULL,
                    doctor_id INT NOT NULL,
                    appointment_id INT,
                    record_type ENUM('diagnosis', 'prescription', 'lab_result', 'imaging', 'vital_signs', 'procedure', 'note') NOT NULL,
                    title VARCHAR(200) NOT NULL,
                    description TEXT,
                    data JSON,
                    attachments TEXT,
                    is_urgent BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    FOREIGN KEY (patient_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY (doctor_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY (appointment_id) REFERENCES appointments(id) ON DELETE SET NULL
                )
            """)
            
            # HL7 Messages table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS hl7_messages (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    message_id VARCHAR(100) UNIQUE NOT NULL,
                    message_type VARCHAR(20) NOT NULL,
                    patient_id INT,
                    doctor_id INT,
                    raw_message TEXT NOT NULL,
                    parsed_data JSON,
                    status ENUM('sent', 'received', 'processed', 'error') DEFAULT 'sent',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (patient_id) REFERENCES users(id) ON DELETE SET NULL,
                    FOREIGN KEY (doctor_id) REFERENCES users(id) ON DELETE SET NULL
                )
            """)
            
            # FHIR Resources table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS fhir_resources (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    resource_id VARCHAR(100) UNIQUE NOT NULL,
                    resource_type VARCHAR(50) NOT NULL,
                    patient_id INT,
                    data JSON NOT NULL,
                    version INT DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    FOREIGN KEY (patient_id) REFERENCES users(id) ON DELETE CASCADE
                )
            """)
            
            # Audit Logs table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS audit_logs (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT,
                    action VARCHAR(100) NOT NULL,
                    table_name VARCHAR(50),
                    record_id INT,
                    old_values JSON,
                    new_values JSON,
                    ip_address VARCHAR(45),
                    user_agent TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
                )
            """)
            
            self.connection.commit()
            cursor.close()
            logger.info("All database tables created successfully")
            return True
            
        except Error as e:
            logger.error(f"Error creating tables: {e}")
            return False

    def insert_sample_data(self):
        """Insert sample data into the database"""
        try:
            cursor = self.connection.cursor()
            
            # Insert sample users (doctors, patients, admin)
            sample_users = [
                # Doctors
                ('dr_smith', 'doc123', 'dr.smith@hospital.com', 'Dr. Sarah', 'Smith', 'doctor', '555-0101', 'Internal Medicine', 'Cardiology', 'MD12345', '1980-05-15', 'female', '123 Medical Plaza', 'Boston', 'MA', '02101', 'John Smith', '555-0102', 'BlueCross', 'BC123456'),
                ('dr_johnson', 'doc123', 'dr.johnson@hospital.com', 'Dr. Michael', 'Johnson', 'doctor', '555-0103', 'Emergency Medicine', 'Trauma', 'MD12346', '1975-08-20', 'male', '456 Health St', 'Boston', 'MA', '02102', 'Mary Johnson', '555-0104', 'Aetna', 'AE123456'),
                ('dr_wilson', 'doc123', 'dr.wilson@hospital.com', 'Dr. Emily', 'Wilson', 'doctor', '555-0105', 'Pediatrics', 'General Pediatrics', 'MD12347', '1982-03-10', 'female', '789 Care Ave', 'Boston', 'MA', '02103', 'Robert Wilson', '555-0106', 'Cigna', 'CI123456'),
                ('dr_brown', 'doc123', 'dr.brown@hospital.com', 'Dr. David', 'Brown', 'doctor', '555-0107', 'Surgery', 'General Surgery', 'MD12348', '1978-11-25', 'male', '321 Surgery Blvd', 'Boston', 'MA', '02104', 'Lisa Brown', '555-0108', 'UnitedHealth', 'UH123456'),
                
                # Patients
                ('patient1', 'pat123', 'john.doe@email.com', 'John', 'Doe', 'patient', '555-0201', None, None, None, None, '1990-01-15', 'male', '100 Patient St', 'Boston', 'MA', '02105', 'Jane Doe', '555-0202', 'BlueCross', 'BC789012'),
                ('patient2', 'pat123', 'mary.smith@email.com', 'Mary', 'Smith', 'patient', '555-0203', None, None, None, None, '1985-06-20', 'female', '200 Health Ave', 'Boston', 'MA', '02106', 'Bob Smith', '555-0204', 'Aetna', 'AE789012'),
                ('patient3', 'pat123', 'robert.jones@email.com', 'Robert', 'Jones', 'patient', '555-0205', None, None, None, None, '1992-09-10', 'male', '300 Medical Rd', 'Boston', 'MA', '02107', 'Alice Jones', '555-0206', 'Cigna', 'CI789012'),
                ('patient4', 'pat123', 'sarah.davis@email.com', 'Sarah', 'Davis', 'patient', '555-0207', None, None, None, None, '1988-12-05', 'female', '400 Care St', 'Boston', 'MA', '02108', 'Tom Davis', '555-0208', 'UnitedHealth', 'UH789012'),
                ('patient5', 'pat123', 'mike.wilson@email.com', 'Mike', 'Wilson', 'patient', '555-0209', None, None, None, None, '1995-04-18', 'male', '500 Wellness Blvd', 'Boston', 'MA', '02109', 'Sue Wilson', '555-0210', 'BlueCross', 'BC345678'),
                
                # Admin
                ('admin', 'admin123', 'admin@hospital.com', 'System', 'Administrator', 'admin', '555-0001', 'IT', 'System Admin', None, '1980-01-01', 'male', 'Hospital IT', 'Boston', 'MA', '02100', 'IT Support', '555-0002', None, None)
            ]
            
            user_insert_query = """
                INSERT IGNORE INTO users (username, password, email, first_name, last_name, role, phone, department, specialization, license_number, date_of_birth, gender, address, city, state, postal_code, emergency_contact_name, emergency_contact_phone, insurance_provider, insurance_number)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            cursor.executemany(user_insert_query, sample_users)
            
            # Get user IDs for foreign key references
            cursor.execute("SELECT id, username FROM users")
            users = {username: user_id for user_id, username in cursor.fetchall()}
            
            # Insert sample patients
            sample_patients = [
                (users['patient1'], 'MRN001', 'outpatient', users['dr_smith'], None, None, None, None, 'None known', 'None', 'No significant medical history'),
                (users['patient2'], 'MRN002', 'admitted', users['dr_johnson'], datetime.now() - timedelta(days=2), None, 'ICU-101', 'Bed-01', 'Hypertension, Diabetes', 'Metformin 500mg, Lisinopril 10mg', 'Diabetes Type 2, Hypertension'),
                (users['patient3'], 'MRN003', 'outpatient', users['dr_wilson'], None, None, None, None, 'Penicillin', 'None', 'Childhood asthma'),
                (users['patient4'], 'MRN004', 'discharged', users['dr_brown'], datetime.now() - timedelta(days=7), datetime.now() - timedelta(days=1), 'Surgery-201', 'Bed-05', 'None', 'Pain medication', 'Appendectomy'),
                (users['patient5'], 'MRN005', 'transferred', users['dr_smith'], datetime.now() - timedelta(days=1), None, 'Cardio-301', 'Bed-03', 'None', 'None', 'Cardiac monitoring')
            ]
            
            patient_insert_query = """
                INSERT IGNORE INTO patients (user_id, mrn, admission_status, primary_physician_id, admission_date, discharge_date, room_number, bed_number, allergies, medications, medical_history)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            cursor.executemany(patient_insert_query, sample_patients)
            
            # Insert sample appointments
            sample_appointments = [
                (users['patient1'], users['dr_smith'], datetime.now() + timedelta(days=1, hours=9), 30, 'scheduled', 'consultation', 'Regular checkup', None, None, False, None),
                (users['patient2'], users['dr_johnson'], datetime.now() + timedelta(hours=2), 45, 'confirmed', 'follow_up', 'Post-surgery follow-up', None, None, True, datetime.now() + timedelta(days=14)),
                (users['patient3'], users['dr_wilson'], datetime.now() + timedelta(days=3, hours=14), 30, 'scheduled', 'routine_checkup', 'Annual pediatric checkup', None, None, False, None),
                (users['patient4'], users['dr_brown'], datetime.now() - timedelta(hours=1), 60, 'completed', 'consultation', 'Post-operative consultation', 'Recovery progressing well', 'Continue current medication', True, datetime.now() + timedelta(days=7)),
                (users['patient5'], users['dr_smith'], datetime.now() + timedelta(days=2, hours=10), 30, 'confirmed', 'specialist_visit', 'Cardiology consultation', None, None, False, None)
            ]
            
            appointment_insert_query = """
                INSERT IGNORE INTO appointments (patient_id, doctor_id, appointment_date, duration_minutes, status, appointment_type, notes, diagnosis, prescription, follow_up_required, follow_up_date)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            cursor.executemany(appointment_insert_query, sample_appointments)
            
            # Insert sample medical records
            sample_medical_records = [
                (users['patient1'], users['dr_smith'], None, 'vital_signs', 'Blood Pressure Reading', 'Regular monitoring', '{"systolic": 120, "diastolic": 80, "heart_rate": 72}', None, False),
                (users['patient2'], users['dr_johnson'], None, 'diagnosis', 'Post-Surgery Assessment', 'Patient recovering well from procedure', '{"diagnosis": "Post-operative recovery", "severity": "stable", "recommendations": ["rest", "medication compliance"]}', None, False),
                (users['patient3'], users['dr_wilson'], None, 'lab_result', 'Blood Test Results', 'Complete blood count within normal limits', '{"hemoglobin": 14.2, "white_blood_cells": 7200, "platelets": 280000}', None, False),
                (users['patient4'], users['dr_brown'], None, 'procedure', 'Appendectomy', 'Laparoscopic appendectomy performed successfully', '{"procedure": "Laparoscopic Appendectomy", "duration": "45 minutes", "complications": "none"}', None, False),
                (users['patient5'], users['dr_smith'], None, 'imaging', 'Chest X-Ray', 'Chest X-ray shows normal cardiac silhouette', '{"findings": "Normal cardiac silhouette", "impression": "No acute cardiopulmonary abnormalities"}', None, False)
            ]
            
            medical_record_insert_query = """
                INSERT IGNORE INTO medical_records (patient_id, doctor_id, appointment_id, record_type, title, description, data, attachments, is_urgent)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            cursor.executemany(medical_record_insert_query, sample_medical_records)
            
            self.connection.commit()
            cursor.close()
            logger.info("Sample data inserted successfully")
            return True
            
        except Error as e:
            logger.error(f"Error inserting sample data: {e}")
            return False

    def reset_database(self):
        """Reset database by dropping and recreating all tables"""
        try:
            cursor = self.connection.cursor()
            
            # Drop tables in reverse order of dependencies
            tables = ['audit_logs', 'fhir_resources', 'hl7_messages', 'medical_records', 'appointments', 'patients', 'users']
            
            for table in tables:
                cursor.execute(f"DROP TABLE IF EXISTS {table}")
            
            self.connection.commit()
            cursor.close()
            
            # Recreate tables and insert sample data
            self.create_tables()
            self.insert_sample_data()
            
            logger.info("Database reset successfully")
            return True
            
        except Error as e:
            logger.error(f"Error resetting database: {e}")
            return False

# Initialize database manager
db_manager = DatabaseManager()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "database_init_microservice",
        "timestamp": datetime.now().isoformat()
    })

@app.route('/init', methods=['POST'])
def initialize_database():
    """Initialize database with schema and sample data"""
    try:
        logger.info("Starting database initialization")
        
        if not db_manager.connect():
            return jsonify({
                "success": False,
                "error": "Failed to connect to database"
            }), 500
        
        if not db_manager.create_tables():
            return jsonify({
                "success": False,
                "error": "Failed to create database tables"
            }), 500
        
        if not db_manager.insert_sample_data():
            return jsonify({
                "success": False,
                "error": "Failed to insert sample data"
            }), 500
        
        db_manager.disconnect()
        
        logger.info("Database initialization completed successfully")
        return jsonify({
            "success": True,
            "message": "Database initialized successfully with schema and sample data",
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Database initialization error: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/reset', methods=['POST'])
def reset_database():
    """Reset database by dropping and recreating all tables"""
    try:
        logger.info("Starting database reset")
        
        if not db_manager.connect():
            return jsonify({
                "success": False,
                "error": "Failed to connect to database"
            }), 500
        
        if not db_manager.reset_database():
            return jsonify({
                "success": False,
                "error": "Failed to reset database"
            }), 500
        
        db_manager.disconnect()
        
        logger.info("Database reset completed successfully")
        return jsonify({
            "success": True,
            "message": "Database reset successfully",
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Database reset error: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/status', methods=['GET'])
def database_status():
    """Get database connection status and table information"""
    try:
        if not db_manager.connect():
            return jsonify({
                "success": False,
                "error": "Failed to connect to database"
            }), 500
        
        cursor = db_manager.connection.cursor()
        
        # Get table information
        cursor.execute("SHOW TABLES")
        tables = [table[0] for table in cursor.fetchall()]
        
        # Get record counts
        table_counts = {}
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            table_counts[table] = cursor.fetchone()[0]
        
        cursor.close()
        db_manager.disconnect()
        
        return jsonify({
            "success": True,
            "database": db_manager.config['database'],
            "tables": tables,
            "record_counts": table_counts,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Database status error: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

if __name__ == '__main__':
    logger.info("Starting Database Initialization Microservice on port 5009")
    app.run(host='0.0.0.0', port=5009, debug=True)
