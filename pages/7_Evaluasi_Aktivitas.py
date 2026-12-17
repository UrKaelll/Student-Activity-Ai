
import streamlit as st
import pandas as pd

from datetime import date, timedelta
from database.db import get_connection
from modules.llm_integration import generate_evaluation_recommendation
USER_ID = 1

st.title("📊 Evaluasi Aktivitas Mahasiswa")
st.write(
    "Evaluasi pencapaian target berdasarkan rata-rata "
    "aktivitas selama 7 hari terakhir."
)

# Hubungan nama aktivitas dengan kolom database
ACTIVITY_COLUMNS = {
    "Tidur": "sleep_duration",
    "Belajar Mandiri": "self_study_duration",
    "Mengerjakan Tugas": "assignment_duration",
    "Olahraga": "exercise_duration",
    "Hiburan": "entertainment_duration",
    "Media Sosial": "social_media_duration"
}

today = date.today()
start_date = today - timedelta(days=6)

conn = get_connection()

try:
    goals = pd.read_sql_query(
        """
        SELECT id, activity_name, target_duration,
               target_date, status
        FROM goals
        WHERE user_id = ?
        AND status = 'active'
        ORDER BY target_date
        """,
        conn,
        params=(USER_ID,)
    )

    activities = pd.read_sql_query(
        """
        SELECT *
        FROM activities
        WHERE user_id = ?
        AND activity_date BETWEEN ? AND ?
        ORDER BY activity_date
        """,
        conn,
        params=(
            USER_ID,
            start_date.isoformat(),
            today.isoformat()
        )
    )

finally:
    conn.close()

st.subheader("Periode Evaluasi")
st.write(
    f"{start_date.strftime('%d-%m-%Y')} "
    f"sampai {today.strftime('%d-%m-%Y')}"
)

st.divider()

if goals.empty:
    st.info("Belum ada target aktif. Buat target terlebih dahulu.")

elif activities.empty:
    st.warning(
        "Belum ada data aktivitas dalam 7 hari terakhir. "
        "Masukkan data aktivitas terlebih dahulu."
    )

else:
    results = []

    for _, goal in goals.iterrows():
        activity_name = goal["activity_name"]
        column = ACTIVITY_COLUMNS.get(activity_name)

        if column is None:
            continue

        target = float(goal["target_duration"])
        actual = float(activities[column].mean())

        achievement = (actual / target * 100) if target > 0 else 0

        if achievement >= 100:
            status = "Target tercapai"
            recommendation = (
                "Pertahankan pola aktivitas ini."
            )
        elif achievement >= 75:
            status = "Hampir tercapai"
            recommendation = (
                "Tingkatkan durasi aktivitas secara bertahap."
            )
        else:
            status = "Belum tercapai"
            recommendation = (
                "Susun kembali jadwal agar target lebih realistis."
            )

        results.append({
            "Aktivitas": activity_name,
            "Target (jam/hari)": round(target, 2),
            "Aktual rata-rata (jam/hari)": round(actual, 2),
            "Pencapaian (%)": round(achievement, 2),
            "Status": status,
            "Rekomendasi": recommendation,
            "Batas Target": goal["target_date"]
        })

    if results:
        df = pd.DataFrame(results)

        st.subheader("Hasil Evaluasi")

        for _, row in df.iterrows():
            with st.container(border=True):
                st.markdown(f"### {row['Aktivitas']}")

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Target",
                    f"{row['Target (jam/hari)']} jam"
                )

                col2.metric(
                    "Aktual rata-rata",
                    f"{row['Aktual rata-rata (jam/hari)']} jam"
                )

                col3.metric(
                    "Pencapaian",
                    f"{row['Pencapaian (%)']}%"
                )

                st.progress(
                    min(row["Pencapaian (%)"] / 100, 1.0)
                )

                st.write(f"**Status:** {row['Status']}")
                st.write(
                    f"**Rekomendasi:** {row['Rekomendasi']}"
                )

                st.caption(
                    f"Batas target: {row['Batas Target']}"
                )

        st.divider()
        st.subheader("Rekapitulasi Evaluasi")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.warning(
            "Tidak ditemukan aktivitas yang sesuai dengan "
            "target yang tersedia."
        )

st.divider()

st.subheader("🤖 Evaluasi Menggunakan Gemini AI")

if st.button("Analisis Evaluasi dengan Gemini", type="primary"):

    with st.spinner("Gemini sedang menganalisis aktivitas..."):

        try:
            evaluation_data = df.to_dict(orient="records")

            ai_result = generate_evaluation_recommendation(
                evaluation_data
            )

            st.session_state["evaluation_ai_result"] = ai_result

        except Exception as e:
            st.error(f"Gagal melakukan evaluasi AI: {e}")

if st.session_state.get("evaluation_ai_result"):
    st.markdown("### Hasil Analisis Gemini")

    st.markdown(
        st.session_state["evaluation_ai_result"]
    )
