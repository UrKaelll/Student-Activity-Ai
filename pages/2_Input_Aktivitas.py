
import streamlit as st
import sqlite3
from datetime import date
from pathlib import Path

# Konfigurasi database
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "student_activity.db"

st.title("📝 Input Aktivitas Harian")
st.write("Masukkan durasi aktivitas harian mahasiswa.")

st.divider()

# Identitas sementara
USER_ID = 1

with st.form("activity_form"):

    activity_date = st.date_input(
        "Tanggal Aktivitas",
        value=date.today()
    )

    st.subheader("Durasi Aktivitas (Jam)")

    sleep = st.number_input(
        "Tidur",
        min_value=0.0,
        max_value=24.0,
        step=0.5
    )

    lecture = st.number_input(
        "Perkuliahan",
        min_value=0.0,
        max_value=24.0,
        step=0.5
    )

    self_study = st.number_input(
        "Belajar Mandiri",
        min_value=0.0,
        max_value=24.0,
        step=0.5
    )

    assignment = st.number_input(
        "Mengerjakan Tugas",
        min_value=0.0,
        max_value=24.0,
        step=0.5
    )

    entertainment = st.number_input(
        "Hiburan",
        min_value=0.0,
        max_value=24.0,
        step=0.5
    )

    social_media = st.number_input(
        "Media Sosial",
        min_value=0.0,
        max_value=24.0,
        step=0.5
    )

    exercise = st.number_input(
        "Olahraga",
        min_value=0.0,
        max_value=24.0,
        step=0.5
    )

    other = st.number_input(
        "Aktivitas Lainnya",
        min_value=0.0,
        max_value=24.0,
        step=0.5
    )

    total = (
        sleep + lecture + self_study + assignment
        + entertainment + social_media + exercise + other
    )

    st.write(f"**Total durasi: {total:.1f} jam**")

    submitted = st.form_submit_button(
        "Simpan Aktivitas",
        use_container_width=True
    )

    if submitted:

        if total > 24:
            st.error("Total aktivitas tidak boleh melebihi 24 jam.")

        elif total == 0:
            st.error("Masukkan setidaknya satu aktivitas.")

        else:
            try:
                connection = sqlite3.connect(DB_PATH)

                connection.execute(
                    """
                    INSERT INTO activities (
                        user_id,
                        activity_date,
                        sleep_duration,
                        lecture_duration,
                        self_study_duration,
                        assignment_duration,
                        entertainment_duration,
                        social_media_duration,
                        exercise_duration,
                        other_duration
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(user_id, activity_date)
                    DO UPDATE SET
                        sleep_duration = excluded.sleep_duration,
                        lecture_duration = excluded.lecture_duration,
                        self_study_duration = excluded.self_study_duration,
                        assignment_duration = excluded.assignment_duration,
                        entertainment_duration = excluded.entertainment_duration,
                        social_media_duration = excluded.social_media_duration,
                        exercise_duration = excluded.exercise_duration,
                        other_duration = excluded.other_duration,
                        updated_at = CURRENT_TIMESTAMP
                    """,
                    (
                        USER_ID,
                        activity_date.isoformat(),
                        sleep,
                        lecture,
                        self_study,
                        assignment,
                        entertainment,
                        social_media,
                        exercise,
                        other
                    )
                )

                connection.commit()
                connection.close()

                st.success("Aktivitas berhasil disimpan!")

            except sqlite3.Error as error:
                st.error(f"Gagal menyimpan aktivitas: {error}")
