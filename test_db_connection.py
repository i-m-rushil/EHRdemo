import mysql.connector
from mysql.connector import Error

def test_connection():
    configs = [
        {
            'host': 'localhost',
            'user': 'root',
            'password': 'root',
            'port': 3306,
            'charset': 'utf8mb4'
        },
        {
            'host': 'localhost',
            'user': 'root',
            'password': '',
            'port': 3306,
            'charset': 'utf8mb4'
        }
    ]
    
    for i, config in enumerate(configs):
        try:
            print(f"Testing config {i+1}: {config}")
            connection = mysql.connector.connect(**config)
            cursor = connection.cursor()
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            print(f"Success! Result: {result}")
            cursor.close()
            connection.close()
            return config
        except Error as e:
            print(f"Failed: {e}")
    
    return None

if __name__ == "__main__":
    working_config = test_connection()
    if working_config:
        print(f"Working configuration: {working_config}")
    else:
        print("No working configuration found")
