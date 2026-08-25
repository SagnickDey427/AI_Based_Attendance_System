import pandas as pd
import streamlit as st
from src.components.dialog_voice_attendance import voice_attendance_dialog
from src.components.dialog_display_result import attendance_result_dialog
from src.pipelines.face_pipeline import predict_attendance
from src.components.dialog_add_photos import add_photos_dialog
from src.components.dialog_share_subject import share_subject_dialog
from src.components.subject_card import subject_card
from src.components.dialog_create_subject import create_subject_dialog
from src.ui.base_layout import style_base_layout
from src.ui.base_layout import style_bg_dashboard
from src.components.header import header_dashboard
from src.components.footer import footer
from src.database.db import create_teacher,check_teacher_exist, get_selected_subject_students, get_teacher_records, get_teacher_subjects,teacher_login
import numpy as np
from datetime import datetime

def register_teacher(teacher_name,teacher_username,teacher_pass,teacher_pass_confirm):
    if not teacher_name or not teacher_username or not teacher_pass or not teacher_pass_confirm:
        return False,"All fields are required!"
    if check_teacher_exist(teacher_username):
        return False,"Username already exists"
    if teacher_pass != teacher_pass_confirm :
        return False,"Password doesn't match"
    try:
        create_teacher(teacher_name,teacher_username,teacher_pass)
        return True,"Succesfully registered! Now you can login"
    except Exception as e:
        return False,"Unknown error!"


def login_teacher(teacher_username, teacher_pass):
    if not teacher_username or not teacher_pass:
        return False,"All fields required"
    if not check_teacher_exist(teacher_username):
        return False,"User doesn't exist"
    else:
        try:
            teacher = teacher_login(teacher_username,teacher_pass)
            if teacher:
                st.session_state.user_role = "teacher"
                st.session_state.is_logged_in = True
                st.session_state.teacher_data = teacher
                st.session_state.teacher_id = teacher['teacher_id']
                return True,"Logged in successfully"
            return False,"Unknown Error!"
        except Exception as e:
            print(e)
            return False,"Unknown error!"
            

