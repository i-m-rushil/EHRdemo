# Professional Healthcare EHR System

A comprehensive Electronic Health Record system with HL7 v2 and FHIR interoperability, featuring Epic/Cerner-style professional UI.

## 🚀 Quick Start

### Prerequisites
- Node.js, Python 3.8+, MariaDB/MySQL
- Database: localhost:3306, user: root, password: root

### Windows
```bash
start_all_services.bat
```

### Linux/macOS
```bash
chmod +x start_all_services.sh
./start_all_services.sh
```

## 🎯 Demo Credentials
- **Doctor:** dr_smith / doc123
- **Patient:** patient1 / pat123

## 🏗️ Architecture

### Microservices (HL7 v2 for Doctors, FHIR for Patients)
- **Database Init** (5009) - Schema & sample data
- **Login Service** (5001) - Authentication
- **Patient Management** (5010) - Doctor CRUD with HL7
- **Patient Portal** (5011) - Patient features with FHIR
- **FHIR Service** (5006) - FHIR R4 resources
- **HL7 Service** (5007) - HL7 v2 messaging
- **EHR Integration** (5008) - External EHR systems

### Frontend Features
- **Doctor Dashboard:** Patient management, status updates, HL7 logging
- **Patient Portal:** Appointment booking, medical records, FHIR resources
- **Professional UI:** Epic/Cerner-style design without emojis

## 🔌 Key Endpoints
- `POST /patients` - Add patient (triggers ADT^A01)
- `PUT /patients/{id}/status` - Update status (ADT^A01/A02/A03)
- `POST /appointments/book` - Book appointment (FHIR)
- `GET /patient/{id}/fhir-resources` - Get FHIR data

## 📊 Database
Auto-creates `ehrsample` database with:
- Users (doctors, patients, admin)
- Patients with medical info
- Appointments and medical records
- HL7 message audit trail
- FHIR resource storage

## 🧪 Testing
1. Initialize database: `POST http://localhost:5009/init`
2. Login with demo credentials
3. Add patients and update statuses (check HL7 messages)
4. Book appointments as patient (check FHIR resources)

## 🎨 UI Features
- Professional healthcare interface
- Responsive design
- Real-time notifications
- Modal dialogs for data entry
- Status badges and indicators
- JSON viewers for technical data

Built for healthcare interoperability demonstration.