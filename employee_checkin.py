import streamlit as st
from datetime import datetime
from models import SessionLocal, Employee
from sqlalchemy.orm import joinedload
from utils import (
    get_active_check_in, 
    create_attendance_record, 
    checkout_attendance_record,
    is_within_geofence,
    create_alert
)
import folium
from streamlit_folium import st_folium

def show():
    st.title("📍 Check-In / Check-Out")
    
    db = SessionLocal()
    employee = db.query(Employee).options(joinedload(Employee.assigned_location)).filter(Employee.id == st.session_state.user.id).first()
    
    active_checkin = get_active_check_in(db, employee.id)
    
    if active_checkin:
        st.success(f"✅ You are currently checked in since {active_checkin.check_in_time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        if active_checkin.work_location:
            st.info(f"**Location:** {active_checkin.work_location.name}")
            st.metric("Distance from assigned location", f"{active_checkin.distance_from_location_meters:.2f} meters")
        
        st.markdown("---")
        st.subheader("Check-Out")
        st.markdown("Please enter your current location to check out:")
    else:
        st.info("You are not currently checked in.")
        st.markdown("---")
        st.subheader("Check-In")
        st.markdown("Please enter your current location to check in:")
    
    col1, col2 = st.columns(2)
    
    with col1:
        latitude = st.number_input("Latitude", value=40.7128, format="%.6f", key="lat_input")
    with col2:
        longitude = st.number_input("Longitude", value=-74.0060, format="%.6f", key="lon_input")
    
    st.info("💡 **Tip:** In a real mobile app, this would automatically capture your GPS location. For demo purposes, you can manually enter coordinates or use the default values.")
    
    if employee.assigned_location:
        st.markdown("---")
        st.markdown(f"**Your Assigned Location:** {employee.assigned_location.name}")
        st.markdown(f"**Coordinates:** {employee.assigned_location.latitude:.6f}, {employee.assigned_location.longitude:.6f}")
        st.markdown(f"**Allowed Radius:** {employee.assigned_location.radius_meters} meters")
        
        m = folium.Map(
            location=[employee.assigned_location.latitude, employee.assigned_location.longitude],
            zoom_start=15
        )
        
        folium.Circle(
            location=[employee.assigned_location.latitude, employee.assigned_location.longitude],
            radius=employee.assigned_location.radius_meters,
            color="green",
            fill=True,
            fillColor="green",
            fillOpacity=0.2,
            popup=f"{employee.assigned_location.name} (Approved Zone)"
        ).add_to(m)
        
        folium.Marker(
            [employee.assigned_location.latitude, employee.assigned_location.longitude],
            popup=employee.assigned_location.name,
            tooltip=employee.assigned_location.name,
            icon=folium.Icon(color="green", icon="building", prefix="fa")
        ).add_to(m)
        
        folium.Marker(
            [latitude, longitude],
            popup="Your Current Location",
            tooltip="Your Location",
            icon=folium.Icon(color="blue", icon="user", prefix="fa")
        ).add_to(m)
        
        st_folium(m, width=700, height=400)
    
    st.markdown("---")
    
    if not active_checkin:
        if st.button("✅ Check In", type="primary", use_container_width=True):
            if employee.assigned_location:
                within_fence, distance = is_within_geofence(
                    latitude, longitude,
                    employee.assigned_location.latitude,
                    employee.assigned_location.longitude,
                    employee.assigned_location.radius_meters
                )
                
                if within_fence:
                    record = create_attendance_record(
                        db, 
                        employee.id, 
                        latitude, 
                        longitude,
                        employee.assigned_location.id,
                        distance
                    )
                    st.success(f"✅ Check-in successful! Distance: {distance:.2f} meters")
                    st.balloons()
                    st.rerun()
                else:
                    st.error(f"❌ Check-in denied! You are {distance:.2f} meters away from your assigned location (allowed: {employee.assigned_location.radius_meters} meters)")
                    
                    create_alert(
                        db,
                        employee.id,
                        "unauthorized_location",
                        f"{employee.full_name} attempted check-in from unauthorized location ({distance:.2f}m away from {employee.assigned_location.name})",
                        severity="high"
                    )
                    st.warning("⚠️ This unauthorized attempt has been logged and administrators have been notified.")
            else:
                record = create_attendance_record(db, employee.id, latitude, longitude)
                st.success("✅ Check-in successful!")
                st.balloons()
                st.rerun()
    else:
        if st.button("🚪 Check Out", type="primary", use_container_width=True):
            checkout_attendance_record(db, active_checkin.id, latitude, longitude)
            st.success("✅ Check-out successful!")
            st.rerun()
    
    db.close()
