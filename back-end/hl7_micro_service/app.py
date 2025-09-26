from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import uuid
from datetime import datetime
import logging
from hl7apy.core import Message
from hl7apy import parser

app = Flask(__name__)
CORS(app)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class HL7MessageProcessor:
    @staticmethod
    def create_adt_a01_message(patient_data):
        """Create HL7 ADT^A01 (Admit Patient) message using python-hl7 library"""
        logger.info(f"[HL7] Creating ADT^A01 message for: {patient_data.get('patient_name', 'Unknown')}")
        
        try:
            message_id = str(uuid.uuid4())
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            
            # Create HL7 message using python-hl7 library
            message = hl7.Message()
            
            # MSH - Message Header Segment
            msh_segment = [
                'MSH',  # Field 0: Segment ID
                '^~\\&',  # Field 1: Field Separator
                'EPIC',  # Field 2: Sending Application
                'HOSPITAL',  # Field 3: Sending Facility
                'EHR_SYSTEM',  # Field 4: Receiving Application
                'HOSPITAL',  # Field 5: Receiving Facility
                timestamp,  # Field 6: Message Timestamp
                '',  # Field 7: Security
                ['ADT', 'A01', 'ADT_A01'],  # Field 8: Message Type
                message_id,  # Field 9: Message Control ID
                'P',  # Field 10: Processing ID
                '2.5'  # Field 11: Version ID
            ]
            message.append(hl7.Segment('MSH', msh_segment))
            
            # EVN - Event Type Segment
            evn_segment = [
                'EVN',  # Field 0: Segment ID
                'A01',  # Field 1: Event Type Code
                timestamp,  # Field 2: Event Date/Time
                '',  # Field 3: Event Date/Time Code
                '',  # Field 4: Event Reason Code
                patient_data.get('user_id', 'ADMIN'),  # Field 5: Operator ID
                '',  # Field 6: Event Occurred
                ''   # Field 7: Event Facility
            ]
            message.append(hl7.Segment('EVN', evn_segment))
            
            # PID - Patient Identification Segment
            pid_segment = [
                'PID',  # Field 0: Segment ID
                '1',  # Field 1: Set ID
                '',  # Field 2: Patient ID (External)
                [patient_data.get('mrn', 'UNKNOWN'), '', '', 'MR'],  # Field 3: Patient Identifier List
                '',  # Field 4: Alternate Patient ID
                [patient_data.get('last_name', ''), patient_data.get('first_name', ''), ''],  # Field 5: Patient Name
                '',  # Field 6: Mother's Maiden Name
                patient_data.get('dob', ''),  # Field 7: Date/Time of Birth
                patient_data.get('gender', 'U'),  # Field 8: Sex
                '',  # Field 9: Patient Alias
                '',  # Field 10: Race
                patient_data.get('address', ''),  # Field 11: Patient Address
                '',  # Field 12: County Code
                patient_data.get('phone', ''),  # Field 13: Phone Number - Home
                '',  # Field 14: Phone Number - Business
                '',  # Field 15: Primary Language
                '',  # Field 16: Marital Status
                '',  # Field 17: Religion
                '',  # Field 18: Patient Account Number
                patient_data.get('ssn', ''),  # Field 19: SSN Number - Patient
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
            
            # PV1 - Patient Visit Segment
            pv1_segment = [
                'PV1',  # Field 0: Segment ID
                '1',  # Field 1: Set ID
                'I',  # Field 2: Patient Class (I=Inpatient)
                [['ICU'], ['101'], ['01']],  # Field 3: Assigned Patient Location
                '',  # Field 4: Admission Type
                '',  # Field 5: Preadmit Number
                '',  # Field 6: Prior Patient Location
                [patient_data.get('attending_physician', ''), '', '', '', ''],  # Field 7: Attending Doctor
                '',  # Field 8: Referring Doctor
                '',  # Field 9: Consulting Doctor
                'MED',  # Field 10: Hospital Service
                '',  # Field 11: Temporary Location
                '',  # Field 12: Preadmit Test Indicator
                '',  # Field 13: Re-admission Indicator
                patient_data.get('admit_source', 'EMERGENCY'),  # Field 14: Admit Source
                '',  # Field 15: Ambulatory Status
                '',  # Field 16: VIP Indicator
                '',  # Field 17: Admitting Doctor
                '',  # Field 18: Patient Type
                patient_data.get('visit_number', ''),  # Field 19: Visit Number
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
                patient_data.get('admit_date', timestamp),  # Field 44: Admit Date/Time
                '',  # Field 45: Discharge Date/Time
                '',  # Field 46: Current Patient Balance
                '',  # Field 47: Total Charges
                '',  # Field 48: Total Adjustments
                '',  # Field 49: Total Payments
                '',  # Field 50: Alternate Visit ID
                '',  # Field 51: Visit Indicator
                '',  # Field 52: Other Healthcare Provider
                patient_data.get('account_number', '')  # Field 53: Service Episode Description
            ]
            message.append(hl7.Segment('PV1', pv1_segment))
            
            # NK1 - Next of Kin Segment
            nk1_segment = [
                'NK1',  # Field 0: Segment ID
                '1',  # Field 1: Set ID
                [patient_data.get('nok_name', ''), '', ''],  # Field 2: Name
                patient_data.get('nok_relationship', 'SPOUSE'),  # Field 3: Relationship
                patient_data.get('nok_address', ''),  # Field 4: Address
                patient_data.get('nok_phone', ''),  # Field 5: Phone Number
                '',  # Field 6: Business Phone Number
                '',  # Field 7: Contact Role
                '',  # Field 8: Start Date
                '',  # Field 9: End Date
                '',  # Field 10: Next of Kin Job Title
                '',  # Field 11: Next of Kin Job Code/Class
                '',  # Field 12: Next of Kin Employee Number
                '',  # Field 13: Organization Name
                '',  # Field 14: Marital Status
                '',  # Field 15: Administrative Sex
                '',  # Field 16: Date/Time of Birth
                '',  # Field 17: Living Dependency
                '',  # Field 18: Ambulatory Status
                '',  # Field 19: Citizenship
                '',  # Field 20: Primary Language
                '',  # Field 21: Living Arrangement
                '',  # Field 22: Publicity Code
                '',  # Field 23: Protection Indicator
                '',  # Field 24: Student Indicator
                '',  # Field 25: Religion
                '',  # Field 26: Mother's Maiden Name
                '',  # Field 27: Nationality
                '',  # Field 28: Ethnic Group
                '',  # Field 29: Contact Person's Name
                '',  # Field 30: Contact Person's Telephone Number
                '',  # Field 31: Contact Person's Address
                '',  # Field 32: Next of Kin Identifiers
                '',  # Field 33: Job Status
                '',  # Field 34: Race
                '',  # Field 35: Handicap
                '',  # Field 36: Contact Person Social Security Number
                '',  # Field 37: Next of Kin Birth Place
                '',  # Field 38: VIP Indicator
                patient_data.get('nok_priority', '1')  # Field 39: Next of Kin Contact Reason
            ]
            message.append(hl7.Segment('NK1', nk1_segment))
            
            # Convert message to string
            raw_message = str(message)
            
            return {
                "message_type": "ADT^A01",
                "message_id": message_id,
                "timestamp": timestamp,
                "raw_message": raw_message,
                "parsed_message": {
                    "msh": dict(message['MSH']),
                    "evn": dict(message['EVN']),
                    "pid": dict(message['PID']),
                    "pv1": dict(message['PV1']),
                    "nk1": dict(message['NK1'])
                },
                "patient_info": {
                    "name": f"{patient_data.get('first_name', '')} {patient_data.get('last_name', '')}",
                    "mrn": patient_data.get('mrn', 'UNKNOWN'),
                    "dob": patient_data.get('dob', ''),
                    "gender": patient_data.get('gender', 'U'),
                    "admit_date": patient_data.get('admit_date', timestamp)
                }
            }
        except Exception as e:
            logger.error(f"[HL7] Error creating ADT^A01 message with python-hl7: {str(e)}")
            # Fallback to simple string format
            message_id = str(uuid.uuid4())
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            
            msh = f"MSH|^~\\&|EPIC|HOSPITAL|EHR_SYSTEM|HOSPITAL|{timestamp}||ADT^A01^ADT_A01|{message_id}|P|2.5"
            evn = f"EVN|A01|{timestamp}|||{patient_data.get('user_id', 'ADMIN')}||"
            pid = f"PID|1||{patient_data.get('mrn', 'UNKNOWN')}^^^HOSPITAL^MR||{patient_data.get('last_name', '')}^{patient_data.get('first_name', '')}||{patient_data.get('dob', '')}|{patient_data.get('gender', 'U')}|||{patient_data.get('address', '')}||{patient_data.get('phone', '')}|||||{patient_data.get('ssn', '')}"
            pv1 = f"PV1|1|I|ICU^101^01|||{patient_data.get('attending_physician', '')}|||{patient_data.get('admit_source', 'EMERGENCY')}|||{patient_data.get('admit_date', timestamp)}|||||||||||||||||||{patient_data.get('visit_number', '')}|{patient_data.get('account_number', '')}"
            nk1 = f"NK1|1|{patient_data.get('nok_name', '')}|{patient_data.get('nok_relationship', 'SPOUSE')}|{patient_data.get('nok_address', '')}|{patient_data.get('nok_phone', '')}|||{patient_data.get('nok_priority', '1')}"
            
            hl7_message = f"{msh}\r{evn}\r{pid}\r{pv1}\r{nk1}"
            
            return {
                "message_type": "ADT^A01",
                "message_id": message_id,
                "timestamp": timestamp,
                "raw_message": hl7_message,
                "parsed_segments": {
                    "MSH": msh,
                    "EVN": evn,
                    "PID": pid,
                    "PV1": pv1,
                    "NK1": nk1
                },
                "patient_info": {
                    "name": f"{patient_data.get('first_name', '')} {patient_data.get('last_name', '')}",
                    "mrn": patient_data.get('mrn', 'UNKNOWN'),
                    "dob": patient_data.get('dob', ''),
                    "gender": patient_data.get('gender', 'U'),
                    "admit_date": patient_data.get('admit_date', timestamp)
                }
            }

    @staticmethod
    def create_oru_r01_message(observation_data):
        """Create HL7 ORU^R01 (Observation Result) message"""
        logger.info(f"[HL7] Creating ORU^R01 message for: {observation_data.get('test_name', 'Unknown')}")
        
        message_id = str(uuid.uuid4())
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        
        # MSH - Message Header
        msh = f"MSH|^~\\&|LAB_SYSTEM|HOSPITAL|EHR_SYSTEM|HOSPITAL|{timestamp}||ORU^R01^ORU_R01|{message_id}|P|2.5"
        
        # PID - Patient Identification
        pid = f"PID|1||{observation_data.get('mrn', 'UNKNOWN')}^^^HOSPITAL^MR||{observation_data.get('last_name', '')}^{observation_data.get('first_name', '')}||{observation_data.get('dob', '')}|{observation_data.get('gender', 'U')}"
        
        # OBR - Observation Request
        obr = f"OBR|1|{observation_data.get('order_number', '')}|{observation_data.get('filler_order_number', '')}||{observation_data.get('test_code', '')}^{observation_data.get('test_name', '')}|||{observation_data.get('specimen_datetime', timestamp)}|||{observation_data.get('collector', 'LAB_TECH')}||||||{observation_data.get('result_status', 'F')}|||{observation_data.get('result_datetime', timestamp)}||||||"
        
        # OBX - Observation Result
        obx = f"OBX|1|{observation_data.get('value_type', 'NM')}|{observation_data.get('test_code', '')}^{observation_data.get('test_name', '')}||{observation_data.get('result_value', '')}|{observation_data.get('units', '')}|{observation_data.get('reference_range', '')}||{observation_data.get('abnormal_flag', 'N')}|||{observation_data.get('result_datetime', timestamp)}|||{observation_data.get('method', 'AUTOMATED')}"
        
        hl7_message = f"{msh}\r{pid}\r{obr}\r{obx}"
        
        return {
            "message_type": "ORU^R01",
            "message_id": message_id,
            "timestamp": timestamp,
            "raw_message": hl7_message,
            "parsed_segments": {
                "MSH": msh,
                "PID": pid,
                "OBR": obr,
                "OBX": obx
            },
            "observation_info": {
                "test_name": observation_data.get('test_name', ''),
                "result_value": observation_data.get('result_value', ''),
                "units": observation_data.get('units', ''),
                "patient_name": f"{observation_data.get('first_name', '')} {observation_data.get('last_name', '')}",
                "mrn": observation_data.get('mrn', 'UNKNOWN'),
                "result_datetime": observation_data.get('result_datetime', timestamp)
            }
        }

    @staticmethod
    def parse_hl7_message(raw_message):
        """Parse HL7 message into structured format"""
        logger.info("[HL7] Parsing HL7 message")
        
        segments = raw_message.split('\r')
        parsed_message = {
            "segments": [],
            "message_type": "Unknown",
            "timestamp": datetime.now().isoformat()
        }
        
        for segment in segments:
            if segment.strip():
                fields = segment.split('|')
                segment_info = {
                    "segment_type": fields[0] if fields else "",
                    "fields": fields,
                    "raw_segment": segment
                }
                parsed_message["segments"].append(segment_info)
                
                # Extract message type from MSH segment
                if fields[0] == "MSH" and len(fields) > 8:
                    parsed_message["message_type"] = fields[8]
        
        return parsed_message

# In-memory storage for demo
hl7_messages = []

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "HL7 Microservice",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat()
    })

