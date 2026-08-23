import streamlit as st
from src.database.db import create_subject, log_attendance

@st.dialog("Attendance Reports")
def attendance_result_dialog(result , logs):
    st.write("Check your attendance reports here before submitting")
    st.dataframe(result)
    col1,col2 = st.columns(2)
    with col1:
        if st.button("Cancel",type='primary',width='stretch'):
            st.rerun()
    with col2:
        if st.button("Confirm",type='secondary',width='stretch'):
            try:
                log_attendance(logs)
                st.toast("attendance recorded.")
                st.session_state.attendance_images =[]
                st.rerun()
            except Exception as e:
                st.error(e)
    
    