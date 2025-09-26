import mysql.connector
from mysql.connector import Error
from datetime import datetime, timedelta

def simple_database_init():
    """Simple database initialization"""
    try:
        # Connect to MySQL
        connection = mysql.connector.connect(
            host='localhost',
            user='root',
            password='root',
            port=3306,
            charset='utf8mb4'
        )
        
        cursor = connection.cursor()
        
        # Create database
        cursor.execute("CREATE DATABASE IF NOT EXISTS ehrsample CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        cursor.execute("USE ehrsample")
        
        # Create users table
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
                specialization VARCHAR(100),
                license_number VARCHAR(50),
                date_of_birth DATE,
                gender ENUM('male', 'female', 'other'),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active BOOLEAN DEFAULT TRUE
            )
        """)
        
        # Create patients table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS patients (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                mrn VARCHAR(50) UNIQUE NOT NULL,
                admission_status ENUM('outpatient', 'admitted', 'discharged', 'transferred') DEFAULT 'outpatient',
                primary_physician_id INT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
        
        # Create appointments table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS appointments (
                id INT AUTO_INCREMENT PRIMARY KEY,
                patient_id INT NOT NULL,
                doctor_id INT NOT NULL,
                appointment_date DATETIME NOT NULL,
                status ENUM('scheduled', 'confirmed', 'completed', 'cancelled') DEFAULT 'scheduled',
                appointment_type VARCHAR(50) DEFAULT 'consultation',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (patient_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (doctor_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
        
        # Insert sample users
        sample_users = [
            ('dr_smith', 'doc123', 'dr.smith@hospital.com', 'Sarah', 'Smith', 'doctor', '555-0101', 'Cardiology', 'MD12345', '1980-05-15', 'female'),
            ('patient1', 'pat123', 'john.doe@email.com', 'John', 'Doe', 'patient', '555-0201', None, None, '1990-01-15', 'male'),
            ('patient2', 'pat123', 'mary.smith@email.com', 'Mary', 'Smith', 'patient', '555-0203', None, None, '1985-06-20', 'female')
        ]
        
        for user in sample_users:
            cursor.execute("""
                INSERT IGNORE INTO users (username, password, email, first_name, last_name, role, phone, specialization, license_number, date_of_birth, gender)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, user)
        
        # Get user IDs
        cursor.execute("SELECT id, username FROM users")
        users = {username: user_id for user_id, username in cursor.fetchall()}
        
        # Insert sample patients
        if 'patient1' in users and 'dr_smith' in users:
            cursor.execute("""
                INSERT IGNORE INTO patients (user_id, mrn, admission_status, primary_physician_id)
                VALUES (%s, %s, %s, %s)
            """, (users['patient1'], 'MRN001', 'outpatient', users['dr_smith']))
        
        if 'patient2' in users and 'dr_smith' in users:
            cursor.execute("""
                INSERT IGNORE INTO patients (user_id, mrn, admission_status, primary_physician_id)
                VALUES (%s, %s, %s, %s)
            """, (users['patient2'], 'MRN002', 'outpatient', users['dr_smith']))
        
        connection.commit()
        cursor.close()
        connection.close()
        
        print("Database initialized successfully!")
        return True
        
    except Error as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    simple_database_init()