@app.route('/hl7/adt-a01', methods=['POST'])
def create_adt_a01():
    """Create ADT^A01 (Admit Patient) message"""
    try:
        patient_data = request.get_json()
        logger.info(f"[HL7] Creating ADT^A01 message: {patient_data}")
        
        message = HL7MessageProcessor.create_adt_a01_message(patient_data)
        hl7_messages.append(message)
        
        return jsonify({
            "success": True,
            "message": "ADT^A01 message created successfully",
            "hl7_message": message
        }), 201
        
    except Exception as e:
        logger.error(f"[HL7] Error creating ADT^A01: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

@app.route('/hl7/oru-r01', methods=['POST'])
def create_oru_r01():
    """Create ORU^R01 (Observation Result) message"""
    try:
        observation_data = request.get_json()
        logger.info(f"[HL7] Creating ORU^R01 message: {observation_data}")
        
        message = HL7MessageProcessor.create_oru_r01_message(observation_data)
        hl7_messages.append(message)
        
        return jsonify({
            "success": True,
            "message": "ORU^R01 message created successfully",
            "hl7_message": message
        }), 201
        
    except Exception as e:
        logger.error(f"[HL7] Error creating ORU^R01: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

@app.route('/hl7/parse', methods=['POST'])
def parse_hl7():
    """Parse raw HL7 message"""
    try:
        data = request.get_json()
        raw_message = data.get('raw_message', '')
        
        if not raw_message:
            return jsonify({
                "success": False,
                "error": "Raw message is required"
            }), 400
        
        parsed_message = HL7MessageProcessor.parse_hl7_message(raw_message)
        
        return jsonify({
            "success": True,
            "message": "HL7 message parsed successfully",
            "parsed_message": parsed_message
        })
        
    except Exception as e:
        logger.error(f"[HL7] Error parsing message: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

@app.route('/hl7/messages', methods=['GET'])
def get_hl7_messages():
    """Get all HL7 messages"""
    logger.info("[HL7] Retrieving all HL7 messages")
    
    return jsonify({
        "success": True,
        "total_messages": len(hl7_messages),
        "messages": hl7_messages
    })

@app.route('/hl7/demo-data', methods=['POST'])
def create_demo_hl7_messages():
    """Create demo HL7 messages"""
    logger.info("[HL7] Creating demo HL7 messages")
    
    try:
        # Demo ADT^A01 message
        adt_data = {
            "first_name": "John",
            "last_name": "Smith",
            "mrn": "123456789",
            "dob": "19850615",
            "gender": "M",
            "ssn": "123-45-6789",
            "address": "123 Main St^Boston^MA^02101",
            "phone": "555-0123",
            "nok_name": "Jane Smith",
            "nok_relationship": "SPOUSE",
            "nok_address": "123 Main St^Boston^MA^02101",
            "nok_phone": "555-0123",
            "attending_physician": "Johnson^Sarah^MD",
            "admit_source": "EMERGENCY",
            "visit_number": "V123456",
            "account_number": "A123456"
        }
        
        adt_message = HL7MessageProcessor.create_adt_a01_message(adt_data)
        hl7_messages.append(adt_message)
        
        # Demo ORU^R01 message
        oru_data = {
            "first_name": "John",
            "last_name": "Smith",
            "mrn": "123456789",
            "dob": "19850615",
            "gender": "M",
            "test_code": "1554-5",
            "test_name": "Glucose",
            "result_value": "95",
            "units": "mg/dL",
            "reference_range": "70-100",
            "abnormal_flag": "N",
            "order_number": "ORD123456",
            "filler_order_number": "FILL123456",
            "collector": "LAB_TECH",
            "result_status": "F",
            "method": "AUTOMATED"
        }
        
        oru_message = HL7MessageProcessor.create_oru_r01_message(oru_data)
        hl7_messages.append(oru_message)
        
        return jsonify({
            "success": True,
            "message": "Demo HL7 messages created successfully",
            "messages": [adt_message, oru_message]
        })
        
    except Exception as e:
        logger.error(f"[HL7] Error creating demo messages: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

if __name__ == '__main__':
    logger.info("Starting HL7 Microservice on port 5007")
    app.run(host='0.0.0.0', port=5007, debug=True)
