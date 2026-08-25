import pandas as pd
import streamlit as st

from src.components.dialog_display_result import show_attendance_result
from src.pipelines.voice_pipeline import process_bulk_audio
from src.database.db import get_selected_subject_students
from datetime import datetime

@st.dialog("Voice Attendance")
def voice_attendance_dialog(selected_sub_id):
    st.write("Students must say something like 'i'm present' when the audio is being recorded so that AI can detect them.")
    audio_data = None
    audio_data = st.audio_input("Give the audio input of your class")
    
    if st.button("Analyse Audio",width='stretch'):
        with st.spinner("Analysing audio"):
            enrolled_students = get_selected_subject_students(selected_sub_id)
            if not enrolled_students:
                st.warning("No students in this course.")
                return 
            candidates_dict ={s['students']['student_id']:s['students']['voice_embedding'] for s in enrolled_students if s['students'].get('voice_embedding')}
            if not candidates_dict:
                st.error("No enrolled students have registered voice embeddings")
                return
            audio_bytes = audio_data.read()
            detected_ids = process_bulk_audio(audio_bytes= audio_bytes, candidate_dict=candidates_dict)
            results = []
            attendance_to_logs = []

            current_time = datetime.now().strftime('%Y-%m-%dT%H:%M:%S')

            # Process each student and add their details in results and attendace_logs lists
            for node in enrolled_students:
                student = node['students']
                score = detected_ids.get(student['student_id'],0.0)
                is_present = bool(score>0)
                results.append({
                    "Name":student['name'],
                    "ID":student['student_id'],
                    "Score":score if is_present else 0,
                    "Status":"✅ Present" if is_present else "❌ Absent"

                })

                attendance_to_logs.append({
                    "student_id":student['student_id'],
                    "subject_id":selected_sub_id,
                    "timestamp":current_time,
                    "is_present":bool(is_present)
                })
                st.session_state.voice_attendance_results = (pd.DataFrame(results), attendance_to_logs)
    if st.session_state.get('voice_attendance_results'):
        res , logs = st.session_state.voice_attendance_results
        show_attendance_result(res,logs)

            