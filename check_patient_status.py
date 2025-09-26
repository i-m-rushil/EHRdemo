import mysql.connector
from mysql.connector import Error

config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'root',
    'port': 3306,
    'database': 'ehrsample',
    'charset': 'utf8mb4'
}

try:
    connection = mysql.connector.connect(**config)
    cursor = connection.cursor(dictionary=True)
    
    # Check if patient 2 has an entry in patients table
    cursor.execute('SELECT * FROM patients WHERE user_id = 2')
    patient_record = cursor.fetchone()
    print('Patient record in patients table:', patient_record)
    
    # Check user 2 details
    cursor.execute('SELECT * FROM users WHERE id = 2')
    user_record = cursor.fetchone()
    print('User record:', user_record)
    
    # Check all patients table entries
    cursor.execute('SELECT * FROM patients')
    all_patients = cursor.fetchall()
    print('All patients table entries:', all_patients)
    
    cursor.close()
    connection.close()
except Error as e:
    print(f'Error: {e}')
