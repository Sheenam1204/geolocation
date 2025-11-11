import streamlit as st
from datetime import datetime, timedelta
from models import SessionLocal
from utils import get_attendance_records, get_all_employees
import pandas as pd
import json
import os
from openai import OpenAI

def show():
    st.title("🤖 AI-Powered Analytics")
    
    st.markdown("""
    This module uses AI to analyze attendance patterns, detect anomalies, 
    and provide predictive insights about workforce availability.
    """)
    
    db = SessionLocal()
    
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        st.warning("⚠️ OpenAI API key not configured. Please add your OPENAI_API_KEY to use AI analytics features.")
        st.info("AI Analytics features include:\n- Attendance pattern analysis\n- Anomaly detection\n- Predictive workforce insights\n- Automated reporting")
        db.close()
        return
    
    openai_client = OpenAI(api_key=api_key)
    
    tab1, tab2, tab3 = st.tabs(["Pattern Analysis", "Anomaly Detection", "Predictive Insights"])
    
    with tab1:
        st.subheader("📈 Attendance Pattern Analysis")
        
        employees = get_all_employees(db)
        employee_options = {emp.id: emp.full_name for emp in employees}
        
        selected_employee = st.selectbox(
            "Select Employee for Analysis",
            options=list(employee_options.keys()),
            format_func=lambda x: employee_options[x],
            key="pattern_employee"
        )
        
        days_back = st.slider("Analysis Period (days)", 7, 90, 30)
        
        if st.button("Analyze Patterns", type="primary"):
            with st.spinner("Analyzing attendance patterns with AI..."):
                start_date = datetime.now() - timedelta(days=days_back)
                records = get_attendance_records(db, employee_id=selected_employee, start_date=start_date)
                
                if records:
                    data_summary = []
                    for record in records:
                        duration_hours = 0
                        if record.check_out_time:
                            delta = record.check_out_time - record.check_in_time
                            duration_hours = delta.total_seconds() / 3600
                        
                        data_summary.append({
                            "date": record.check_in_time.strftime("%Y-%m-%d"),
                            "check_in_time": record.check_in_time.strftime("%H:%M"),
                            "duration_hours": round(duration_hours, 2),
                            "location": record.work_location.name if record.work_location else "N/A",
                            "distance_meters": record.distance_from_location_meters
                        })
                    
                    prompt = f"""Analyze the following attendance data for an employee over the past {days_back} days and provide insights:

{json.dumps(data_summary, indent=2)}

Please provide:
1. Overall attendance pattern (consistency, punctuality)
2. Typical check-in times
3. Average work hours per day
4. Any notable trends or patterns
5. Recommendations for improvement

Respond in JSON format with keys: overall_pattern, typical_checkin_time, avg_hours, trends, recommendations"""
                    
                    try:
                        response = openai_client.chat.completions.create(
                            model="gpt-5",
                            messages=[
                                {
                                    "role": "system",
                                    "content": "You are an HR analytics expert specializing in workforce attendance analysis. Provide detailed, actionable insights."
                                },
                                {"role": "user", "content": prompt}
                            ],
                            response_format={"type": "json_object"}
                        )
                        
                        result = json.loads(response.choices[0].message.content)
                        
                        st.success("✅ Analysis Complete!")
                        
                        st.markdown("### 📊 Analysis Results")
                        st.markdown(f"**Overall Pattern:** {result.get('overall_pattern', 'N/A')}")
                        st.markdown(f"**Typical Check-in Time:** {result.get('typical_checkin_time', 'N/A')}")
                        st.markdown(f"**Average Hours/Day:** {result.get('avg_hours', 'N/A')}")
                        
                        st.markdown("### 📈 Trends")
                        st.info(result.get('trends', 'No trends identified'))
                        
                        st.markdown("### 💡 Recommendations")
                        st.success(result.get('recommendations', 'No recommendations'))
                        
                    except Exception as e:
                        st.error(f"Error analyzing data: {str(e)}")
                else:
                    st.warning("No attendance records found for this employee in the selected period.")
    
    with tab2:
        st.subheader("🔍 Anomaly Detection")
        
        st.markdown("Detect unusual attendance patterns such as:")
        st.markdown("- Repeated late check-ins")
        st.markdown("- Unusual location deviations")
        st.markdown("- Inconsistent work hours")
        st.markdown("- Missed check-ins")
        
        detection_days = st.slider("Detection Period (days)", 7, 60, 14, key="anomaly_days")
        
        if st.button("Detect Anomalies", type="primary"):
            with st.spinner("Scanning for anomalies..."):
                start_date = datetime.now() - timedelta(days=detection_days)
                all_records = get_attendance_records(db, start_date=start_date)
                
                if all_records:
                    employee_data = {}
                    for record in all_records:
                        emp_name = record.employee.full_name
                        if emp_name not in employee_data:
                            employee_data[emp_name] = []
                        
                        employee_data[emp_name].append({
                            "date": record.check_in_time.strftime("%Y-%m-%d"),
                            "check_in_hour": record.check_in_time.hour,
                            "distance_meters": record.distance_from_location_meters,
                            "has_checkout": record.check_out_time is not None
                        })
                    
                    prompt = f"""Analyze the following attendance data for anomalies across all employees:

{json.dumps(employee_data, indent=2)}

Identify:
1. Employees with unusual patterns
2. Specific anomalies detected
3. Severity level (low, medium, high)
4. Recommended actions

Respond in JSON format with an array of anomalies, each having: employee_name, anomaly_type, description, severity, recommended_action"""
                    
                    try:
                        response = openai_client.chat.completions.create(
                            model="gpt-5",
                            messages=[
                                {
                                    "role": "system",
                                    "content": "You are an anomaly detection specialist for workforce management. Identify patterns that deviate from normal attendance behavior."
                                },
                                {"role": "user", "content": prompt}
                            ],
                            response_format={"type": "json_object"}
                        )
                        
                        result = json.loads(response.choices[0].message.content)
                        anomalies = result.get('anomalies', [])
                        
                        if anomalies:
                            st.warning(f"⚠️ Found {len(anomalies)} anomaly/anomalies")
                            
                            for anomaly in anomalies:
                                severity = anomaly.get('severity', 'medium')
                                severity_icon = {"low": "🟢", "medium": "🟡", "high": "🔴"}.get(severity, "⚪")
                                
                                with st.expander(f"{severity_icon} {anomaly.get('employee_name', 'Unknown')} - {anomaly.get('anomaly_type', 'Unknown')}"):
                                    st.markdown(f"**Description:** {anomaly.get('description', 'N/A')}")
                                    st.markdown(f"**Severity:** {severity.upper()}")
                                    st.markdown(f"**Recommended Action:** {anomaly.get('recommended_action', 'Review manually')}")
                        else:
                            st.success("✅ No significant anomalies detected!")
                    
                    except Exception as e:
                        st.error(f"Error detecting anomalies: {str(e)}")
                else:
                    st.info("No attendance records found in the selected period.")
    
    with tab3:
        st.subheader("🔮 Predictive Workforce Insights")
        
        st.markdown("Get AI-powered predictions about:")
        st.markdown("- Expected attendance rates")
        st.markdown("- Workforce availability trends")
        st.markdown("- Potential compliance issues")
        st.markdown("- Resource planning recommendations")
        
        forecast_days = st.slider("Forecast Period (days ahead)", 7, 30, 7, key="forecast_days")
        
        if st.button("Generate Insights", type="primary"):
            with st.spinner("Generating predictive insights..."):
                past_days = 30
                start_date = datetime.now() - timedelta(days=past_days)
                historical_records = get_attendance_records(db, start_date=start_date)
                
                if historical_records:
                    daily_stats = {}
                    for record in historical_records:
                        date_key = record.check_in_time.strftime("%Y-%m-%d")
                        if date_key not in daily_stats:
                            daily_stats[date_key] = {"total_checkins": 0, "total_employees": set()}
                        
                        daily_stats[date_key]["total_checkins"] += 1
                        daily_stats[date_key]["total_employees"].add(record.employee_id)
                    
                    summary = [
                        {
                            "date": date,
                            "checkins": stats["total_checkins"],
                            "unique_employees": len(stats["total_employees"])
                        }
                        for date, stats in daily_stats.items()
                    ]
                    
                    total_employees = db.query(Employee).filter(Employee.role == "field_worker").count()
                    
                    prompt = f"""Based on the following {past_days}-day historical attendance data, provide workforce predictions for the next {forecast_days} days:

Total Field Workers: {total_employees}

Historical Data:
{json.dumps(summary, indent=2)}

Provide:
1. Expected daily attendance rate (percentage)
2. Predicted workforce availability trends
3. Potential compliance or staffing issues
4. Resource planning recommendations

Respond in JSON format with keys: expected_attendance_rate, availability_trends, potential_issues, planning_recommendations"""
                    
                    try:
                        response = openai_client.chat.completions.create(
                            model="gpt-5",
                            messages=[
                                {
                                    "role": "system",
                                    "content": "You are a workforce planning analyst. Provide data-driven predictions and actionable recommendations."
                                },
                                {"role": "user", "content": prompt}
                            ],
                            response_format={"type": "json_object"}
                        )
                        
                        result = json.loads(response.choices[0].message.content)
                        
                        st.success("✅ Insights Generated!")
                        
                        st.markdown("### 📊 Predictions")
                        st.metric("Expected Attendance Rate", result.get('expected_attendance_rate', 'N/A'))
                        
                        st.markdown("### 📈 Availability Trends")
                        st.info(result.get('availability_trends', 'N/A'))
                        
                        st.markdown("### ⚠️ Potential Issues")
                        st.warning(result.get('potential_issues', 'None identified'))
                        
                        st.markdown("### 💡 Planning Recommendations")
                        st.success(result.get('planning_recommendations', 'N/A'))
                    
                    except Exception as e:
                        st.error(f"Error generating insights: {str(e)}")
                else:
                    st.info("Insufficient historical data for predictions. Need at least 30 days of attendance records.")
    
    db.close()
