import streamlit as st
from src.database.db import create_subject, log_attendance

def show_attendance_result(res,logs):
    st.write("Check your attendance reports here before submitting")
    st.dataframe(res)
    col1,col2 = st.columns(2)
    with col1:
        if st.button("Cancel",type='primary',width='stretch'):
            st.session_state.attendance_images =[]
            st.session_state.voice_attendance_results = None
            st.rerun()
    with col2:
        if st.button("Confirm",type='secondary',width='stretch'):
            try:
                log_attendance(logs)
                st.toast("attendance recorded.")
                st.session_state.attendance_images =[]
                st.session_state.voice_attendance_results = None
                st.rerun()
            except Exception as e:
                st.error(e)
        

@st.dialog("Attendance Reports")
def attendance_result_dialog(result , logs):
    show_attendance_result(result,logs)
    
    