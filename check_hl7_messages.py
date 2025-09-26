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
    
    # Check HL7 messages table
    cursor.execute('SELECT * FROM hl7_messages')
    messages = cursor.fetchall()
    print('HL7 messages in database:', messages)
    
    # Check if table exists
    cursor.execute("SHOW TABLES LIKE 'hl7_messages'")
    table_exists = cursor.fetchone()
    print('HL7 messages table exists:', table_exists)
    
    cursor.close()
    connection.close()
except Error as e:
    print(f'Error: {e}')
