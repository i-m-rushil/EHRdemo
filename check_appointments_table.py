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
    cursor = connection.cursor()
    
    # Check appointments table structure
    cursor.execute('DESCRIBE appointments')
    columns = cursor.fetchall()
    print('Appointments table structure:')
    for col in columns:
        print(col)
    
    # Try to insert a test appointment manually
    print('\nTrying to insert test appointment...')
    cursor.execute("""
        INSERT INTO appointments (patient_id, doctor_id, appointment_date, duration_minutes, 
                                status, appointment_type, notes, follow_up_required)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """, (3, 1, '2025-09-30 14:00:00', 30, 'scheduled', 'Follow-up', 'Test appointment', False))
    
    print(f"Inserted {cursor.rowcount} rows")
    connection.commit()
    
    cursor.close()
    connection.close()
    print("Test appointment inserted successfully!")
    
except Error as e:
    print(f'Error: {e}')
