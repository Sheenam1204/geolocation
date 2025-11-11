import streamlit as st
from models import SessionLocal
from utils import create_employee, get_all_employees, get_all_work_locations
import pandas as pd

def show():
    st.title("👥 Manage Employees")
    
    db = SessionLocal()
    
    tab1, tab2 = st.tabs(["View Employees", "Add New Employee"])
    
    with tab1:
        st.subheader("All Employees")
        employees = get_all_employees(db)
        
        if employees:
            data = []
            for emp in employees:
                data.append({
                    "ID": emp.id,
                    "Username": emp.username,
                    "Full Name": emp.full_name,
                    "Email": emp.email,
                    "Phone": emp.phone,
                    "Role": emp.role.replace("_", " ").title(),
                    "Assigned Location": emp.assigned_location.name if emp.assigned_location else "Not assigned",
                    "Status": "Active" if emp.is_active else "Inactive",
                    "Joined": emp.created_at.strftime("%Y-%m-%d")
                })
            
            df = pd.DataFrame(data)
            st.dataframe(df, use_container_width=True, hide_index=True)
            
            st.markdown("---")
            st.markdown(f"**Total Employees:** {len(employees)}")
        else:
            st.info("No employees found.")
    
    with tab2:
        st.subheader("Add New Employee")
        
        with st.form("add_employee_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                username = st.text_input("Username*", placeholder="e.g., john.doe")
                full_name = st.text_input("Full Name*", placeholder="e.g., John Doe")
                email = st.text_input("Email*", placeholder="e.g., john@company.com")
            
            with col2:
                password = st.text_input("Password*", type="password", placeholder="Initial password")
                phone = st.text_input("Phone", placeholder="e.g., +1234567890")
                role = st.selectbox("Role*", ["field_worker", "admin"])
            
            locations = get_all_work_locations(db)
            location_options = {loc.id: loc.name for loc in locations}
            location_options[None] = "Not assigned"
            
            selected_location = st.selectbox(
                "Assigned Location",
                options=list(location_options.keys()),
                format_func=lambda x: location_options[x]
            )
            
            submitted = st.form_submit_button("Add Employee", type="primary")
            
            if submitted:
                if username and password and full_name and email:
                    try:
                        create_employee(
                            db, 
                            username, 
                            password, 
                            full_name, 
                            email, 
                            phone,
                            role,
                            selected_location if selected_location else None
                        )
                        st.success(f"✅ Employee '{full_name}' added successfully!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error adding employee: {str(e)}")
                else:
                    st.error("Please fill in all required fields.")
    
    db.close()
