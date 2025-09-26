from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error
import logging
from datetime import datetime

app = Flask(__name__)
CORS(app)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LoginManager:
    def __init__(self):
        self.config = {
            'host': 'localhost',
            'user': 'root',
            'password': 'root',
            'port': 3306,
            'database': 'ehrsample',
            'charset': 'utf8mb4'
        }

    def authenticate_user(self, username, password):
        """Authenticate user against database"""
        try:
            connection = mysql.connector.connect(**self.config)
            cursor = connection.cursor(dictionary=True)
            
            query = """
                SELECT id, username, first_name, last_name, role, email, 
                       specialization, license_number
                FROM users 
                WHERE username = %s AND password = %s AND is_active = TRUE
            """
            cursor.execute(query, (username, password))
            user = cursor.fetchone()
            
            cursor.close()
            connection.close()
            
            if user:
                return {
                    'success': True,
                    'user': {
                        'id': user['id'],
                        'username': user['username'],
                        'role': user['role'],
                        'first_name': user['first_name'],
                        'last_name': user['last_name'],
                        'email': user['email'],
                        'specialization': user.get('specialization'),
                        'license_number': user.get('license_number')
                    }
                }
            else:
                return {'success': False, 'error': 'Invalid credentials'}
                
        except Error as e:
            logger.error(f"Database error: {e}")
            return {'success': False, 'error': 'Database connection failed'}

# Initialize login manager
login_manager = LoginManager()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "Login Microservice",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    })

@app.route('/login', methods=['POST'])
def login():
    """User login endpoint"""
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({
                'success': False,
                'error': 'Username and password required'
            }), 400
        
        result = login_manager.authenticate_user(username, password)
        
        if result['success']:
            logger.info(f"Login successful: {username}")
            return jsonify(result)
        else:
            logger.warning(f"Login failed: {username}")
            return jsonify(result), 401
            
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500

@app.route('/login/logs', methods=['GET'])
def get_login_logs():
    """Get login logs"""
    return jsonify({
        'success': True,
        'logs': [],
        'message': 'Login logs endpoint'
    })

if __name__ == '__main__':
    logger.info("Starting Login Microservice on port 5001")
    app.run(host='0.0.0.0', port=5001, debug=True)
