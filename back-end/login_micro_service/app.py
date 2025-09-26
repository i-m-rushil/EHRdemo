from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import uuid
from datetime import datetime
import logging
from hl7apy.core import Message
from hl7apy import parser
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)
CORS(app)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LoginManager:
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
        self.login_logs = []

    def connect(self):
        """Connect to MySQL database"""
        try:
            self.connection = mysql.connector.connect(**self.config)
            return True
        except Error as e:
            logger.error(f"Error connecting to MySQL: {e}")
            return False

    def disconnect(self):
        """Disconnect from MySQL database"""
        if self.connection and self.connection.is_connected():
            self.connection.close()

    def authenticate_user(self, username, password):
        """Authenticate user against database"""
        logger.info(f"[LOGIN] Authenticating user: {username}")
        
        if not self.connect():
            logger.error("[LOGIN] Database connection failed")
            return None
        
        try:
            cursor = self.connection.cursor(dictionary=True)
            query = """
                SELECT id, username, first_name, last_name, role, email, 
                       specialization, license_number
                FROM users 
                WHERE username = %s AND password = %s AND is_active = TRUE
            """
            cursor.execute(query, (username, password))
            user = cursor.fetchone()
            cursor.close()
            self.disconnect()
            
            if not user:
                logger.warning(f"[LOGIN] Invalid credentials for user: {username}")
                return None
            
            # Successful authentication
            user_info = {
                'id': user['id'],
                'username': user['username'],
                'role': user['role'],
                'first_name': user['first_name'],
                'last_name': user['last_name'],
                'name': f"{user['first_name']} {user['last_name']}",
                'email': user['email'],
                'specialization': user.get('specialization'),
                'license_number': user.get('license_number'),
                'user_id': f"USR{user['id']:03d}"
            }
            
            logger.info(f"[LOGIN] User authenticated successfully: {username}")
            return user_info
            
        except Error as e:
            logger.error(f"[LOGIN] Database error during authentication: {e}")
            self.disconnect()
            return None

    def _log_login_attempt(self, username, status, message, user_info=None):
        """Log login attempt with HL7 message creation"""
        logger.info(f"[LOGIN] Logging login attempt: {username} - {status}")
        
        user_info = user_info or {}
        
        log_entry = {
            'log_id': str(uuid.uuid4()),
            'timestamp': datetime.now().isoformat(),
            'username': username,
            'status': status,
            'message': message,
            'user_info': user_info,
            'hl7_message': self._create_hl7_login_message(username, status, user_info)
        }
        
        self.login_logs.append(log_entry)
        self._broadcast_hl7_message(log_entry['hl7_message'])

    def _create_hl7_login_message(self, username, status, user_info):
        """Create HL7 message for login event using python-hl7 library"""
        logger.info(f"[LOGIN] Creating HL7 message for login: {username}")
        
        try:
            message_id = str(uuid.uuid4())
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            
            # Create HL7 message using hl7apy library
            message = Message("ADT_A01")
            
            # MSH - Message Header Segment
            message.msh.msh_1 = '^~\\&'
            message.msh.msh_2 = 'LOGIN_SYS'
            message.msh.msh_3 = 'HOSPITAL'
            message.msh.msh_4 = 'EHR_SYSTEM'
            message.msh.msh_5 = 'HOSPITAL'
            message.msh.msh_6 = timestamp
            message.msh.msh_7 = ''
            message.msh.msh_9_1 = 'ADT'
            message.msh.msh_9_2 = 'A08'
            message.msh.msh_9_3 = 'ADT_A01'
            message.msh.msh_10 = message_id
            message.msh.msh_11 = 'P'
            message.msh.msh_12 = '2.5'
            
            # EVN - Event Type Segment
            evn_segment = [
                'EVN',  # Field 0: Segment ID
                'A08',  # Field 1: Event Type Code
                timestamp,  # Field 2: Event Date/Time
                '',  # Field 3: Event Date/Time Code
                '',  # Field 4: Event Reason Code
                user_info.get('user_id', 'UNKNOWN'),  # Field 5: Operator ID
                '',  # Field 6: Event Occurred
                ''   # Field 7: Event Facility
            ]
            message.append(hl7.Segment('EVN', evn_segment))
            
            # PID - Patient/User Identification Segment
            pid_segment = [
                'PID',  # Field 0: Segment ID
                '1',  # Field 1: Set ID
                '',  # Field 2: Patient ID (External)
                [user_info.get('user_id', 'UNKNOWN'), '', '', 'USER'],  # Field 3: Patient Identifier List
                '',  # Field 4: Alternate Patient ID
                [user_info.get('name', ''), '', ''],  # Field 5: Patient Name
                '',  # Field 6: Mother's Maiden Name
                '',  # Field 7: Date/Time of Birth
                '',  # Field 8: Sex
                '',  # Field 9: Patient Alias
                '',  # Field 10: Race
                '',  # Field 11: Patient Address
                '',  # Field 12: County Code
                '',  # Field 13: Phone Number - Home
                '',  # Field 14: Phone Number - Business
                '',  # Field 15: Primary Language
                '',  # Field 16: Marital Status
                '',  # Field 17: Religion
                '',  # Field 18: Patient Account Number
                '',  # Field 19: SSN Number - Patient
                '',  # Field 20: Driver's License Number
                '',  # Field 21: Mother's Identifier
                '',  # Field 22: Ethnic Group
                '',  # Field 23: Birth Place
                '',  # Field 24: Multiple Birth Indicator
                '',  # Field 25: Birth Order
                '',  # Field 26: Citizenship
                '',  # Field 27: Veterans Military Status
                '',  # Field 28: Nationality
                '',  # Field 29: Patient Death Date and Time
                '',  # Field 30: Patient Death Indicator
                '',  # Field 31: Identity Unknown Indicator
                '',  # Field 32: Identity Reliability Code
                '',  # Field 33: Last Update Date/Time
                'HOSPITAL',  # Field 34: Last Update Facility
                '',  # Field 35: Species Code
                '',  # Field 36: Breed Code
                '',  # Field 37: Strain
                '',  # Field 38: Production Class Code
                '',  # Field 39: Tribal Citizenship
                ''   # Field 40: Patient Telephone Number
            ]
            message.append(hl7.Segment('PID', pid_segment))
            
            # PV1 - User Visit/Login Session Segment
            pv1_segment = [
                'PV1',  # Field 0: Segment ID
                '1',  # Field 1: Set ID
                'O',  # Field 2: Patient Class (O=Outpatient)
                [['LOGIN'], ['LOGIN'], ['01']],  # Field 3: Assigned Patient Location
                '',  # Field 4: Admission Type
                '',  # Field 5: Preadmit Number
                '',  # Field 6: Prior Patient Location
                [user_info.get('role', 'UNKNOWN'), '', '', '', ''],  # Field 7: Attending Doctor
                '',  # Field 8: Referring Doctor
                '',  # Field 9: Consulting Doctor
                status,  # Field 10: Hospital Service
                '',  # Field 11: Temporary Location
                '',  # Field 12: Preadmit Test Indicator
                '',  # Field 13: Re-admission Indicator
                '',  # Field 14: Admit Source
                '',  # Field 15: Ambulatory Status
                '',  # Field 16: VIP Indicator
                '',  # Field 17: Admitting Doctor
                '',  # Field 18: Patient Type
                '',  # Field 19: Visit Number
                '',  # Field 20: Financial Class
                '',  # Field 21: Charge Price Indicator
                '',  # Field 22: Courtesy Code
                '',  # Field 23: Credit Rating
                '',  # Field 24: Contract Code
                '',  # Field 25: Contract Effective Date
                '',  # Field 26: Contract Amount
                '',  # Field 27: Contract Period
                '',  # Field 28: Interest Code
                '',  # Field 29: Transfer to Bad Debt Code
                '',  # Field 30: Transfer to Bad Debt Date
                '',  # Field 31: Bad Debt Agency Code
                '',  # Field 32: Bad Debt Transfer Amount
                '',  # Field 33: Bad Debt Recovery Amount
                '',  # Field 34: Delete Account Indicator
                '',  # Field 35: Delete Account Date
                '',  # Field 36: Discharge Disposition
                '',  # Field 37: Discharged to Location
                '',  # Field 38: Diet Type
                '',  # Field 39: Servicing Facility
                '',  # Field 40: Bed Status
                '',  # Field 41: Account Status
                '',  # Field 42: Pending Location
                '',  # Field 43: Prior Temporary Location
                timestamp,  # Field 44: Admit Date/Time
                '',  # Field 45: Discharge Date/Time
                '',  # Field 46: Current Patient Balance
                '',  # Field 47: Total Charges
                '',  # Field 48: Total Adjustments
                '',  # Field 49: Total Payments
                '',  # Field 50: Alternate Visit ID
                '',  # Field 51: Visit Indicator
                '',  # Field 52: Other Healthcare Provider
                username  # Field 53: Service Episode Description
            ]
            message.append(hl7.Segment('PV1', pv1_segment))
            
            # ZAU - Custom Authentication Segment
            zau_segment = [
                'ZAU',  # Field 0: Segment ID
                '1',  # Field 1: Set ID
                status,  # Field 2: Authentication Status
                timestamp,  # Field 3: Timestamp
                user_info.get('role', 'UNKNOWN'),  # Field 4: User Role
                username,  # Field 5: Username
                user_info.get('email', ''),  # Field 6: User Email
                'LOGIN_EVENT'  # Field 7: Event Description
            ]
            message.append(hl7.Segment('ZAU', zau_segment))
            
            # Convert message to string
            raw_message = str(message)
            
            return {
                'message_type': 'ADT^A08',
                'message_id': message_id,
                'timestamp': timestamp,
                'raw_message': raw_message,
                'parsed_message': {
                    'msh': dict(message['MSH']),
                    'evn': dict(message['EVN']),
                    'pid': dict(message['PID']),
                    'pv1': dict(message['PV1']),
                    'zau': dict(message['ZAU'])
                },
                'login_info': {
                    'username': username,
                    'status': status,
                    'role': user_info.get('role', 'UNKNOWN'),
                    'user_id': user_info.get('user_id', 'UNKNOWN'),
                    'timestamp': timestamp
                }
            }
        except Exception as e:
            logger.error(f"[LOGIN] Error creating HL7 message with python-hl7: {str(e)}")
            # Fallback to simple string format if library fails
            message_id = str(uuid.uuid4())
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            
            msh = f"MSH|^~\\&|LOGIN_SYS|HOSPITAL|EHR_SYSTEM|HOSPITAL|{timestamp}||ADT^A08^ADT_A01|{message_id}|P|2.5"
            evn = f"EVN|A08|{timestamp}|||{user_info.get('user_id', 'UNKNOWN')}||"
            pid = f"PID|1||{user_info.get('user_id', 'UNKNOWN')}^^^HOSPITAL^USER||{user_info.get('name', '')}|||{user_info.get('email', '')}"
            pv1 = f"PV1|1|O|LOGIN^LOGIN^01|||{user_info.get('role', 'UNKNOWN')}|||{status}|||{timestamp}|||||||||||||||||||{username}"
            zau = f"ZAU|1|{status}|{timestamp}|{user_info.get('role', 'UNKNOWN')}|{username}|{user_info.get('email', '')}|LOGIN_EVENT"
            
            hl7_message = f"{msh}\r{evn}\r{pid}\r{pv1}\r{zau}"
            
            return {
                'message_type': 'ADT^A08',
                'message_id': message_id,
                'timestamp': timestamp,
                'raw_message': hl7_message,
                'parsed_segments': {
                    'MSH': msh,
                    'EVN': evn,
                    'PID': pid,
                    'PV1': pv1,
                    'ZAU': zau
                },
                'login_info': {
                    'username': username,
                    'status': status,
                    'role': user_info.get('role', 'UNKNOWN'),
                    'user_id': user_info.get('user_id', 'UNKNOWN'),
                    'timestamp': timestamp
                }
            }

    def _broadcast_hl7_message(self, hl7_message):
        """Broadcast HL7 message to other microservices"""
        logger.info(f"[LOGIN] Broadcasting HL7 message: {hl7_message['message_type']}")
        
        # In a real implementation, this would send to message queue or other services
        # For demo, we'll just log the broadcast
        logger.info("=" * 60)
        logger.info("🔔 HL7 MESSAGE BROADCAST")
        logger.info("=" * 60)
        logger.info(f"Message Type: {hl7_message['message_type']}")
        logger.info(f"Message ID: {hl7_message['message_id']}")
        logger.info(f"Timestamp: {hl7_message['timestamp']}")
        logger.info(f"User: {hl7_message['login_info']['username']}")
        logger.info(f"Role: {hl7_message['login_info']['role']}")
        logger.info(f"Status: {hl7_message['login_info']['status']}")
        logger.info("-" * 60)
        logger.info("Raw HL7 Message:")
        logger.info(hl7_message['raw_message'])
        logger.info("=" * 60)

