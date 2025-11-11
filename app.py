import streamlit as st
import os
from models import init_db, SessionLocal
from utils import authenticate_employee, initialize_demo_data

st.set_page_config(
    page_title="Field Workforce Attendance",
    page_icon="📍",
    layout="wide",
    initial_sidebar_state="expanded"
)

init_db()

db = SessionLocal()
initialize_demo_data(db)
db.close()

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
    st.session_state.user = None
    st.session_state.role = None

def login_page():
    st.title("🔐 Field Workforce Attendance System")
    st.markdown("### Secure Login")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("---")
        username = st.text_input("Username", key="login_username")
        password = st.text_input("Password", type="password", key="login_password")
        
        col_left, col_right = st.columns(2)
        with col_left:
            if st.button("Login", type="primary", use_container_width=True):
                if username and password:
                    db = SessionLocal()
                    employee = authenticate_employee(db, username, password)
                    db.close()
                    
                    if employee:
                        st.session_state.authenticated = True
                        st.session_state.user = employee
                        st.session_state.role = employee.role
                        st.success(f"Welcome, {employee.full_name}!")
                        st.rerun()
                    else:
                        st.error("Invalid username or password")
                else:
                    st.warning("Please enter both username and password")
        
        st.markdown("---")
        st.info("""
        **Demo Credentials:**
        
        **Administrator:**
        - Username: `admin`
        - Password: `admin123`
        
        **Field Worker:**
        - Username: `john.doe`
        - Password: `worker123`
        """)

def logout():
    st.session_state.authenticated = False
    st.session_state.user = None
    st.session_state.role = None
    st.rerun()

def main():
    if not st.session_state.authenticated:
        login_page()
    else:
        st.sidebar.title(f"👤 {st.session_state.user.full_name}")
        st.sidebar.markdown(f"**Role:** {st.session_state.role.replace('_', ' ').title()}")
        st.sidebar.markdown("---")
        
        if st.session_state.role == "admin":
            page = st.sidebar.radio(
                "Navigation",
                ["Dashboard", "Manage Locations", "Manage Employees", "Attendance Records", "Alerts", "AI Analytics"],
                index=0
            )
        else:
            page = st.sidebar.radio(
                "Navigation",
                ["Check-In/Out", "My Attendance", "My Profile"],
                index=0
            )
        
        st.sidebar.markdown("---")
        if st.sidebar.button("Logout", type="secondary"):
            logout()
        
        if st.session_state.role == "admin":
            if page == "Dashboard":
                import admin_dashboard
                admin_dashboard.show()
            elif page == "Manage Locations":
                import manage_locations
                manage_locations.show()
            elif page == "Manage Employees":
                import manage_employees
                manage_employees.show()
            elif page == "Attendance Records":
                import attendance_records
                attendance_records.show()
            elif page == "Alerts":
                import alerts
                alerts.show()
            elif page == "AI Analytics":
                import ai_analytics
                ai_analytics.show()
        else:
            if page == "Check-In/Out":
                import employee_checkin
                employee_checkin.show()
            elif page == "My Attendance":
                import my_attendance
                my_attendance.show()
            elif page == "My Profile":
                import my_profile
                my_profile.show()

if __name__ == "__main__":
    main()
