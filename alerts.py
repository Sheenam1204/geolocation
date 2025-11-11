import streamlit as st
from models import SessionLocal
from utils import get_unread_alerts, mark_alert_as_read
from models import Alert

def show():
    st.title("🔔 Alerts & Notifications")
    
    db = SessionLocal()
    
    tab1, tab2 = st.tabs(["Unread Alerts", "All Alerts"])
    
    with tab1:
        st.subheader("Unread Alerts")
        unread_alerts = get_unread_alerts(db)
        
        if unread_alerts:
            st.warning(f"You have {len(unread_alerts)} unread alert(s)")
            
            for alert in unread_alerts:
                severity_color = {
                    "low": "🟢",
                    "medium": "🟡",
                    "high": "🔴"
                }.get(alert.severity, "⚪")
                
                with st.container():
                    col1, col2 = st.columns([4, 1])
                    
                    with col1:
                        st.markdown(f"{severity_color} **{alert.alert_type.replace('_', ' ').title()}**")
                        st.markdown(f"{alert.alert_message}")
                        st.caption(f"Employee: {alert.employee.full_name} | Time: {alert.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
                    
                    with col2:
                        if st.button("Mark as Read", key=f"read_{alert.id}"):
                            mark_alert_as_read(db, alert.id)
                            st.success("Marked as read!")
                            st.rerun()
                    
                    st.markdown("---")
        else:
            st.success("✅ No unread alerts!")
    
    with tab2:
        st.subheader("All Alerts")
        
        all_alerts = db.query(Alert).order_by(Alert.created_at.desc()).limit(50).all()
        
        if all_alerts:
            for alert in all_alerts:
                severity_color = {
                    "low": "🟢",
                    "medium": "🟡",
                    "high": "🔴"
                }.get(alert.severity, "⚪")
                
                status_icon = "✅" if alert.is_read else "🔔"
                
                with st.expander(f"{severity_color} {status_icon} {alert.alert_type.replace('_', ' ').title()} - {alert.created_at.strftime('%Y-%m-%d %H:%M:%S')}"):
                    st.markdown(f"**Message:** {alert.alert_message}")
                    st.markdown(f"**Employee:** {alert.employee.full_name}")
                    st.markdown(f"**Severity:** {alert.severity.upper()}")
                    st.markdown(f"**Status:** {'Read' if alert.is_read else 'Unread'}")
                    
                    if not alert.is_read:
                        if st.button("Mark as Read", key=f"read_all_{alert.id}"):
                            mark_alert_as_read(db, alert.id)
                            st.success("Marked as read!")
                            st.rerun()
        else:
            st.info("No alerts in the system.")
    
    db.close()
