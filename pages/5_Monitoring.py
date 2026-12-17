
import streamlit as st
import pandas as pd
import plotly.express as px

from database.db import get_connection

from modules.monitoring import (
    detect_activity_conditions,
    compare_activity_periods
)

from modules.llm_integration import (
    generate_monitoring_insight,
    generate_activity_comparison_insight
)

from modules.analysis_history import save_ai_analysis


# =====================================================
# 1. KONFIGURASI
# =====================================================

USER_ID = 1

st.set_page_config(
    page_title="Monitoring Aktivitas",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Monitoring Aktivitas Mahasiswa")

st.write(
    "Halaman untuk memantau pola aktivitas harian "
    "mahasiswa, mendeteksi kondisi aktivitas, "
    "membandingkan perubahan pola aktivitas, "
    "dan memperoleh analisis menggunakan Gemini AI."
)


# =====================================================
# 2. MENGAMBIL DATA AKTIVITAS
# =====================================================

def get_activity_data(user_id):

    conn = get_connection()

    try:

        df = pd.read_sql_query(
            """
            SELECT *
            FROM activities
            WHERE user_id = ?
            ORDER BY activity_date DESC
            """,
            conn,
            params=(user_id,)
        )

        return df

    finally:
        conn.close()


df = get_activity_data(USER_ID)


# =====================================================
# 3. MEMERIKSA DATA
# =====================================================

if df.empty:

    st.warning(
        "Belum ada data aktivitas mahasiswa. "
        "Silakan masukkan data melalui halaman Input Aktivitas."
    )

    st.stop()


# =====================================================
# 4. KONVERSI DAN VALIDASI DATA
# =====================================================

df["activity_date"] = pd.to_datetime(
    df["activity_date"],
    errors="coerce"
)

activity_columns = [
    "sleep_duration",
    "lecture_duration",
    "self_study_duration",
    "assignment_duration",
    "entertainment_duration",
    "social_media_duration",
    "exercise_duration",
    "other_duration"
]

activity_names = {
    "sleep_duration": "Tidur",
    "lecture_duration": "Perkuliahan",
    "self_study_duration": "Belajar Mandiri",
    "assignment_duration": "Mengerjakan Tugas",
    "entertainment_duration": "Hiburan",
    "social_media_duration": "Media Sosial",
    "exercise_duration": "Olahraga",
    "other_duration": "Aktivitas Lain"
}

available_columns = [
    column
    for column in activity_columns
    if column in df.columns
]

missing_columns = [
    column
    for column in activity_columns
    if column not in df.columns
]

if missing_columns:

    st.error(
        "Kolom aktivitas berikut tidak ditemukan: "
        + ", ".join(missing_columns)
    )

    st.stop()


for column in activity_columns:

    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )


# =====================================================
# 5. RINGKASAN AKTIVITAS
# =====================================================

st.divider()

st.subheader("📌 Ringkasan Aktivitas")

averages = df[activity_columns].mean()

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Jumlah Hari Pencatatan",
    len(df)
)

col2.metric(
    "Rata-rata Tidur",
    f"{averages['sleep_duration']:.2f} jam"
)

total_study = (
    averages["self_study_duration"]
    + averages["assignment_duration"]
)

col3.metric(
    "Rata-rata Belajar",
    f"{total_study:.2f} jam"
)

col4.metric(
    "Rata-rata Olahraga",
    f"{averages['exercise_duration']:.2f} jam"
)


# =====================================================
# 6. GRAFIK RATA-RATA AKTIVITAS
# =====================================================

st.divider()

st.subheader("📈 Visualisasi Rata-rata Aktivitas")

chart_df = (
    df[activity_columns]
    .mean()
    .reset_index()
)

chart_df.columns = [
    "Aktivitas",
    "Rata-rata Durasi"
]

chart_df["Aktivitas"] = (
    chart_df["Aktivitas"].map(activity_names)
)

fig = px.bar(
    chart_df,
    x="Aktivitas",
    y="Rata-rata Durasi",
    title="Rata-rata Durasi Setiap Aktivitas",
    text_auto=".2f"
)

fig.update_layout(
    xaxis_title="Jenis Aktivitas",
    yaxis_title="Durasi (Jam)",
    xaxis_tickangle=-30
)

st.plotly_chart(
    fig,
    use_container_width=True
)


# =====================================================
# 7. GRAFIK PERKEMBANGAN AKTIVITAS
# =====================================================

