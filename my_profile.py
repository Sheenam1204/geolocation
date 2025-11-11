import streamlit as st
from models import SessionLocal

def show():
    st.title("👤 My Profile")
    
    employee = st.session_state.user
    db = SessionLocal()
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Personal Information")
        st.markdown(f"**Full Name:** {employee.full_name}")
        st.markdown(f"**Username:** {employee.username}")
        st.markdown(f"**Email:** {employee.email}")
        st.markdown(f"**Phone:** {employee.phone}")
        st.markdown(f"**Role:** {employee.role.replace('_', ' ').title()}")
        st.markdown(f"**Status:** {'Active' if employee.is_active else 'Inactive'}")
        st.markdown(f"**Joined:** {employee.created_at.strftime('%Y-%m-%d')}")
    
    with col2:
        st.subheader("Assigned Work Location")
        if employee.assigned_location:
            st.markdown(f"**Location:** {employee.assigned_location.name}")
            st.markdown(f"**Description:** {employee.assigned_location.description}")
            st.markdown(f"**Coordinates:** {employee.assigned_location.latitude:.6f}, {employee.assigned_location.longitude:.6f}")
            st.markdown(f"**Allowed Radius:** {employee.assigned_location.radius_meters} meters")
        else:
            st.info("No work location assigned yet.")
    
    db.close()
