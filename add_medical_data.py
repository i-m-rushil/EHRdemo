import mysql.connector
from mysql.connector import Error
import json
from datetime import datetime, timedelta

def add_medical_data():
    config = {
        'host': 'localhost',
        'user': 'root',
        'password': 'root',
        'port': 3306,
        'database': 'ehrsample',
        'charset': 'utf8mb4'
    }
    
    connection = None
    try:
        connection = mysql.connector.connect(**config)
        cursor = connection.cursor()
        
        # Get patient IDs
        cursor.execute("SELECT id, first_name, last_name FROM users WHERE role = 'patient'")
        patients = cursor.fetchall()
        
        # Sample medical records for each patient
        medical_records = [
            {
                'type': 'vital_signs',
                'title': 'Blood Pressure Reading',
                'description': 'Regular monitoring',
                'data': '{"systolic": 120, "diastolic": 80, "heart_rate": 72, "temperature": 98.6}'
            },
            {
                'type': 'lab_result',
                'title': 'Complete Blood Count',
                'description': 'Routine blood work',
                'data': '{"hemoglobin": 14.2, "white_blood_cells": 7200, "platelets": 280000, "hematocrit": 42.1}'
            },
            {
                'type': 'diagnosis',
                'title': 'Annual Physical Exam',
                'description': 'Routine annual checkup',
                'data': '{"diagnosis": "Healthy", "recommendations": ["Continue current lifestyle", "Annual follow-up"]}'
            },
            {
                'type': 'prescription',
                'title': 'Current Medications',
                'description': 'Active prescriptions',
                'data': '{"medications": ["Multivitamin daily", "Omega-3 supplements"], "dosages": ["1 tablet", "1000mg"]}'
            },
            {
                'type': 'note',
                'title': 'Known Allergies',
                'description': 'Allergy information',
                'data': '{"allergies": ["None known"], "severity": "N/A", "reactions": "N/A"}'
            }
        ]
        
        # Insert medical records for each patient
        for patient_id, first_name, last_name in patients:
            print(f"Adding medical records for {first_name} {last_name} (ID: {patient_id})")
            
            for record in medical_records:
                # Get a random doctor ID (assuming doctor IDs start from 1)
                doctor_id = 1  # Dr. Smith
                
                insert_query = """
                    INSERT INTO medical_records (patient_id, doctor_id, record_type, title, description, data, is_urgent)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """
                
                cursor.execute(insert_query, (
                    patient_id, doctor_id, record['type'], record['title'], 
                    record['description'], record['data'], False
                ))
        
        connection.commit()
        print("Medical records added successfully!")
        
    except Error as e:
        print(f"Error: {e}")
    finally:
        if connection and connection.is_connected():
            cursor.close()
            connection.close()

if __name__ == '__main__':
    add_medical_data()
