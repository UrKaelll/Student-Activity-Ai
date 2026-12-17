
import streamlit as st
import pandas as pd

from database.db import get_connection

USER_ID = 1

st.title("🎯 Target Aktivitas Mahasiswa")

conn = get_connection()
# Membuat akun demo jika belum tersedia
cursor = conn.cursor()

cursor.execute(
    """
    INSERT OR IGNORE INTO users (
        id,
        name,
        email,
        password_hash
    )
    VALUES (?, ?, ?, ?)
    """,
    (
        USER_ID,
        "Demo Student",
        "demo@student.local",
        "not-used"
    )
)

conn.commit()
try:
    with st.form("target_form"):
        activity_name = st.selectbox(
            "Pilih aktivitas",
            [
                "Tidur",
                "Belajar Mandiri",
                "Mengerjakan Tugas",
                "Olahraga",
                "Hiburan",
                "Media Sosial"
            ]
        )

        target_duration = st.number_input(
            "Target durasi per hari (jam)",
            min_value=0.5,
            max_value=24.0,
            value=2.0,
            step=0.5
        )

        target_date = st.date_input(
            "Batas pencapaian target"
        )

        submitted = st.form_submit_button("Simpan Target")

        if submitted:
            cursor = conn.cursor()

            cursor.execute(
                """
                INSERT INTO goals (
                    user_id,
                    activity_name,
                    target_duration,
                    target_date,
                    status
                )
                VALUES (?, ?, ?, ?, 'active')
                """,
                (
                    USER_ID,
                    activity_name,
                    target_duration,
                    target_date.isoformat()
                )
            )

            conn.commit()
            st.success("Target berhasil disimpan!")

    st.divider()
    st.subheader("Daftar Target")

    df = pd.read_sql_query(
        """
        SELECT id, activity_name, target_duration,
               target_date, status
        FROM goals
        WHERE user_id = ?
        ORDER BY target_date
        """,
        conn,
        params=(USER_ID,)
    )

    if df.empty:
        st.info("Belum ada target aktivitas.")

    else:
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

finally:
    conn.close()
