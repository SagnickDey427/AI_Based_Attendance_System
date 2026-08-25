import streamlit as st
from src.components.dialog_auto_enroll import auto_enroll_dialog
from src.screens.home_screen import home_screen
from src.screens.student_screen import student_screen
from src.screens.teacher_screen import teacher_screen

def main():
    
    st.set_page_config(
        page_title="FaceIn - Making attendance faster using AI",
        page_icon="http://localhost:8501/media/40ba58a22011655f3200208879a726fb.png"
    )
    if 'is_logged_in' not in st.session_state:
        st.session_state.is_logged_in=False
    if 'user_role' not in st.session_state:
        st.session_state.user_role=None

    if 'login_type' not in st.session_state:
        st.session_state['login_type'] = None
    match st.session_state['login_type']:
        case 'teacher':
            teacher_screen()
        case 'student':
            student_screen()
        case None:
            home_screen()


    join_code = st.query_params.get('join-code')
    if join_code: 
        if st.session_state.login_type != 'student':
            st.session_state.login_type = 'student'
            st.rerun()
            
        if st.session_state['is_logged_in'] and st.session_state['user_role'] == 'student':
            auto_enroll_dialog(join_code)
main()