st.divider()

st.subheader("📅 Perkembangan Aktivitas Harian")

selected_activity = st.selectbox(
    "Pilih aktivitas yang ingin dipantau",
    options=activity_columns,
    format_func=lambda x: activity_names.get(x, x)
)

daily_df = df[
    ["activity_date", selected_activity]
].dropna().sort_values("activity_date")

if not daily_df.empty:

    fig_daily = px.line(
        daily_df,
        x="activity_date",
        y=selected_activity,
        markers=True,
        title="Perkembangan Aktivitas Harian"
    )

    fig_daily.update_layout(
        xaxis_title="Tanggal",
        yaxis_title="Durasi (Jam)"
    )

    st.plotly_chart(
        fig_daily,
        use_container_width=True
    )

else:

    st.info(
        "Belum tersedia data untuk aktivitas yang dipilih."
    )


# =====================================================
# 8. TABEL DATA AKTIVITAS
# =====================================================

st.divider()

st.subheader("📋 Riwayat Data Aktivitas")

st.dataframe(
    df.sort_values(
        "activity_date",
        ascending=False
    ),
    use_container_width=True,
    hide_index=True
)


# =====================================================
# 9. DETEKSI KONDISI AKTIVITAS OTOMATIS
# =====================================================

st.divider()

st.subheader("🤖 Deteksi Kondisi Aktivitas")

conditions = detect_activity_conditions(df)

for condition in conditions:
    st.info(condition)


# =====================================================
# 10. ANALISIS MONITORING MENGGUNAKAN GEMINI
# =====================================================

st.divider()

st.subheader("🧠 Analisis Monitoring oleh Gemini AI")

if "monitoring_ai_result" not in st.session_state:
    st.session_state["monitoring_ai_result"] = None


if st.button(
    "Analisis Aktivitas dengan Gemini",
    type="primary",
    key="btn_monitoring_ai"
):

    with st.spinner(
        "Gemini sedang menganalisis aktivitas mahasiswa..."
    ):

        try:

            result = generate_monitoring_insight(
                activity_data=df.to_dict(
                    orient="records"
                ),
                detected_conditions=conditions
            )

            if not result:
                raise ValueError(
                    "Gemini tidak menghasilkan jawaban."
                )

            st.session_state["monitoring_ai_result"] = result

            save_ai_analysis(
                user_id=USER_ID,
                analysis_type="Monitoring",
                analysis_result=result
            )

            st.success(
                "Analisis berhasil dibuat dan disimpan "
                "ke riwayat analisis."
            )

        except Exception as error:

            st.error(
                f"Gagal melakukan analisis: {error}"
            )


if st.session_state["monitoring_ai_result"]:

    st.subheader("📑 Hasil Analisis Monitoring")

    st.markdown(
        st.session_state["monitoring_ai_result"]
    )


# =====================================================
# 11. PERBANDINGAN PERIODE AKTIVITAS
# =====================================================

st.divider()

st.subheader("📊 Perbandingan Pola Aktivitas")

st.write(
    "Fitur ini membandingkan rata-rata aktivitas "
    "pada periode sebelumnya dengan periode terbaru."
)

if "activity_comparison_data" not in st.session_state:
    st.session_state["activity_comparison_data"] = None

if "comparison_ai_result" not in st.session_state:
    st.session_state["comparison_ai_result"] = None


if st.button(
    "Bandingkan Perubahan Aktivitas",
    type="primary",
    key="btn_compare_activity"
):

    try:

        comparison_data = compare_activity_periods(df)

        st.session_state["activity_comparison_data"] = (
            comparison_data
        )

        st.session_state["comparison_ai_result"] = None

        st.success(
            "Perbandingan aktivitas berhasil dibuat."
        )

    except ValueError as error:

        st.warning(str(error))

    except Exception as error:

        st.error(
            f"Gagal membandingkan aktivitas: {error}"
        )


# =====================================================
# 12. MENAMPILKAN HASIL PERBANDINGAN
# =====================================================

comparison_data = st.session_state["activity_comparison_data"]

