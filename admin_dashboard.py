import streamlit as st
from datetime import datetime, timedelta
from models import SessionLocal, Employee, WorkLocation, AttendanceRecord, Alert
from sqlalchemy import func
import pandas as pd

def show():
    st.title("📊 Admin Dashboard")
    
    db = SessionLocal()
    
    col1, col2, col3, col4 = st.columns(4)
    
    total_employees = db.query(Employee).filter(Employee.role == "field_worker").count()
    total_locations = db.query(WorkLocation).filter(WorkLocation.is_active == True).count()
    
    today = datetime.now().date()
    today_start = datetime.combine(today, datetime.min.time())
    today_end = datetime.combine(today, datetime.max.time())
    
    checked_in_today = db.query(AttendanceRecord).filter(
        AttendanceRecord.check_in_time >= today_start,
        AttendanceRecord.check_in_time <= today_end
    ).count()
    
    unread_alerts = db.query(Alert).filter(Alert.is_read == False).count()
    
    col1.metric("Total Employees", total_employees, delta=None)
    col2.metric("Work Locations", total_locations, delta=None)
    col3.metric("Check-ins Today", checked_in_today, delta=None)
    col4.metric("Unread Alerts", unread_alerts, delta="🔔" if unread_alerts > 0 else None)
    
    st.markdown("---")
    
    st.subheader("Recent Activity")
    
    recent_records = db.query(AttendanceRecord).order_by(
        AttendanceRecord.check_in_time.desc()
    ).limit(10).all()
    
    if recent_records:
        data = []
        for record in recent_records:
            data.append({
                "Employee": record.employee.full_name,
                "Action": "Check-In" if record.status == "checked_in" else "Check-Out",
                "Location": record.work_location.name if record.work_location else "N/A",
                "Time": record.check_in_time.strftime("%Y-%m-%d %H:%M:%S"),
                "Distance (m)": f"{record.distance_from_location_meters:.2f}" if record.distance_from_location_meters else "N/A"
            })
        
        df = pd.DataFrame(data)
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No recent activity.")
    
    st.markdown("---")
    
    st.subheader("Attendance Trends (Last 7 Days)")
    
    seven_days_ago = datetime.now() - timedelta(days=7)
    
    daily_checkins = db.query(
        func.date(AttendanceRecord.check_in_time).label('date'),
        func.count(AttendanceRecord.id).label('count')
    ).filter(
        AttendanceRecord.check_in_time >= seven_days_ago
    ).group_by(
        func.date(AttendanceRecord.check_in_time)
    ).all()
    
    if daily_checkins:
        chart_data = pd.DataFrame([
            {"Date": str(date), "Check-ins": count}
            for date, count in daily_checkins
        ])
        st.bar_chart(chart_data.set_index("Date"))
    else:
        st.info("No attendance data for the last 7 days.")
    
    st.markdown("---")
    
    st.subheader("Recent Alerts")
    recent_alerts = db.query(Alert).order_by(Alert.created_at.desc()).limit(5).all()
    
    if recent_alerts:
        for alert in recent_alerts:
            severity_color = {
                "low": "🟢",
                "medium": "🟡",
                "high": "🔴"
            }.get(alert.severity, "⚪")
            
            status = "✅ Read" if alert.is_read else "🔔 Unread"
            
            st.warning(f"{severity_color} **{alert.alert_type.replace('_', ' ').title()}** - {status}\n\n{alert.alert_message}\n\n*{alert.created_at.strftime('%Y-%m-%d %H:%M:%S')}*")
    else:
        st.success("No alerts.")
    
    db.close()
