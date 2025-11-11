import bcrypt
import hashlib
from datetime import datetime, timedelta
from geopy.distance import geodesic
import pytz
from models import Employee, WorkLocation, AttendanceRecord, Alert, SessionLocal


def hash_password(password):
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')


def verify_password(plain_password, hashed_password):
    try:
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
    except (ValueError, AttributeError):
        legacy_hash = hashlib.sha256(plain_password.encode()).hexdigest()
        return legacy_hash == hashed_password


def calculate_distance(lat1, lon1, lat2, lon2):
    coords_1 = (lat1, lon1)
    coords_2 = (lat2, lon2)
    return geodesic(coords_1, coords_2).meters


def is_within_geofence(user_lat, user_lon, location_lat, location_lon, radius_meters):
    distance = calculate_distance(user_lat, user_lon, location_lat, location_lon)
    return distance <= radius_meters, distance


def get_employee_by_username(db, username):
    return db.query(Employee).filter(Employee.username == username).first()


def authenticate_employee(db, username, password):
    employee = get_employee_by_username(db, username)
    if employee and verify_password(password, employee.password):
        is_legacy = False
        try:
            bcrypt.checkpw(password.encode('utf-8'), employee.password.encode('utf-8'))
        except (ValueError, AttributeError):
            is_legacy = True
        
        if is_legacy:
            employee.password = hash_password(password)
            db.commit()
            db.refresh(employee)
        
        return employee
    return None


def create_employee(db, username, password, full_name, email, phone, role="field_worker", assigned_location_id=None):
    hashed_pw = hash_password(password)
    employee = Employee(
        username=username,
        password=hashed_pw,
        full_name=full_name,
        email=email,
        phone=phone,
        role=role,
        assigned_location_id=assigned_location_id
    )
    db.add(employee)
    db.commit()
    db.refresh(employee)
    return employee


def create_work_location(db, name, description, latitude, longitude, radius_meters=100.0):
    location = WorkLocation(
        name=name,
        description=description,
        latitude=latitude,
        longitude=longitude,
        radius_meters=radius_meters
    )
    db.add(location)
    db.commit()
    db.refresh(location)
    return location


def create_attendance_record(db, employee_id, latitude, longitude, work_location_id=None, distance_from_location=None):
    record = AttendanceRecord(
        employee_id=employee_id,
        work_location_id=work_location_id,
        check_in_time=datetime.utcnow(),
        check_in_latitude=latitude,
        check_in_longitude=longitude,
        distance_from_location_meters=distance_from_location,
        status="checked_in"
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def checkout_attendance_record(db, record_id, latitude, longitude):
    record = db.query(AttendanceRecord).filter(AttendanceRecord.id == record_id).first()
    if record:
        record.check_out_time = datetime.utcnow()
        record.check_out_latitude = latitude
        record.check_out_longitude = longitude
        record.status = "checked_out"
        db.commit()
        db.refresh(record)
    return record


def create_alert(db, employee_id, alert_type, alert_message, severity="medium"):
    alert = Alert(
        employee_id=employee_id,
        alert_type=alert_type,
        alert_message=alert_message,
        severity=severity
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return alert


def get_all_employees(db):
    return db.query(Employee).all()


def get_all_work_locations(db):
    return db.query(WorkLocation).filter(WorkLocation.is_active == True).all()


def get_attendance_records(db, employee_id=None, start_date=None, end_date=None):
    query = db.query(AttendanceRecord)
    
    if employee_id:
        query = query.filter(AttendanceRecord.employee_id == employee_id)
    
    if start_date:
        query = query.filter(AttendanceRecord.check_in_time >= start_date)
    
    if end_date:
        query = query.filter(AttendanceRecord.check_in_time <= end_date)
    
    return query.order_by(AttendanceRecord.check_in_time.desc()).all()


def get_active_check_in(db, employee_id):
    return db.query(AttendanceRecord).filter(
        AttendanceRecord.employee_id == employee_id,
        AttendanceRecord.status == "checked_in"
    ).first()


def get_unread_alerts(db):
    return db.query(Alert).filter(Alert.is_read == False).order_by(Alert.created_at.desc()).all()


def mark_alert_as_read(db, alert_id):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if alert:
        alert.is_read = True
        db.commit()
    return alert


def initialize_demo_data(db):
    existing_admin = db.query(Employee).filter(Employee.role == "admin").first()
    if not existing_admin:
        create_employee(
            db, 
            username="admin", 
            password="admin123", 
            full_name="System Administrator",
            email="admin@company.com",
            phone="+1234567890",
            role="admin"
        )
    
    existing_locations = db.query(WorkLocation).count()
    if existing_locations == 0:
        loc1 = create_work_location(
            db,
            name="Main Office",
            description="Company headquarters downtown",
            latitude=40.7128,
            longitude=-74.0060,
            radius_meters=150.0
        )
        
        loc2 = create_work_location(
            db,
            name="Warehouse District",
            description="Industrial warehouse facility",
            latitude=40.7580,
            longitude=-73.9855,
            radius_meters=200.0
        )
        
        existing_workers = db.query(Employee).filter(Employee.role == "field_worker").count()
        if existing_workers == 0:
            create_employee(
                db,
                username="john.doe",
                password="worker123",
                full_name="John Doe",
                email="john.doe@company.com",
                phone="+1234567891",
                role="field_worker",
                assigned_location_id=loc1.id
            )
            
            create_employee(
                db,
                username="jane.smith",
                password="worker123",
                full_name="Jane Smith",
                email="jane.smith@company.com",
                phone="+1234567892",
                role="field_worker",
                assigned_location_id=loc2.id
            )