# Initialize Login Manager
login_manager = LoginManager()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "Login Microservice",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat()
    })

@app.route('/login', methods=['POST'])
def login():
    """User login endpoint"""
    try:
        data = request.get_json()
        username = data.get('username', '')
        password = data.get('password', '')
        role = data.get('role', '')
        
        logger.info(f"[LOGIN] Login attempt: {username} ({role})")
        
        # Authenticate user
        user = login_manager.authenticate_user(username, password)
        
        if user:
            # Log successful login
            login_manager._log_login_attempt(username, 'SUCCESS', 'Authentication successful', user)
            
            return jsonify({
                "success": True,
                "message": f"Welcome, {user['name']}!",
                "user": user,
                "hl7_message_sent": True,
                "timestamp": datetime.now().isoformat()
            })
        else:
            # Log failed login
            login_manager._log_login_attempt(username, 'FAILURE', 'Invalid credentials')
            
            return jsonify({
                "success": False,
                "error": "Invalid username or password",
                "hl7_message_sent": True,
                "timestamp": datetime.now().isoformat()
            }), 401
            
    except Exception as e:
        logger.error(f"[LOGIN] Login error: {e}")
        return jsonify({
            "success": False,
            "error": "Login service error",
            "timestamp": datetime.now().isoformat()
        }), 500