if comparison_data:

    st.subheader("📈 Hasil Perbandingan Aktivitas")

    previous_period = comparison_data["previous_period"]
    recent_period = comparison_data["recent_period"]

    col1, col2 = st.columns(2)

    col1.metric(
        "Periode Sebelumnya",
        f"{previous_period['start']} s.d. {previous_period['end']}"
    )

    col2.metric(
        "Periode Terbaru",
        f"{recent_period['start']} s.d. {recent_period['end']}"
    )

    st.caption(
        f"Jumlah pencatatan periode sebelumnya: "
        f"{previous_period['total_records']} | "
        f"Jumlah pencatatan periode terbaru: "
        f"{recent_period['total_records']}"
    )

    comparison_df = pd.DataFrame(
        comparison_data["comparisons"]
    )

    if not comparison_df.empty:

        comparison_df["activity"] = (
            comparison_df["activity"].map(
                lambda x: activity_names.get(x, x)
            )
        )

        comparison_df = comparison_df.rename(
            columns={
                "activity": "Aktivitas",
                "previous_average": "Rata-rata Sebelumnya",
                "recent_average": "Rata-rata Terbaru",
                "difference": "Perubahan (Jam)",
                "percentage_change": "Perubahan (%)",
                "direction": "Arah Perubahan"
            }
        )

        st.dataframe(
            comparison_df,
            use_container_width=True,
            hide_index=True
        )

        # ---------------------------------------------
        # GRAFIK PERBANDINGAN
        # ---------------------------------------------

        fig_comparison = px.bar(
            comparison_df,
            x="Aktivitas",
            y=[
                "Rata-rata Sebelumnya",
                "Rata-rata Terbaru"
            ],
            barmode="group",
            title="Perbandingan Durasi Aktivitas"
        )

        fig_comparison.update_layout(
            xaxis_title="Jenis Aktivitas",
            yaxis_title="Durasi (Jam)",
            xaxis_tickangle=-30
        )

        st.plotly_chart(
            fig_comparison,
            use_container_width=True
        )

        # ---------------------------------------------
        # RINGKASAN ARAH PERUBAHAN
        # ---------------------------------------------

        direction_counts = comparison_data["comparisons"]

        increased = sum(
            1 for item in direction_counts
            if item["direction"] == "Meningkat"
        )

        decreased = sum(
            1 for item in direction_counts
            if item["direction"] == "Menurun"
        )

        stable = sum(
            1 for item in direction_counts
            if item["direction"] == "Stabil"
        )

        st.subheader("📌 Ringkasan Perubahan")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Aktivitas Meningkat",
            increased
        )

        col2.metric(
            "Aktivitas Menurun",
            decreased
        )

        col3.metric(
            "Aktivitas Stabil",
            stable
        )

    else:

        st.warning(
            "Tidak tersedia data yang cukup untuk ditampilkan."
        )


# =====================================================
# 13. ANALISIS PERBANDINGAN MENGGUNAKAN GEMINI
# =====================================================

if comparison_data:

    st.divider()

    st.subheader(
        "🧠 Interpretasi Perubahan oleh Gemini AI"
    )

    if st.button(
        "Analisis Perubahan dengan Gemini",
        type="primary",
        key="btn_comparison_ai"
    ):

        with st.spinner(
            "Gemini sedang menganalisis perubahan pola aktivitas..."
        ):

            try:

                result = generate_activity_comparison_insight(
                    comparison_data
                )

                if not result:
                    raise ValueError(
                        "Gemini tidak menghasilkan analisis."
                    )

                st.session_state["comparison_ai_result"] = result

                save_ai_analysis(
                    user_id=USER_ID,
                    analysis_type="Perbandingan Pola Aktivitas",
                    analysis_result=result
                )

                st.success(
                    "Analisis perbandingan berhasil dibuat "
                    "dan disimpan ke riwayat AI."
                )

            except Exception as error:

                st.error(
                    f"Gagal menganalisis perubahan aktivitas: {error}"
                )


# =====================================================
# 14. MENAMPILKAN HASIL ANALISIS PERBANDINGAN
# =====================================================

if st.session_state["comparison_ai_result"]:

    st.divider()

    st.subheader("📑 Hasil Interpretasi Gemini AI")

    st.markdown(
        st.session_state["comparison_ai_result"]
    )

    st.caption(
        "Hasil analisis perbandingan tersimpan "
        "di database riwayat analisis AI."
    )


# =====================================================
# 15. MUAT ULANG DATA
# =====================================================

st.divider()

if st.button(
    "🔄 Muat Ulang Data Monitoring",
    key="btn_refresh_monitoring"
):

    st.session_state["activity_comparison_data"] = None
    st.session_state["comparison_ai_result"] = None
    st.session_state["monitoring_ai_result"] = None

    st.rerun()
