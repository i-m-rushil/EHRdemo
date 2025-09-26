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
    
    # Check appointments table
    cursor.execute('SELECT * FROM appointments')
    appointments = cursor.fetchall()
    print('Appointments in database:', appointments)
    
    # Check users table for patients
    cursor.execute('SELECT id, username, first_name, last_name, role FROM users WHERE role = "patient"')
    patients = cursor.fetchall()
    print('Patients in users table:', patients)
    
    cursor.close()
    connection.close()
except Error as e:
    print(f'Error: {e}')
