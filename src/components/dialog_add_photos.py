import time
import streamlit as st
from PIL import Image

if "processed_file_ids" not in st.session_state:
    st.session_state.processed_file_ids = set()

# Ensure the image list exists in session state before the dialog opens
if "attendance_images" not in st.session_state:
    st.session_state.attendance_images = []

@st.dialog("Upload or take photos for attendance")
def add_photos_dialog():
    st.write("Upload or take photos for attendance")

    # FIX 1: Remove the else statement that was forcefully resetting the tab on every rerun
    if "photo_tab" not in st.session_state:
        st.session_state.photo_tab = ""

    tab1, tab2 = st.columns(2)

    with tab1:
        type_cam = "primary" if st.session_state.photo_tab == "camera" else "secondary"
        if st.button("Camera", type=type_cam, width='stretch'):
            st.session_state.photo_tab = "camera"
            st.rerun() # Added rerun to instantly update button colors
            
    with tab2:
        type_cam = "primary" if st.session_state.photo_tab == "upload" else "secondary" # Changed tertiary to secondary (tertiary is not a valid button type in standard Streamlit)
        if st.button("Upload photos", type=type_cam, width='stretch'):
            st.session_state.photo_tab = "upload"
            st.rerun() # Added rerun to instantly update button colors

    if st.session_state.photo_tab == "camera":
        cam_input = st.camera_input("Take snapshot", key="dialog_cam")
        if cam_input:
            # FIX 2: Fixed typo in attendance_images
            st.session_state.attendance_images.append(Image.open(cam_input))
            st.toast("Photo captured successfully✅")
            st.rerun()
            
    if st.session_state.photo_tab == "upload":
        # Removed the on_change callback completely
        uploaded_files = st.file_uploader("Upload files", type=['jpg','png','jpeg'], accept_multiple_files=True)
        
        if uploaded_files:
            new_files_added = False
            
            for f in uploaded_files:
                # Only process files we haven't seen before
                if f.file_id not in st.session_state.processed_file_ids:
                    img = Image.open(f)
                    img.load() # CRITICAL: Fixes the white screen crash
                    
                    st.session_state.attendance_images.append(img)
                    st.session_state.processed_file_ids.add(f.file_id)
                    new_files_added = True
                    
            if new_files_added:
                st.toast("Photos uploaded successfully✅")

    st.divider()
    if st.button("Done"):
        st.rerun()