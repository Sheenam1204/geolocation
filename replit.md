# Field Workforce Attendance System

## Overview

This is a geolocation-based field workforce attendance tracking system built with Streamlit and SQLAlchemy. The application enables employees to check in/out using GPS coordinates, validates their location against assigned work sites using geofencing, and provides administrative oversight through dashboards, alerts, and AI-powered analytics. The system supports role-based access with both field worker and admin interfaces.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture

**Framework**: Streamlit web application with multi-page navigation
- **Authentication System**: Session-based authentication stored in Streamlit session state (`st.session_state`)
- **Role-Based UI**: Dynamic page rendering based on user role (field_worker vs admin)
- **Page Structure**: Modular design with separate Python files for each feature (employee_checkin.py, admin_dashboard.py, etc.)
- **Interactive Components**: Forms, data tables (pandas DataFrames), maps (Folium), date pickers, and metric displays

**Rationale**: Streamlit provides rapid development for data-driven applications with minimal frontend code. The modular page structure allows easy feature addition and maintenance.

### Backend Architecture

**Database ORM**: SQLAlchemy with declarative base models
- **Session Management**: SQLAlchemy SessionLocal factory pattern for database connections
- **Core Models**:
  - `Employee`: User accounts with roles, credentials, and location assignments
  - `WorkLocation`: Geofenced work sites with coordinates and radius
  - `AttendanceRecord`: Check-in/out events with GPS coordinates and timestamps
  - `Alert`: Notification system for attendance anomalies

**Business Logic Layer**: Utility functions in utils.py handle:
- Password hashing/verification using bcrypt
- Geofencing calculations using geopy.distance.geodesic
- CRUD operations for employees, locations, and attendance records
- Alert generation for policy violations

**Rationale**: SQLAlchemy provides database abstraction and relationship management. Separating business logic into utils.py promotes code reuse across different UI pages.

### Data Storage

**Database**: PostgreSQL (via SQLAlchemy)
- Environment variable `DATABASE_URL` determines connection string
- Schema includes foreign key relationships (Employee → WorkLocation, AttendanceRecord → Employee/WorkLocation)
- Timestamps use UTC (datetime.utcnow) with timezone support via pytz
- Eager loading via `joinedload()` prevents DetachedInstanceError when accessing relationships

**Rationale**: PostgreSQL provides robust production-grade database with ACID compliance, suitable for enterprise workforce applications. SQLAlchemy ORM provides clean abstraction and relationship management.

### Authentication & Authorization

**Authentication**: Username/password with bcrypt hashing
- Passwords hashed with bcrypt.gensalt() using adaptive salt
- Backwards-compatible verification supports legacy SHA-256 hashes
- Automatic password upgrade: legacy hashes rehashed to bcrypt on next successful login
- Login flow stores authenticated user in session state
- No session expiration implemented (relies on browser session)

**Authorization**: Role-based access control
- Two roles: "field_worker" and "admin"
- UI pages conditionally rendered based on st.session_state.role
- Admin pages: admin_dashboard.py, manage_employees.py, manage_locations.py, attendance_records.py, alerts.py
- Worker pages: employee_checkin.py, my_attendance.py, my_profile.py

**Rationale**: Simple role-based system suitable for hierarchical workforce management. Bcrypt provides industry-standard password security.

### Geolocation & Geofencing

**Location Validation**: Haversine distance calculation
- Uses geopy.distance.geodesic to calculate distance between GPS coordinates
- Each WorkLocation has latitude, longitude, and radius_meters
- `is_within_geofence()` function validates if employee coordinates fall within allowed radius
- Distance stored in AttendanceRecord.distance_from_location_meters

**Alert System**: Automatic notifications for geofence violations
- Alerts created when check-in occurs outside allowed radius
- Three severity levels: low, medium, high
- Admin dashboard displays unread alert count

**Rationale**: Geodesic distance provides accurate real-world measurements. Storing actual distance allows post-hoc analysis and policy adjustments.

### AI Analytics Module

**AI Integration**: OpenAI GPT-5 for pattern analysis
- Module in ai_analytics.py with three analysis modes:
  - **Pattern Analysis**: Analyzes individual employee attendance trends, typical check-in times, work hours
  - **Anomaly Detection**: Identifies unusual patterns across all employees (late check-ins, location deviations, inconsistent hours)
  - **Predictive Insights**: Forecasts workforce availability, attendance rates, and resource planning recommendations
- Requires OPENAI_API_KEY environment variable
- Uses GPT-5 model with JSON response format for structured outputs
- Graceful degradation: shows configuration instructions if API key not provided

**Rationale**: AI-powered analytics can identify trends, predict staffing needs, and detect fraudulent check-ins. OpenAI GPT-5 provides advanced natural language insights and pattern recognition.

### Demo Data Initialization

**Bootstrap Process**: initialize_demo_data() function in utils.py
- Creates sample admin user, field workers, and work locations on first run
- Ensures minimum viable data for testing and demonstrations
- Idempotent design prevents duplicate creation

**Rationale**: Enables immediate testing without manual data entry. Essential for demos and development environments.

## External Dependencies

### Third-Party Python Libraries

- **streamlit**: Web application framework for data-driven interfaces
- **sqlalchemy**: ORM and database abstraction layer
- **pandas**: Data manipulation and tabular display
- **bcrypt**: Password hashing and verification
- **geopy**: Geospatial distance calculations (geodesic)
- **pytz**: Timezone handling
- **folium**: Interactive map visualization
- **streamlit-folium**: Folium map integration for Streamlit
- **openai**: OpenAI API client for AI analytics features

### External Services

- **OpenAI API**: GPT-based analytics for attendance pattern analysis (optional)
  - Required environment variable: `OPENAI_API_KEY`
  - Used in ai_analytics.py module
  - Graceful degradation if not configured

### Database

- **PostgreSQL**: Configured via `DATABASE_URL` environment variable (provided by Replit)
- Production-ready with full ACID compliance and concurrent access support
- Automatic connection pooling via SQLAlchemy engine
- Supports horizontal scaling and advanced indexing

### Environment Variables

- `DATABASE_URL`: Database connection string (required)
- `OPENAI_API_KEY`: OpenAI API authentication (optional, for AI features)