import streamlit as st
from datetime import datetime, timedelta
from models import SessionLocal
from utils import get_attendance_records
import pandas as pd

def show():
    st.title("📊 My Attendance Records")
    
    employee = st.session_state.user
    db = SessionLocal()
    
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date", value=datetime.now() - timedelta(days=30))
    with col2:
        end_date = st.date_input("End Date", value=datetime.now())
    
    start_datetime = datetime.combine(start_date, datetime.min.time())
    end_datetime = datetime.combine(end_date, datetime.max.time())
    
    records = get_attendance_records(db, employee_id=employee.id, start_date=start_datetime, end_date=end_datetime)
    
    st.markdown("---")
    
    if records:
        st.subheader(f"Found {len(records)} attendance record(s)")
        
        data = []
        for record in records:
            duration = ""
            if record.check_out_time:
                delta = record.check_out_time - record.check_in_time
                hours = delta.total_seconds() / 3600
                duration = f"{hours:.2f} hours"
            
            data.append({
                "Date": record.check_in_time.strftime("%Y-%m-%d"),
                "Check-In": record.check_in_time.strftime("%H:%M:%S"),
                "Check-Out": record.check_out_time.strftime("%H:%M:%S") if record.check_out_time else "Still checked in",
                "Duration": duration if duration else "N/A",
                "Location": record.work_location.name if record.work_location else "No assigned location",
                "Distance (m)": f"{record.distance_from_location_meters:.2f}" if record.distance_from_location_meters else "N/A",
                "Status": record.status.replace("_", " ").title()
            })
        
        df = pd.DataFrame(data)
        st.dataframe(df, use_container_width=True, hide_index=True)
        
        st.markdown("---")
        st.subheader("Summary Statistics")
        
        total_days = len([r for r in records if r.check_out_time])
        total_hours = sum([
            (r.check_out_time - r.check_in_time).total_seconds() / 3600 
            for r in records if r.check_out_time
        ])
        avg_hours = total_hours / total_days if total_days > 0 else 0
        
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Days Worked", total_days)
        col2.metric("Total Hours", f"{total_hours:.2f}")
        col3.metric("Average Hours/Day", f"{avg_hours:.2f}")
        
    else:
        st.info("No attendance records found for the selected date range.")
    
    db.close()