@app.route('/login/logs', methods=['GET'])
def get_login_logs():
    """Get login logs with HL7 messages"""
    logger.info("[LOGIN] Retrieving login logs")
    
    return jsonify({
        "success": True,
        "total_logs": len(login_manager.login_logs),
        "login_logs": login_manager.login_logs[-10:]  # Return last 10 logs
    })

@app.route('/login/hl7-messages', methods=['GET'])
def get_hl7_messages():
    """Get HL7 messages from login events"""
    logger.info("[LOGIN] Retrieving HL7 messages")
    
    hl7_messages = []
    for log in login_manager.login_logs:
        if log.get('hl7_message'):
            hl7_messages.append(log['hl7_message'])
    
    return jsonify({
        "success": True,
        "total_messages": len(hl7_messages),
        "hl7_messages": hl7_messages[-10:]  # Return last 10 messages
    })

@app.route('/login/demo-login', methods=['POST'])
def demo_login():
    """Demo login for testing"""
    try:
        demo_users = [
            {'username': 'doctor1', 'password': 'doc123', 'role': 'doctor'},
            {'username': 'patient1', 'password': 'pat123', 'role': 'patient'},
            {'username': 'supervisor1', 'password': 'sup123', 'role': 'supervisor'}
        ]
        
        results = []
        
        for user_data in demo_users:
            user = login_manager.authenticate_user(
                user_data['username'], 
                user_data['password']
            )
            
            if user:
                results.append({
                    'username': user_data['username'],
                    'role': user_data['role'],
                    'status': 'SUCCESS',
                    'user': user
                })
            else:
                results.append({
                    'username': user_data['username'],
                    'role': user_data['role'],
                    'status': 'FAILURE'
                })
        
        return jsonify({
            "success": True,
            "message": "Demo login completed",
            "results": results
        })
        
    except Exception as e:
        logger.error(f"[LOGIN] Demo login error: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

if __name__ == '__main__':
    logger.info("Starting Login Microservice on port 5001")
    app.run(host='0.0.0.0', port=5001, debug=True)