def teacher_screen_login():
    st.markdown(
        """
        <style>
        div[data-baseweb="input"] input {
            color: #2E86C1 !important; 
            -webkit-text-fill-color: #2E86C1 !important; 
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.header("Login into your teacher profile")
    teacher_username = st.text_input("Enter Username",placeholder="Enter username")
    teacher_pass = st.text_input("Enter Password",type="password",placeholder='Enter Password')
    st.divider()
    btncol1, btncol2 = st.columns(2)
    with btncol1 : 
        if st.button("Login",icon=':material/passkey:',shortcut='command+enter',width='stretch'):
            success,message = login_teacher(teacher_username,teacher_pass)
            if success:
                st.toast(message,icon="👋🏻")
                import time 
                time.sleep(2)
                st.rerun()
            else:
                st.error(message)
    with btncol2 : 
        if st.button("Register Instead",icon=':material/passkey:',type='primary',width='stretch'):
            st.session_state['teacher_login_type'] = 'register'
            st.rerun()

def teacher_screen_signup():
    st.markdown(
        """
        <style>
        div[data-baseweb="input"] input {
            color: #2E86C1 !important; 
            -webkit-text-fill-color: #2E86C1 !important; 
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.header("Register your teacher profile")
    teacher_username = st.text_input("Enter Username",placeholder="Enter username",key='username')
    teacher_name = st.text_input("Enter Name",placeholder="Enter name",key='name')
    teacher_pass = st.text_input("Enter Password",type="password",placeholder='Enter Password',key='password')
    teacher_pass_confirm = st.text_input("Confirm Password",type="password",placeholder='Confirm Password')
    st.divider()
    btncol1, btncol2 = st.columns(2)
    with btncol1 : 
        if st.button("Register",icon=':material/passkey:',shortcut='command+enter',width='stretch'):
            success,message = register_teacher(teacher_name,teacher_username,teacher_pass,teacher_pass_confirm)
            if success:
                st.success(message)
                import time
                time.sleep(2)
                st.session_state.teacher_login_type='login'
                st.rerun()
            else:
                st.error(message)

    with btncol2 : 
        if st.button("Login Instead",icon=':material/passkey:',type='primary',width='stretch'):
            st.session_state['teacher_login_type'] = 'login'
            st.rerun()

def logout_teacher():
    st.session_state.pop("teacher_data",None)
    st.session_state.is_logged_in=False
    st.session_state.user_role="unverified"

def teacher_dashboard():
    
    if "teacher_data" in st.session_state:
        teacher_data = st.session_state.teacher_data
    else:
        teacher_data = {"name":"Teacher(Error)"}

    col1,col2 = st.columns(2)
    with col1:
        st.subheader(f"Welcome , {teacher_data['name']}")
    with col2:
        st.button("Log out",type="tertiary",on_click=logout_teacher)

    st.space()

    if 'current_teacher_tab' not in st.session_state:
        st.session_state.current_teacher_tab = 'take_attendance'

    tab1,tab2 , tab3= st.columns(3)
    with tab1:
        type1 = 'primary' if st.session_state.current_teacher_tab == 'take_attendance' else 'tertiary'
        if st.button('Take attendance',type=type1,width='stretch',icon=':material/ar_on_you:'):
            st.session_state.current_teacher_tab = 'take_attendance'
            st.rerun()
    with tab2:
        type2 = 'primary' if st.session_state.current_teacher_tab == 'manage_subjects' else 'tertiary'
        if st.button('Manage subjects',type=type2,width='stretch',icon=':material/book_ribbon:'):
            st.session_state.current_teacher_tab = 'manage_subjects'
            st.rerun()
    with tab3:
        type3 = 'primary' if st.session_state.current_teacher_tab == 'attendance_records' else 'tertiary'
        if st.button('Attendance records',type=type3,width='stretch',icon=':material/cards_stack:'):
            st.session_state.current_teacher_tab = 'attendance_records'
            st.rerun()

    st.divider()

    if st.session_state.current_teacher_tab == 'take_attendance':
        teacher_tab_take_attendance()
    elif st.session_state.current_teacher_tab == 'manage_subjects':
        teacher_tab_manage_subjects()
    elif st.session_state.current_teacher_tab == 'attendance_records':
        teacher_tab_attendance_records()
    

def teacher_tab_take_attendance():
    teacherId = st.session_state.teacher_data['teacher_id']
    st.subheader("Take AI attendance") 

    if "attendance_images" not in st.session_state:
        st.session_state.attendance_images = []
    # Get all the subjects and create a list to choose from
    subject_list = get_teacher_subjects(teacherId)
    if not subject_list:
        st.info("You don't have any subjects, please create one first.")
        return 
    subject_options = {f"{s['subject_code']} - {s['subject_name']}":f"{s['subject_id']}" for s in subject_list}

    col1,col2 = st.columns([3,1],vertical_alignment='bottom')
    selected_subject_label = None
    with col1:
        selected_subject_label = st.selectbox("Select a subject",options=list(subject_options.keys()))
    with col2:
        if st.button("➕ Add photos",type='primary', width='stretch'):
            add_photos_dialog() # Dialog box to add photos, it'll be added to the session_state attendance_images
    selected_subject_ids = subject_options[selected_subject_label]
    st.divider()
    # Show all the photos uploaded
    if "attendance_images" in st.session_state:
        st.header("All photos")
        photo_cols = st.columns(4)
        for idx, img in enumerate(st.session_state.attendance_images):
            with photo_cols[idx % 4]:
                st.image(image=img,caption=f"Photo {idx+1}",width='stretch')

    col1,col2,col3 = st.columns(3)
    has_photo = bool(st.session_state.attendance_images)
    with col1:
        if has_photo:
            if st.button("Remove all photos",type='secondary',width='stretch'):
                st.session_state.attendance_images=[]
                st.rerun()
    with col2:
        if has_photo:
            if st.button("analyse photos",type='primary',width='stretch'):
                with st.spinner("Deep analysing the photos"):
                    detected_ids={} # Stores stdId : [photo 1, photo 2] like this
                    # Convert the photos into RGB (a commonground) for better analysis
                    for idx , img in enumerate(st.session_state.attendance_images):
                        img_arr = np.array(img.convert('RGB'))
                        detected , _,_ = predict_attendance(img_arr)

                        if detected:
                            for sid in detected.keys(): # Add each detected student in that dict : detected_ids
                                student_id = int(sid)
                                detected_ids.setdefault(student_id,[]).append(f"Photo {idx+1}")
                    # collect all students in the current course
                    enrolled_students = get_selected_subject_students(selected_subject_ids)
                    if not enrolled_students:
                        st.warning("No students in this course.")
                    else:
                        # results for showcase , attendance_logs for database entry
                        results = []
                        attendance_to_logs = []

                        current_time = datetime.now().strftime('%Y-%m-%dT%H:%M:%S')

                        # Process each student and add their details in results and attendace_logs lists
                        for node in enrolled_students:
                            student = node['students']

                            sources = detected_ids.get(int(student['student_id']),[])
                            is_present = len(sources) > 0
                            results.append({
                                "Name":student['name'],
                                "ID":student['student_id'],
                                "Source":sources,
                                "Status":"✅ Present" if is_present else "❌ Absent"

                            })

                            attendance_to_logs.append({
                                "student_id":student['student_id'],
                                "subject_id":selected_subject_ids,
                                "timestamp":current_time,
                                "is_present":bool(is_present)
                            })

                    #Dialog to showcase the attendance and add it to database
                    attendance_result_dialog(pd.DataFrame(results),attendance_to_logs)
    with col3:
        if st.button("Take voice attendance",type='tertiary',width='stretch'):
            voice_attendance_dialog(selected_subject_ids)







def teacher_tab_manage_subjects():
    teacher_id = st.session_state['teacher_id']
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Manage Subjects") 
    with col2:
        if st.button("Create new subject",type='primary', width='stretch'):
            create_subject_dialog(teacher_id)

    #list all subjects
    subjects = get_teacher_subjects(teacher_id)
    if subjects:
        for sub in subjects:
            stats = [
                ("👥","Students",sub['total_students']),
                ("⏰","Classes",sub['total_classes'])
            ]
            def share_subject():
                if st.button(f"Share code : {sub['subject_code']}",icon=':material/share:',key=f'sub_{sub['subject_code']}'):
                    share_subject_dialog(sub_name = sub['subject_name'], sub_code = sub['subject_code'])
                st.space()

            subject_card(name = sub['subject_name'], code = sub['subject_code'], section = sub['section'], stats = stats, footer_callback = share_subject)
    else:
        st.info("No subjects found , create one.")


def teacher_tab_attendance_records():
    st.subheader("Attendance records") 
    # first we need the teacher id
    teacherId = st.session_state.teacher_data['teacher_id']
    
    # find all the records related to that teacher
    records = get_teacher_records(teacherId)
    if records is None:
        return
    
    
    # Clean representation of the records
    data =[]
    
    for r in records:
        ts = r.get('timestamp')
        data.append({
            "ts_group":ts.split(".")[0] if ts else None,
            "Time":datetime.fromisoformat(ts).strftime("%Y-%m-%d %I:%M %p") if ts else "N.A",
            "Subject":r['subjects']['subject_name'],
            "Subject Code":r['subjects']['subject_code'],
            "Is_present":bool(r.get('is_present',False))
        })
        
    # Now create a df of that clean records so that we can perform aggregrate poperations on it.
    df = pd.DataFrame(data)
    
    # Aggegrate rows and find total students and present students count
    summary = (
        df.groupby(['ts_group','Time','Subject','Subject Code']).agg(
            Present_Count = ('Is_present','sum'),
            Total_Count = ('Is_present','count')
        ).reset_index()
    )
    
    # Showcase column for the present/total students 
    summary['Attendance Stats'] = (
        "✅" + summary['Present_Count'].astype(str) + "/" + summary['Total_Count'].astype(str) + "students"
    )
    
    #final cleaned df
    cleaned_df = summary.sort_values(by='ts_group',ascending=False)[['Time','Subject','Subject Code','Attendance Stats']]
    
    
    st.dataframe(cleaned_df,width='stretch',hide_index=True)
    



def teacher_screen():
    style_bg_dashboard()
    style_base_layout()
    header_dashboard()
    if "teacher_data" in st.session_state:
        teacher_dashboard()
    elif 'teacher_login_type' not in st.session_state or st.session_state.teacher_login_type == "login":
        teacher_screen_login()
    elif st.session_state.teacher_login_type=="register":
        teacher_screen_signup()
    footer()
    
    