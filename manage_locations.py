import streamlit as st
from models import SessionLocal
from utils import create_work_location, get_all_work_locations
import folium
from streamlit_folium import st_folium

def show():
    st.title("🗺️ Manage Work Locations")
    
    db = SessionLocal()
    
    tab1, tab2 = st.tabs(["View Locations", "Add New Location"])
    
    with tab1:
        st.subheader("All Work Locations")
        locations = get_all_work_locations(db)
        
        if locations:
            m = folium.Map(location=[40.7128, -74.0060], zoom_start=12)
            
            for loc in locations:
                folium.Circle(
                    location=[loc.latitude, loc.longitude],
                    radius=loc.radius_meters,
                    color="green",
                    fill=True,
                    fillColor="green",
                    fillOpacity=0.2,
                    popup=f"{loc.name}<br>Radius: {loc.radius_meters}m"
                ).add_to(m)
                
                folium.Marker(
                    [loc.latitude, loc.longitude],
                    popup=f"<b>{loc.name}</b><br>{loc.description}",
                    tooltip=loc.name,
                    icon=folium.Icon(color="green", icon="building", prefix="fa")
                ).add_to(m)
            
            st_folium(m, width=900, height=500)
            
            st.markdown("---")
            
            for loc in locations:
                with st.expander(f"📍 {loc.name}"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown(f"**Description:** {loc.description}")
                        st.markdown(f"**Latitude:** {loc.latitude:.6f}")
                        st.markdown(f"**Longitude:** {loc.longitude:.6f}")
                    with col2:
                        st.markdown(f"**Radius:** {loc.radius_meters} meters")
                        st.markdown(f"**Status:** {'Active' if loc.is_active else 'Inactive'}")
                        st.markdown(f"**Created:** {loc.created_at.strftime('%Y-%m-%d')}")
                        st.markdown(f"**Assigned Employees:** {len(loc.assigned_employees)}")
        else:
            st.info("No work locations configured yet.")
    
    with tab2:
        st.subheader("Add New Work Location")
        
        with st.form("add_location_form"):
            name = st.text_input("Location Name*", placeholder="e.g., Main Office")
            description = st.text_area("Description", placeholder="e.g., Company headquarters downtown")
            
            col1, col2 = st.columns(2)
            with col1:
                latitude = st.number_input("Latitude*", value=40.7128, format="%.6f")
            with col2:
                longitude = st.number_input("Longitude*", value=-74.0060, format="%.6f")
            
            radius = st.slider("Allowed Radius (meters)", min_value=10, max_value=500, value=100, step=10)
            
            st.info("💡 **Preview Map**")
            preview_map = folium.Map(location=[latitude, longitude], zoom_start=17)
            folium.Circle(
                location=[latitude, longitude],
                radius=radius,
                color="green",
                fill=True,
                fillColor="green",
                fillOpacity=0.2
            ).add_to(preview_map)
            folium.Marker(
                [latitude, longitude],
                popup=name,
                icon=folium.Icon(color="green", icon="building", prefix="fa")
            ).add_to(preview_map)
            st_folium(preview_map, width=700, height=300)
            
            submitted = st.form_submit_button("Add Location", type="primary")
            
            if submitted:
                if name and latitude and longitude:
                    create_work_location(db, name, description, latitude, longitude, radius)
                    st.success(f"✅ Location '{name}' added successfully!")
                    st.rerun()
                else:
                    st.error("Please fill in all required fields.")
    
    db.close()
