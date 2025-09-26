import React, { useState, useEffect } from 'react';
import './App.css';
import axios from 'axios';

const API_BASE_URL = 'http://localhost';

// Professional JSON Viewer Component
const JsonViewer = ({ value, title = "Data", collapsed = true }) => {
  const [isCollapsed, setIsCollapsed] = useState(collapsed);
  const jsonString = JSON.stringify(value, null, 2);
  
  return (
    <div className="json-viewer">
      <div className="json-header" onClick={() => setIsCollapsed(!isCollapsed)}>
        <span className="json-title">{title}</span>
        <span className="json-toggle">{isCollapsed ? '▼' : '▲'}</span>
      </div>
      {!isCollapsed && (
        <pre className="json-content">
          {jsonString}
        </pre>
      )}
    </div>
  );
};

// Professional Notification Component
const Notification = ({ notification, onClose }) => {
  useEffect(() => {
    const timer = setTimeout(() => onClose(notification.id), 5000);
    return () => clearTimeout(timer);
  }, [notification.id, onClose]);

  return (
    <div className={`notification ${notification.type}`}>
      <div className="notification-content">
        <span className="notification-message">{notification.message}</span>
        <button className="notification-close" onClick={() => onClose(notification.id)}>×</button>
      </div>
    </div>
  );
};

// Professional Status Badge Component
const StatusBadge = ({ status }) => {
  const getStatusClass = (status) => {
    switch (status?.toLowerCase()) {
      case 'admitted': return 'status-admitted';
      case 'discharged': return 'status-discharged';
      case 'transferred': return 'status-transferred';
      case 'outpatient': return 'status-outpatient';
      case 'scheduled': return 'status-scheduled';
      case 'confirmed': return 'status-confirmed';
      case 'completed': return 'status-completed';
      case 'cancelled': return 'status-cancelled';
      default: return 'status-default';
    }
  };

  return (
    <span className={`status-badge ${getStatusClass(status)}`}>
      {status || 'Unknown'}
    </span>
  );
};

