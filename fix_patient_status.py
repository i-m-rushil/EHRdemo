import mysql.connector
from mysql.connector import Error
from datetime import datetime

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
    
    # Update patient 2 status to admitted
    current_time = datetime.now()
    cursor.execute("""
        UPDATE patients 
        SET admission_status = 'admitted', 
            admission_date = %s,
            room_number = 'ICU-101',
            bed_number = 'Bed-01',
            updated_at = %s
        WHERE user_id = 2
    """, (current_time, current_time))
    
    print(f"Updated {cursor.rowcount} rows")
    connection.commit()
    
    # Check the updated record
    cursor.execute("SELECT * FROM patients WHERE user_id = 2")
    updated_record = cursor.fetchone()
    print("Updated patient record:", updated_record)
    
    cursor.close()
    connection.close()
    print("Patient status updated successfully!")
    
except Error as e:
    print(f'Error: {e}')
