import streamlit as st
from datetime import datetime, timedelta
from models import SessionLocal
from utils import get_attendance_records, get_all_employees
import pandas as pd
import folium
from streamlit_folium import st_folium

def show():
    st.title("📋 Attendance Records")
    
    db = SessionLocal()
    
    st.subheader("Filter Options")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        employees = get_all_employees(db)
        employee_options = {emp.id: emp.full_name for emp in employees}
        employee_options[None] = "All Employees"
        
        selected_employee = st.selectbox(
            "Select Employee",
            options=list(employee_options.keys()),
            format_func=lambda x: employee_options[x]
        )
    
    with col2:
        start_date = st.date_input("Start Date", value=datetime.now() - timedelta(days=7))
    
    with col3:
        end_date = st.date_input("End Date", value=datetime.now())
    
    start_datetime = datetime.combine(start_date, datetime.min.time())
    end_datetime = datetime.combine(end_date, datetime.max.time())
    
    records = get_attendance_records(
        db, 
        employee_id=selected_employee if selected_employee else None,
        start_date=start_datetime,
        end_date=end_datetime
    )
    
    st.markdown("---")
    
    if records:
        st.subheader(f"Found {len(records)} record(s)")
        
        data = []
        for record in records:
            duration = ""
            if record.check_out_time:
                delta = record.check_out_time - record.check_in_time
                hours = delta.total_seconds() / 3600
                duration = f"{hours:.2f} hours"
            
            data.append({
                "ID": record.id,
                "Employee": record.employee.full_name,
                "Date": record.check_in_time.strftime("%Y-%m-%d"),
                "Check-In": record.check_in_time.strftime("%H:%M:%S"),
                "Check-Out": record.check_out_time.strftime("%H:%M:%S") if record.check_out_time else "N/A",
                "Duration": duration if duration else "N/A",
                "Location": record.work_location.name if record.work_location else "N/A",
                "Distance (m)": f"{record.distance_from_location_meters:.2f}" if record.distance_from_location_meters else "N/A",
                "Status": record.status.replace("_", " ").title()
            })
        
        df = pd.DataFrame(data)
        st.dataframe(df, use_container_width=True, hide_index=True)
        
        st.markdown("---")
        st.subheader("Map View")
        
        if records:
            first_record = records[0]
            m = folium.Map(
                location=[first_record.check_in_latitude, first_record.check_in_longitude],
                zoom_start=12
            )
            
            for record in records[:50]:
                color = "green" if record.distance_from_location_meters and record.distance_from_location_meters <= (record.work_location.radius_meters if record.work_location else 100) else "red"
                
                folium.Marker(
                    [record.check_in_latitude, record.check_in_longitude],
                    popup=f"<b>{record.employee.full_name}</b><br>{record.check_in_time.strftime('%Y-%m-%d %H:%M:%S')}",
                    tooltip=record.employee.full_name,
                    icon=folium.Icon(color=color, icon="user", prefix="fa")
                ).add_to(m)
                
                if record.work_location:
                    folium.Circle(
                        location=[record.work_location.latitude, record.work_location.longitude],
                        radius=record.work_location.radius_meters,
                        color="blue",
                        fill=True,
                        fillColor="blue",
                        fillOpacity=0.1
                    ).add_to(m)
            
            st_folium(m, width=900, height=500)
        
        st.download_button(
            label="📥 Download as CSV",
            data=df.to_csv(index=False).encode('utf-8'),
            file_name=f"attendance_records_{start_date}_{end_date}.csv",
            mime="text/csv"
        )
    else:
        st.info("No records found for the selected filters.")
    
    db.close()