function App() {
  // Core State
  const [activeView, setActiveView] = useState('login');
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(false);
  const [notifications, setNotifications] = useState([]);

  // Doctor Dashboard State
  const [patients, setPatients] = useState([]);
  const [appointments, setAppointments] = useState([]);
  const [hl7Messages, setHl7Messages] = useState([]);
  const [doctorTab, setDoctorTab] = useState('patients');
  const [selectedPatient, setSelectedPatient] = useState(null);
  const [showPatientDetail, setShowPatientDetail] = useState(false);
  const [showAddPatient, setShowAddPatient] = useState(false);

  // Patient Portal State
  const [doctors, setDoctors] = useState([]);
  const [patientAppointments, setPatientAppointments] = useState([]);
  const [patientRecords, setPatientRecords] = useState([]);
  const [fhirResources, setFhirResources] = useState([]);
  const [patientTab, setPatientTab] = useState('overview');
  const [showBookAppointment, setShowBookAppointment] = useState(false);

  // Form States
  const [patientForm, setPatientForm] = useState({
    firstName: '',
    lastName: '',
    mrn: '',
    dateOfBirth: '',
    gender: 'male',
    phone: '',
    email: '',
    address: '',
    city: '',
    state: '',
    postalCode: '',
    emergencyContactName: '',
    emergencyContactPhone: '',
    insuranceProvider: '',
    insuranceNumber: '',
    allergies: '',
    medications: '',
    medicalHistory: ''
  });

  const [appointmentForm, setAppointmentForm] = useState({
    doctorId: '',
    appointmentDate: '',
    appointmentType: 'consultation',
    notes: ''
  });

  const [loginForm, setLoginForm] = useState({
    username: '',
    password: ''
  });

  // Initialize system
  useEffect(() => {
    initializeSystem();
  }, []);

  const initializeSystem = async () => {
    try {
      setLoading(true);
      
      // Skip database initialization, just load initial data
      await loadInitialData();
      addNotification('System loaded successfully', 'success');
      
    } catch (error) {
      console.error('System initialization error:', error);
      addNotification('System ready for login', 'info');
    } finally {
      setLoading(false);
    }
  };

  const loadInitialData = async () => {
    try {
      // Load patients
      const patientsResponse = await axios.get(`${API_BASE_URL}:5010/patients`);
      setPatients(patientsResponse.data.patients || []);

      // Load doctors
      const doctorsResponse = await axios.get(`${API_BASE_URL}:5011/doctors`);
      setDoctors(doctorsResponse.data.doctors || []);

      // Load HL7 messages
      const hl7Response = await axios.get(`${API_BASE_URL}:5010/hl7-messages`);
      setHl7Messages(hl7Response.data.messages || []);

    } catch (error) {
      console.error('Error loading initial data:', error);
    }
  };

  const addNotification = (message, type = 'info') => {
    const notification = {
      id: Date.now(),
      message,
      type,
      timestamp: new Date()
    };
    setNotifications(prev => [...prev, notification]);
  };

  const removeNotification = (id) => {
    setNotifications(prev => prev.filter(n => n.id !== id));
  };

  // Login functionality
  const handleLogin = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const response = await axios.post(`${API_BASE_URL}:5001/login`, loginForm);
      
      if (response.data.success) {
        setUser(response.data.user);
        setActiveView(response.data.user.role);
        addNotification(`Welcome, ${response.data.user.first_name} ${response.data.user.last_name}`, 'success');
        
        // Load user-specific data
        if (response.data.user.role === 'doctor') {
          await loadDoctorData(response.data.user.id);
        } else if (response.data.user.role === 'patient') {
          await loadPatientData(response.data.user.id);
        }
      } else {
        addNotification('Login failed: Invalid credentials', 'error');
      }
    } catch (error) {
      console.error('Login error:', error);
      addNotification('Login failed: Service unavailable', 'error');
    } finally {
      setLoading(false);
    }
  };

  const loadDoctorData = async (doctorId) => {
    try {
      // Load appointments for doctor
      const appointmentsResponse = await axios.get(`${API_BASE_URL}:5010/appointments?doctor_id=${doctorId}`);
      setAppointments(appointmentsResponse.data.appointments || []);
    } catch (error) {
      console.error('Error loading doctor data:', error);
    }
  };

  const loadPatientData = async (patientId) => {
    try {
      // Load doctors list for appointment booking
      const doctorsResponse = await axios.get(`${API_BASE_URL}:5011/doctors`);
      setDoctors(doctorsResponse.data.doctors || []);

      // Load patient appointments
      const appointmentsResponse = await axios.get(`${API_BASE_URL}:5011/patient/${patientId}/appointments`);
      setPatientAppointments(appointmentsResponse.data.appointments || []);

      // Load patient medical records
      const recordsResponse = await axios.get(`${API_BASE_URL}:5011/patient/${patientId}/medical-records`);
      setPatientRecords(recordsResponse.data.medical_records || []);

      // FHIR resources removed from patient portal

    } catch (error) {
      console.error('Error loading patient data:', error);
    }
  };

  // Patient management functions
  const addPatient = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const patientData = {
        first_name: patientForm.firstName,
        last_name: patientForm.lastName,
        date_of_birth: patientForm.dateOfBirth,
        gender: patientForm.gender,
        phone: patientForm.phone,
        email: patientForm.email,
        address: patientForm.address,
        city: patientForm.city,
        state: patientForm.state,
        postal_code: patientForm.postalCode,
        emergency_contact_name: patientForm.emergencyContact,
        emergency_contact_phone: patientForm.emergencyPhone,
        insurance_provider: patientForm.insuranceId,
        insurance_number: patientForm.insuranceId,
        username: patientForm.email,
        password: 'temp123',
        mrn: `MRN${Date.now()}`,
        allergies: 'None known',
        medications: 'None',
        medical_history: 'No significant medical history',
        doctor_id: user.id,
        doctor_username: user.username,
        doctor_license: user.license_number,
        doctor_last_name: user.last_name
      };

      const response = await axios.post(`${API_BASE_URL}:5010/patients`, patientData);
      
      if (response.data.success) {
        setPatients(prev => [response.data.patient, ...prev]);
        setHl7Messages(prev => [response.data.hl7_message, ...prev]);
        addNotification(`Patient ${patientForm.firstName} ${patientForm.lastName} added successfully`, 'success');
        setShowAddPatient(false);
        resetPatientForm();
      } else {
        addNotification('Failed to add patient', 'error');
      }
    } catch (error) {
      console.error('Add patient error:', error);
      addNotification('Failed to add patient: Service unavailable', 'error');
    } finally {
      setLoading(false);
    }
  };

  const updatePatientStatus = async (patientId, newStatus) => {
    try {
      const response = await axios.put(`${API_BASE_URL}:5010/patients/${patientId}/status`, {
        status: newStatus,
        doctor_id: user.id,
        doctor_username: user.username,
        doctor_license: user.license_number,
        doctor_last_name: user.last_name
      });

      if (response.data.success) {
        setPatients(prev => prev.map(p => 
          p.id === patientId 
            ? { ...p, admission_status: newStatus, updated_at: new Date().toISOString() }
            : p
        ));
        setHl7Messages(prev => [response.data.hl7_message, ...prev]);
        addNotification(`Patient status updated to ${newStatus}`, 'success');
      }
    } catch (error) {
      console.error('Update status error:', error);
      addNotification('Failed to update patient status', 'error');
    }
  };

  const deletePatient = async (patientId) => {
    if (!window.confirm('Are you sure you want to deactivate this patient?')) return;

    try {
      const response = await axios.delete(`${API_BASE_URL}:5010/patients/${patientId}`, {
        data: {
          doctor_id: user.id,
          doctor_username: user.username,
          doctor_license: user.license_number,
          doctor_last_name: user.last_name
        }
      });

      if (response.data.success) {
        setPatients(prev => prev.filter(p => p.id !== patientId));
        setHl7Messages(prev => [response.data.hl7_message, ...prev]);
        addNotification('Patient deactivated successfully', 'success');
      }
    } catch (error) {
      console.error('Delete patient error:', error);
      addNotification('Failed to delete patient', 'error');
    }
  };

  const bookAppointment = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const response = await axios.post(`${API_BASE_URL}:5011/appointments/book`, {
        patient_id: user.id,
        doctor_id: appointmentForm.doctorId,
        appointment_date: appointmentForm.appointmentDate,
        appointment_type: appointmentForm.appointmentType,
        notes: appointmentForm.notes
      });

      if (response.data.success) {
        setPatientAppointments(prev => [response.data.appointment, ...prev]);
        addNotification('Appointment booked successfully', 'success');
        setShowBookAppointment(false);
        resetAppointmentForm();
      } else {
        addNotification('Failed to book appointment', 'error');
      }
    } catch (error) {
      console.error('Book appointment error:', error);
      const errorMessage = error.response?.data?.error || error.message || 'Service unavailable';
      addNotification(`Failed to book appointment: ${errorMessage}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  const deletePatientAppointment = async (appointmentId) => {
    if (!window.confirm('Are you sure you want to cancel this appointment?')) {
      return;
    }

    try {
      const response = await axios.delete(`${API_BASE_URL}:5011/appointments/${appointmentId}`, {
        data: { patient_id: user.id }
      });

      if (response.data.success) {
        setPatientAppointments(prev => prev.filter(apt => apt.id !== appointmentId));
        addNotification('Appointment cancelled successfully', 'success');
      } else {
        addNotification('Failed to cancel appointment', 'error');
      }
    } catch (error) {
      console.error('Delete appointment error:', error);
      const errorMessage = error.response?.data?.error || error.message || 'Service unavailable';
      addNotification(`Failed to cancel appointment: ${errorMessage}`, 'error');
    }
  };

  const deleteDoctorAppointment = async (appointmentId) => {
    if (!window.confirm('Are you sure you want to cancel this appointment?')) {
      return;
    }

    try {
      const response = await axios.delete(`${API_BASE_URL}:5010/appointments/${appointmentId}`, {
        data: { doctor_id: user.id }
      });

      if (response.data.success) {
        setAppointments(prev => prev.filter(apt => apt.id !== appointmentId));
        addNotification('Appointment cancelled successfully', 'success');
      } else {
        addNotification('Failed to cancel appointment', 'error');
      }
    } catch (error) {
      console.error('Delete appointment error:', error);
      const errorMessage = error.response?.data?.error || error.message || 'Service unavailable';
      addNotification(`Failed to cancel appointment: ${errorMessage}`, 'error');
    }
  };

  const resetPatientForm = () => {
    setPatientForm({
      firstName: '',
      lastName: '',
      mrn: '',
      dateOfBirth: '',
      gender: 'male',
      phone: '',
      email: '',
      address: '',
      city: '',
      state: '',
      postalCode: '',
      emergencyContactName: '',
      emergencyContactPhone: '',
      insuranceProvider: '',
      insuranceNumber: '',
      allergies: '',
      medications: '',
      medicalHistory: ''
    });
  };

  const resetAppointmentForm = () => {
    setAppointmentForm({
      doctorId: '',
      appointmentDate: '',
      appointmentType: 'consultation',
      notes: ''
    });
  };

  const viewPatientDetail = async (patient) => {
    setSelectedPatient(patient);
    setShowPatientDetail(true);
    
    try {
      // Fetch detailed patient information
      const response = await axios.get(`${API_BASE_URL}:5011/patient/${patient.id}/info`);
      if (response.data.success) {
        setSelectedPatient({ ...patient, ...response.data.patient });
      }
    } catch (error) {
      console.error('Error fetching patient details:', error);
    }
  };

  const logout = () => {
    setUser(null);
    setActiveView('login');
    setPatients([]);
    setAppointments([]);
    setDoctors([]);
    setPatientAppointments([]);
    setPatientRecords([]);
    setFhirResources([]);
    setHl7Messages([]);
    addNotification('Logged out successfully', 'info');
  };

  // Professional Login Screen
  const renderLoginScreen = () => (
    <div className="login-container">
      <div className="login-card">
        <div className="login-header">
          <h1 className="login-title">Healthcare EHR System</h1>
          <p className="login-subtitle">Professional Healthcare Management Platform</p>
        </div>
        
        <form onSubmit={handleLogin} className="login-form">
          <div className="form-group">
            <label htmlFor="username">Username</label>
            <input
              type="text"
              id="username"
              value={loginForm.username}
              onChange={(e) => setLoginForm({...loginForm, username: e.target.value})}
              placeholder="Enter your username"
              required
            />
          </div>
          
          <div className="form-group">
            <label htmlFor="password">Password</label>
            <input
              type="password"
              id="password"
              value={loginForm.password}
              onChange={(e) => setLoginForm({...loginForm, password: e.target.value})}
              placeholder="Enter your password"
              required
            />
          </div>
          
          <button type="submit" className="login-button" disabled={loading}>
            {loading ? 'Signing In...' : 'Sign In'}
          </button>
        </form>
        
        <div className="login-demo">
          <p>Demo Credentials:</p>
          <p><strong>Doctor:</strong> dr_smith / doc123</p>
          <p><strong>Patient:</strong> patient1 / pat123</p>
        </div>
      </div>
    </div>
  );

  // Professional Doctor Dashboard
  const renderDoctorDashboard = () => (
    <div className="dashboard-container">
      <header className="dashboard-header">
        <div className="header-left">
          <h1>Healthcare EHR System</h1>
          <span className="user-info">
            Dr. {user.first_name} {user.last_name} | {user.specialization}
          </span>
        </div>
        <div className="header-right">
          <button className="logout-button" onClick={logout}>Logout</button>
        </div>
      </header>

      <nav className="dashboard-nav">
        <button 
          className={`nav-item ${doctorTab === 'patients' ? 'active' : ''}`}
          onClick={() => setDoctorTab('patients')}
        >
          Patients
        </button>
        <button 
          className={`nav-item ${doctorTab === 'appointments' ? 'active' : ''}`}
          onClick={() => setDoctorTab('appointments')}
        >
          Appointments
        </button>
        <button 
          className={`nav-item ${doctorTab === 'interoperability' ? 'active' : ''}`}
          onClick={() => setDoctorTab('interoperability')}
        >
          HL7 Messages
        </button>
      </nav>

      <main className="dashboard-main">
        {doctorTab === 'patients' && renderPatientsTab()}
        {doctorTab === 'appointments' && renderAppointmentsTab()}
        {doctorTab === 'interoperability' && renderInteroperabilityTab()}
      </main>

      {showPatientDetail && selectedPatient && renderPatientDetailModal()}
      {showAddPatient && renderAddPatientModal()}
    </div>
  );

  // Professional Patient Portal
  const renderPatientPortal = () => (
    <div className="dashboard-container">
      <header className="dashboard-header">
        <div className="header-left">
          <h1>Patient Portal</h1>
          <span className="user-info">
            {user.first_name} {user.last_name} | Patient
          </span>
        </div>
        <div className="header-right">
          <button className="logout-button" onClick={logout}>Logout</button>
        </div>
      </header>

      <nav className="dashboard-nav">
        <button 
          className={`nav-item ${patientTab === 'overview' ? 'active' : ''}`}
          onClick={() => setPatientTab('overview')}
        >
          Overview
        </button>
        <button 
          className={`nav-item ${patientTab === 'appointments' ? 'active' : ''}`}
          onClick={() => setPatientTab('appointments')}
        >
          My Appointments
        </button>
        <button 
          className={`nav-item ${patientTab === 'records' ? 'active' : ''}`}
          onClick={() => setPatientTab('records')}
        >
          Medical Records
        </button>
      </nav>

      <main className="dashboard-main">
        {patientTab === 'overview' && renderPatientOverview()}
        {patientTab === 'appointments' && renderPatientAppointments()}
        {patientTab === 'records' && renderPatientRecords()}
      </main>

      {showBookAppointment && renderBookAppointmentModal()}
    </div>
  );

  // Patients Tab
  const renderPatientsTab = () => (
    <div className="patients-tab">
      <div className="tab-header">
        <h2>Patient Management</h2>
        <button className="primary-button" onClick={() => setShowAddPatient(true)}>
          Add New Patient
        </button>
      </div>

      <div className="patients-table-container">
        <table className="patients-table">
          <thead>
            <tr>
              <th>MRN</th>
              <th>Name</th>
              <th>Status</th>
              <th>Primary Physician</th>
              <th>Phone</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {patients.map(patient => (
              <tr key={patient.id}>
                <td>{patient.mrn}</td>
                <td>{patient.first_name} {patient.last_name}</td>
                <td><StatusBadge status={patient.admission_status} /></td>
                <td>{patient.doctor_first_name || 'Unknown'} {patient.doctor_last_name || 'Doctor'}</td>
                <td>{patient.phone}</td>
                <td>
                  <div className="action-buttons">
                    <button 
                      className="view-button"
                      onClick={() => viewPatientDetail(patient)}
                    >
                      View
                    </button>
                    <select 
                      className="status-select"
                      value={patient.admission_status}
                      onChange={(e) => updatePatientStatus(patient.id, e.target.value)}
                    >
                      <option value="outpatient">Outpatient</option>
                      <option value="admitted">Admit</option>
                      <option value="discharged">Discharge</option>
                      <option value="transferred">Transfer</option>
                    </select>
                    <button 
                      className="delete-button"
                      onClick={() => deletePatient(patient.id)}
                    >
                      Deactivate
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );

  // Appointments Tab
  const renderAppointmentsTab = () => (
    <div className="appointments-tab">
      <div className="tab-header">
        <h2>My Appointments</h2>
      </div>

      <div className="appointments-grid">
        {appointments.filter(appointment => appointment && appointment.id).map(appointment => (
          <div key={appointment.id} className="appointment-card">
            <div className="appointment-header">
              <h3>{appointment.patient_first_name} {appointment.patient_last_name}</h3>
              <StatusBadge status={appointment.status} />
            </div>
            <div className="appointment-details">
              <p><strong>Date:</strong> {new Date(appointment.appointment_date).toLocaleDateString()}</p>
              <p><strong>Time:</strong> {new Date(appointment.appointment_date).toLocaleTimeString()}</p>
              <p><strong>Type:</strong> {appointment.appointment_type}</p>
              <p><strong>MRN:</strong> {appointment.mrn}</p>
              {appointment.notes && <p><strong>Notes:</strong> {appointment.notes}</p>}
            </div>
            <div className="appointment-actions">
              <button 
                className="delete-button"
                onClick={() => deleteDoctorAppointment(appointment.id)}
                title="Cancel Appointment"
              >
                Cancel
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );

  // Interoperability Tab
  const renderInteroperabilityTab = () => (
    <div className="interoperability-tab">
      <div className="tab-header">
        <h2>HL7 v2 Messages</h2>
      </div>

      <div className="hl7-messages-container">
        {hl7Messages.filter(message => message && message.message_type).map(message => (
          <div key={message.id || message.message_id || Math.random()} className="hl7-message-card">
            <div className="message-header">
              <span className="message-type">{message.message_type || 'Unknown'}</span>
              <span className="message-timestamp">
                {message.created_at ? new Date(message.created_at).toLocaleString() : 'Unknown time'}
              </span>
            </div>
            <div className="message-content">
              <p><strong>Patient:</strong> {message.patient_first_name || 'Unknown'} {message.patient_last_name || ''}</p>
              <p><strong>Doctor:</strong> Dr. {message.doctor_first_name || 'Unknown'} {message.doctor_last_name || ''}</p>
              <p><strong>Status:</strong> <StatusBadge status={message.status || 'unknown'} /></p>
              <JsonViewer value={message.raw_message || message.message || 'No message content'} title="HL7 Message" />
            </div>
          </div>
        ))}
        {hl7Messages.length === 0 && (
          <div className="no-messages">No HL7 messages available yet.</div>
        )}
      </div>
    </div>
  );

  // Patient Overview
  const renderPatientOverview = () => (
    <div className="patient-overview">
      <div className="overview-cards">
        <div className="overview-card">
          <h3>Total Appointments</h3>
          <div className="card-number">{patientAppointments.length}</div>
        </div>
        <div className="overview-card">
          <h3>Medical Records</h3>
          <div className="card-number">{patientRecords.length}</div>
        </div>
      </div>

      <div className="overview-actions">
        <button className="primary-button" onClick={() => setShowBookAppointment(true)}>
          Book New Appointment
        </button>
      </div>
    </div>
  );

  // Patient Appointments
  const renderPatientAppointments = () => {
    console.log('Patient appointments data:', patientAppointments);
    return (
      <div className="patient-appointments">
        <div className="tab-header">
          <h2>My Appointments</h2>
          <button className="primary-button" onClick={() => setShowBookAppointment(true)}>
            Book Appointment
          </button>
        </div>

        <div className="appointments-list">
        {patientAppointments.filter(appointment => 
          appointment && 
          appointment.id && 
          typeof appointment === 'object'
        ).map(appointment => (
          <div key={appointment.id} className="appointment-item">
            <div className="appointment-info">
              <h3>Dr. {appointment.doctor_first_name || 'Unknown'} {appointment.doctor_last_name || 'Doctor'}</h3>
              <p><strong>Specialization:</strong> {appointment.specialization || 'General Practice'}</p>
              <p><strong>Date:</strong> {appointment.appointment_date ? new Date(appointment.appointment_date).toLocaleDateString() : 'N/A'}</p>
              <p><strong>Time:</strong> {appointment.appointment_date ? new Date(appointment.appointment_date).toLocaleTimeString() : 'N/A'}</p>
              <p><strong>Type:</strong> {appointment.appointment_type || 'N/A'}</p>
              <StatusBadge status={appointment.status || 'unknown'} />
            </div>
            <div className="appointment-actions">
              <button 
                className="delete-button"
                onClick={() => deletePatientAppointment(appointment.id)}
                title="Cancel Appointment"
              >
                Cancel
              </button>
            </div>
          </div>
        ))}
        </div>
      </div>
    );
  };

  // Patient Records
  const renderPatientRecords = () => (
    <div className="patient-records">
      <div className="tab-header">
        <h2>Medical Records</h2>
      </div>

      <div className="records-list">
        {patientRecords.map(record => (
          <div key={record.id} className="record-item">
            <div className="record-header">
              <h3>{record.title}</h3>
              <span className="record-type">{record.record_type}</span>
            </div>
            <div className="record-content">
              <p><strong>Date:</strong> {new Date(record.created_at).toLocaleDateString()}</p>
              <p><strong>Doctor:</strong> Dr. {record.doctor_first_name || 'Unknown'} {record.doctor_last_name || 'Doctor'}</p>
              <p><strong>Description:</strong> {record.description}</p>
              {record.data && <JsonViewer value={record.data} title="Additional Data" />}
            </div>
          </div>
        ))}
      </div>
    </div>
  );


  // Patient Detail Modal
  const renderPatientDetailModal = () => (
    <div className="modal-overlay" onClick={() => setShowPatientDetail(false)}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>Patient Details</h2>
          <button className="modal-close" onClick={() => setShowPatientDetail(false)}>×</button>
        </div>
        
        <div className="modal-body">
          <div className="patient-detail-grid">
            <div className="detail-section">
              <h3>Personal Information</h3>
              <div className="detail-item">
                <label>Name:</label>
                <span>{selectedPatient.first_name} {selectedPatient.last_name}</span>
              </div>
              <div className="detail-item">
                <label>MRN:</label>
                <span>{selectedPatient.mrn}</span>
              </div>
              <div className="detail-item">
                <label>Date of Birth:</label>
                <span>{selectedPatient.date_of_birth}</span>
              </div>
              <div className="detail-item">
                <label>Gender:</label>
                <span>{selectedPatient.gender}</span>
              </div>
              <div className="detail-item">
                <label>Phone:</label>
                <span>{selectedPatient.phone}</span>
              </div>
              <div className="detail-item">
                <label>Email:</label>
                <span>{selectedPatient.email}</span>
              </div>
            </div>

            <div className="detail-section">
              <h3>Medical Information</h3>
              <div className="detail-item">
                <label>Status:</label>
                <StatusBadge status={selectedPatient.admission_status} />
              </div>
              <div className="detail-item">
                <label>Primary Physician:</label>
                <span>Dr. {selectedPatient.doctor_first_name || 'Unknown'} {selectedPatient.doctor_last_name || 'Doctor'}</span>
              </div>
              <div className="detail-item">
                <label>Allergies:</label>
                <span>{selectedPatient.allergies || 'None known'}</span>
              </div>
              <div className="detail-item">
                <label>Medications:</label>
                <span>{selectedPatient.medications || 'None'}</span>
              </div>
              <div className="detail-item">
                <label>Medical History:</label>
                <span>{selectedPatient.medical_history || 'None'}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );

  // Add Patient Modal
  const renderAddPatientModal = () => (
    <div className="modal-overlay" onClick={() => setShowAddPatient(false)}>
      <div className="modal-content large" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>Add New Patient</h2>
          <button className="modal-close" onClick={() => setShowAddPatient(false)}>×</button>
        </div>
        
        <form onSubmit={addPatient} className="modal-body">
          <div className="form-grid">
            <div className="form-group">
              <label>First Name *</label>
              <input
                type="text"
                value={patientForm.firstName}
                onChange={(e) => setPatientForm({...patientForm, firstName: e.target.value})}
                required
              />
            </div>
            <div className="form-group">
              <label>Last Name *</label>
              <input
                type="text"
                value={patientForm.lastName}
                onChange={(e) => setPatientForm({...patientForm, lastName: e.target.value})}
                required
              />
            </div>
            <div className="form-group">
              <label>MRN *</label>
              <input
                type="text"
                value={patientForm.mrn}
                onChange={(e) => setPatientForm({...patientForm, mrn: e.target.value})}
                required
              />
            </div>
            <div className="form-group">
              <label>Date of Birth *</label>
              <input
                type="date"
                value={patientForm.dateOfBirth}
                onChange={(e) => setPatientForm({...patientForm, dateOfBirth: e.target.value})}
                required
              />
            </div>
            <div className="form-group">
              <label>Gender *</label>
              <select
                value={patientForm.gender}
                onChange={(e) => setPatientForm({...patientForm, gender: e.target.value})}
                required
              >
                <option value="male">Male</option>
                <option value="female">Female</option>
                <option value="other">Other</option>
              </select>
            </div>
            <div className="form-group">
              <label>Phone *</label>
              <input
                type="tel"
                value={patientForm.phone}
                onChange={(e) => setPatientForm({...patientForm, phone: e.target.value})}
                required
              />
            </div>
            <div className="form-group">
              <label>Email *</label>
              <input
                type="email"
                value={patientForm.email}
                onChange={(e) => setPatientForm({...patientForm, email: e.target.value})}
                required
              />
            </div>
            <div className="form-group">
              <label>Address</label>
              <input
                type="text"
                value={patientForm.address}
                onChange={(e) => setPatientForm({...patientForm, address: e.target.value})}
              />
            </div>
            <div className="form-group">
              <label>City</label>
              <input
                type="text"
                value={patientForm.city}
                onChange={(e) => setPatientForm({...patientForm, city: e.target.value})}
              />
            </div>
            <div className="form-group">
              <label>State</label>
              <input
                type="text"
                value={patientForm.state}
                onChange={(e) => setPatientForm({...patientForm, state: e.target.value})}
              />
            </div>
            <div className="form-group">
              <label>Postal Code</label>
              <input
                type="text"
                value={patientForm.postalCode}
                onChange={(e) => setPatientForm({...patientForm, postalCode: e.target.value})}
              />
            </div>
            <div className="form-group">
              <label>Emergency Contact Name</label>
              <input
                type="text"
                value={patientForm.emergencyContactName}
                onChange={(e) => setPatientForm({...patientForm, emergencyContactName: e.target.value})}
              />
            </div>
            <div className="form-group">
              <label>Emergency Contact Phone</label>
              <input
                type="tel"
                value={patientForm.emergencyContactPhone}
                onChange={(e) => setPatientForm({...patientForm, emergencyContactPhone: e.target.value})}
              />
            </div>
            <div className="form-group">
              <label>Insurance Provider</label>
              <input
                type="text"
                value={patientForm.insuranceProvider}
                onChange={(e) => setPatientForm({...patientForm, insuranceProvider: e.target.value})}
              />
            </div>
            <div className="form-group">
              <label>Insurance Number</label>
              <input
                type="text"
                value={patientForm.insuranceNumber}
                onChange={(e) => setPatientForm({...patientForm, insuranceNumber: e.target.value})}
              />
            </div>
          </div>
          
          <div className="form-group full-width">
            <label>Allergies</label>
            <textarea
              value={patientForm.allergies}
              onChange={(e) => setPatientForm({...patientForm, allergies: e.target.value})}
              rows="3"
            />
          </div>
          
          <div className="form-group full-width">
            <label>Current Medications</label>
            <textarea
              value={patientForm.medications}
              onChange={(e) => setPatientForm({...patientForm, medications: e.target.value})}
              rows="3"
            />
          </div>
          
          <div className="form-group full-width">
            <label>Medical History</label>
            <textarea
              value={patientForm.medicalHistory}
              onChange={(e) => setPatientForm({...patientForm, medicalHistory: e.target.value})}
              rows="3"
            />
          </div>
          
          <div className="modal-actions">
            <button type="button" className="secondary-button" onClick={() => setShowAddPatient(false)}>
              Cancel
            </button>
            <button type="submit" className="primary-button" disabled={loading}>
              {loading ? 'Adding Patient...' : 'Add Patient'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );

  // Book Appointment Modal
  const renderBookAppointmentModal = () => (
    <div className="modal-overlay" onClick={() => setShowBookAppointment(false)}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>Book Appointment</h2>
          <button className="modal-close" onClick={() => setShowBookAppointment(false)}>×</button>
        </div>
        
        <form onSubmit={bookAppointment} className="modal-body">
          <div className="form-group">
            <label>Doctor *</label>
            <select
              value={appointmentForm.doctorId}
              onChange={(e) => setAppointmentForm({...appointmentForm, doctorId: e.target.value})}
              required
            >
              <option value="">Select a doctor</option>
              {doctors.map(doctor => (
                <option key={doctor.id} value={doctor.id}>
                  Dr. {doctor.first_name} {doctor.last_name} - {doctor.specialization}
                </option>
              ))}
            </select>
          </div>
          
          <div className="form-group">
            <label>Date & Time *</label>
            <input
              type="datetime-local"
              value={appointmentForm.appointmentDate}
              onChange={(e) => setAppointmentForm({...appointmentForm, appointmentDate: e.target.value})}
              required
            />
          </div>
          
          <div className="form-group">
            <label>Appointment Type *</label>
            <select
              value={appointmentForm.appointmentType}
              onChange={(e) => setAppointmentForm({...appointmentForm, appointmentType: e.target.value})}
              required
            >
              <option value="consultation">Consultation</option>
              <option value="follow_up">Follow-up</option>
              <option value="emergency">Emergency</option>
              <option value="routine_checkup">Routine Checkup</option>
              <option value="specialist_visit">Specialist Visit</option>
            </select>
          </div>
          
          <div className="form-group">
            <label>Notes</label>
            <textarea
              value={appointmentForm.notes}
              onChange={(e) => setAppointmentForm({...appointmentForm, notes: e.target.value})}
              rows="3"
            />
          </div>
          
          <div className="modal-actions">
            <button type="button" className="secondary-button" onClick={() => setShowBookAppointment(false)}>
              Cancel
            </button>
            <button type="submit" className="primary-button" disabled={loading}>
              {loading ? 'Booking...' : 'Book Appointment'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );

  return (
    <div className="app">
      {notifications.map(notification => (
        <Notification
          key={notification.id}
          notification={notification}
          onClose={removeNotification}
        />
      ))}
      
      {loading && (
        <div className="loading-overlay">
          <div className="loading-spinner">Loading...</div>
        </div>
      )}
      
      {activeView === 'login' && renderLoginScreen()}
      {activeView === 'doctor' && renderDoctorDashboard()}
      {activeView === 'patient' && renderPatientPortal()}
    </div>
  );
}

export default App;