import streamlit as st
import pandas as pd
import plotly.express as px
from database.db import get_clustering_history
from modules.llm_integration import generate_recommendation
from modules.analysis_history import save_ai_analysis
from modules.clustering import run_clustering
from database.db import get_connection, save_clustering_result
from modules.analysis_history import get_ai_analysis_history


# =====================================================
# 1. KONFIGURASI
# =====================================================

USER_ID = 1

st.set_page_config(
    page_title="Dashboard Student Activity AI",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 Dashboard Student Activity AI")

st.write(
    "Pusat pemantauan pola aktivitas harian mahasiswa "
    "yang terintegrasi dengan analisis data dan kecerdasan buatan."
)


# =====================================================
# 2. MENGAMBIL DATA AKTIVITAS
# =====================================================

def get_activity_data():

    conn = get_connection()

    try:
        df = pd.read_sql_query(
            """
            SELECT *
            FROM activities
            WHERE user_id = ?
            ORDER BY activity_date ASC
            """,
            conn,
            params=(USER_ID,)
        )

        return df

    finally:
        conn.close()


# =====================================================
# 3. MENGAMBIL DATA TARGET
# =====================================================

def get_goal_data():

    conn = get_connection()

    try:
        df = pd.read_sql_query(
            """
            SELECT *
            FROM goals
            WHERE user_id = ?
            """,
            conn,
            params=(USER_ID,)
        )

        return df

    except Exception:
        return pd.DataFrame()

    finally:
        conn.close()


# =====================================================
# 4. MENGAMBIL DATA RIWAYAT ANALISIS
# =====================================================

def get_latest_analysis():

    try:
        history = get_ai_analysis_history(USER_ID)

        if history:
            return history[0]

        return None

    except Exception:
        return None


df = get_activity_data()
goals = get_goal_data()
latest_analysis = get_latest_analysis()


# =====================================================
# 5. KONVERSI DATA
# =====================================================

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


if not df.empty:

    df["activity_date"] = pd.to_datetime(
        df["activity_date"],
        errors="coerce"
    )

    for column in activity_columns:
        if column in df.columns:
            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )


# =====================================================
# 6. RINGKASAN UTAMA
# =====================================================

st.divider()
st.subheader("📊 Ringkasan Aktivitas Mahasiswa")

if df.empty:

    st.info(
        "Belum ada data aktivitas. "
        "Silakan isi halaman Input Aktivitas."
    )

else:

    total_hari = len(df)
    rata_tidur = df["sleep_duration"].mean()

    rata_belajar = (
        df["self_study_duration"].mean()
        + df["assignment_duration"].mean()
    )

    rata_olahraga = df["exercise_duration"].mean()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Hari Tercatat", total_hari)
    col2.metric("Rata-rata Tidur", f"{rata_tidur:.1f} jam")
    col3.metric("Rata-rata Belajar", f"{rata_belajar:.1f} jam")
    col4.metric("Rata-rata Olahraga", f"{rata_olahraga:.1f} jam")


# =====================================================
# 7. GRAFIK RATA-RATA AKTIVITAS
# =====================================================

st.divider()
st.subheader("📈 Rata-rata Durasi Aktivitas")

if not df.empty:

    available_columns = [
        column for column in activity_columns
        if column in df.columns
    ]

    chart_data = df[available_columns].mean().reset_index()

    chart_data.columns = ["Aktivitas", "Durasi"]

    chart_data["Aktivitas"] = (
        chart_data["Aktivitas"].map(activity_names)
    )

    fig = px.bar(
        chart_data,
        x="Aktivitas",
        y="Durasi",
        text_auto=".2f",
        title="Rata-rata Durasi Setiap Aktivitas"
    )

    fig.update_layout(
        xaxis_title="Jenis Aktivitas",
        yaxis_title="Durasi (Jam)",
        xaxis_tickangle=-30
    )

    st.plotly_chart(fig, use_container_width=True)


# =====================================================
# 8. PERKEMBANGAN AKTIVITAS
# =====================================================

st.divider()
st.subheader("📅 Perkembangan Aktivitas Harian")

if not df.empty:

    selected_activity = st.selectbox(
        "Pilih aktivitas",
        options=[
            column for column in activity_columns
            if column in df.columns
        ],
        format_func=lambda x: activity_names[x]
    )

    fig = px.line(
        df,
        x="activity_date",
        y=selected_activity,
        markers=True,
        title=f"Perkembangan {activity_names[selected_activity]}"
    )

    fig.update_layout(
        xaxis_title="Tanggal",
        yaxis_title="Durasi (Jam)"
    )

    st.plotly_chart(fig, use_container_width=True)


# =====================================================
# 9. RINGKASAN TARGET AKTIVITAS
# =====================================================

st.divider()
st.subheader("🎯 Target Aktivitas")

if goals.empty:

    st.info(
        "Belum ada target aktivitas. "
        "Silakan buat target melalui halaman Target Aktivitas."
    )

else:

    st.write(
        f"Jumlah target aktivitas yang tersimpan: **{len(goals)}**"
    )

    st.dataframe(
        goals,
        use_container_width=True,
        hide_index=True
    )


# =====================================================
# 10. ANALISIS AI TERBARU
# =====================================================

st.divider()
st.subheader("🧠 Analisis AI Terbaru")

if latest_analysis is None:

    st.info(
        "Belum ada hasil analisis AI. "
        "Lakukan analisis melalui halaman Monitoring "
        "atau AI Assistant."
    )

else:

    analysis_id = latest_analysis["id"]
    analysis_type = latest_analysis["analysis_type"]
    analysis_result = latest_analysis["analysis_result"]
    created_at = latest_analysis["created_at"]

    st.caption(
        f"Jenis: {analysis_type} | "
        f"Waktu: {created_at} | "
        f"ID: {analysis_id}"
    )

    with st.expander(
        "Lihat Hasil Analisis AI Terbaru",
        expanded=True
    ):
        st.markdown(analysis_result)


# =====================================================
# 11. RINGKASAN SISTEM
# =====================================================

st.divider()
st.subheader("⚙️ Status Sistem")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Data Aktivitas",
    "Tersedia" if not df.empty else "Belum tersedia"
)

col2.metric("Target Aktivitas", len(goals))

col3.metric(
    "Riwayat Analisis AI",
    len(get_ai_analysis_history(USER_ID))
    if latest_analysis is not None
    else 0
)


# =====================================================
# 12. INFORMASI
# =====================================================

st.divider()

st.caption(
    "Student Activity AI | Sistem Analisis, Monitoring, "
    "dan Optimalisasi Pola Aktivitas Harian Mahasiswa."
)


# =====================================================
# 13. ANALISIS POLA AKTIVITAS DENGAN K-MEANS
# =====================================================

st.divider()
st.subheader("🔬 Analisis Pola Aktivitas dengan K-Means")

st.write(
    "Sistem mengelompokkan pola aktivitas mahasiswa "
    "berdasarkan kemiripan karakteristik aktivitas harian."
)

if len(df) < 6:

    st.warning(
        "Minimal diperlukan 6 hari data aktivitas "
        "untuk menjalankan analisis K-Means."
    )

else:

    if st.button(
        "Jalankan Analisis K-Means",
        type="primary"
    ):

        with st.spinner(
            "Sistem sedang melakukan clustering..."
        ):

            try:

                # Menjalankan K-Means
                clustering_result = run_clustering(df)

                # Menyimpan hasil clustering ke session
                st.session_state["clustering_result"] = (
                    clustering_result
                )

                # Mengambil hasil pengelompokan
                result = clustering_result["result"]

                # Menyiapkan pasangan tanggal dan label cluster
                cluster_labels = list(
                    zip(
                        result["activity_date"].dt.strftime(
                            "%Y-%m-%d"
                        ),
                        result["cluster"]
                    )
                )

                # Menyimpan hasil analisis ke database
                cluster_result_id = save_clustering_result(
                    user_id=USER_ID,
                    date_start=result["activity_date"].min().strftime(
                        "%Y-%m-%d"
                    ),
                    date_end=result["activity_date"].max().strftime(
                        "%Y-%m-%d"
                    ),
                    cluster_labels=cluster_labels,
                    silhouette_score=clustering_result[
                        "silhouette_score"
                    ],
                    model_version="KMeans-v1"
                )

                st.session_state[
                    "latest_cluster_result_id"
                ] = cluster_result_id

                st.success(
                    "Analisis K-Means berhasil dilakukan "
                    "dan hasilnya berhasil disimpan ke database."
                )

                st.caption(
                    f"ID hasil analisis: {cluster_result_id}"
                )

            except Exception as e:

                st.error(
                    f"Gagal melakukan analisis atau menyimpan hasil: {e}"
                )


# =====================================================
# 14. MENAMPILKAN HASIL CLUSTERING
# =====================================================

if st.session_state.get("clustering_result"):

    clustering_result = (
        st.session_state["clustering_result"]
    )

    result = clustering_result["result"]
    profiles = clustering_result["profiles"]

    best_k = clustering_result["best_k"]

    silhouette = clustering_result["silhouette_score"]

    st.markdown("### 📊 Hasil Pengelompokan")

    col1, col2 = st.columns(2)

    col1.metric("Jumlah Cluster", best_k)

    col2.metric(
        "Silhouette Score",
        f"{silhouette:.3f}"
    )

    st.markdown("### 📌 Profil Setiap Cluster")

    st.dataframe(
        profiles,
        use_container_width=True
    )

    st.markdown("### 📈 Distribusi Anggota Cluster")

    cluster_counts = (
        result["cluster"]
        .value_counts()
        .sort_index()
        .reset_index()
    )

    cluster_counts.columns = [
        "Cluster",
        "Jumlah Hari"
    ]

    fig_cluster = px.bar(
        cluster_counts,
        x="Cluster",
        y="Jumlah Hari",
        text_auto=True,
        title="Distribusi Data pada Setiap Cluster"
    )

    st.plotly_chart(
        fig_cluster,
        use_container_width=True
    )

    st.markdown("### 📋 Data Hasil Clustering")

    st.dataframe(
        result,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Catatan: Nomor cluster merupakan label kelompok, "
        "bukan peringkat produktivitas mahasiswa."
    )


# =====================================================
# 15. ANALISIS CLUSTER MENGGUNAKAN GEMINI AI
# =====================================================

st.divider()
st.subheader("🤖 Analisis Cluster dengan Gemini AI")

if st.session_state.get("clustering_result"):

    clustering_result = st.session_state["clustering_result"]

    result = clustering_result["result"]
    profiles = clustering_result["profiles"]

    cluster_options = sorted(
        profiles.index.tolist()
    )

    selected_cluster = st.selectbox(
        "Pilih Cluster yang ingin dianalisis",
        cluster_options,
        format_func=lambda x: f"Cluster {x}"
    )

    selected_profile = profiles.loc[
        selected_cluster
    ].to_dict()

    selected_data = result[
        result["cluster"] == selected_cluster
    ].drop(columns=["cluster"]).to_dict(
        orient="records"
    )

    st.write("**Profil Cluster yang Dipilih:**")

    st.dataframe(
        profiles.loc[[selected_cluster]],
        use_container_width=True
    )

    if st.button(
        "Analisis dengan Gemini AI",
        type="primary",
        key="dashboard_gemini_analysis"
    ):

        with st.spinner(
            "Gemini sedang menganalisis pola aktivitas..."
        ):

            try:

                ai_result = generate_recommendation(
                    activity_data=selected_data,
                    cluster_profile=selected_profile,
                    cluster_label=f"Cluster {selected_cluster}"
                )

                st.session_state[
                    "dashboard_cluster_ai_result"
                ] = ai_result

                save_ai_analysis(
                    user_id=USER_ID,
                    analysis_type="Dashboard - Cluster AI",
                    analysis_result=ai_result
                )

                st.success(
                    "Analisis Gemini berhasil dibuat."
                )

            except Exception as e:

                st.error(
                    f"Gagal melakukan analisis Gemini: {e}"
                )

    if st.session_state.get(
        "dashboard_cluster_ai_result"
    ):

        st.markdown("### Hasil Analisis Gemini")

        st.markdown(
            st.session_state[
                "dashboard_cluster_ai_result"
            ]
        )

else:

    st.info(
        "Jalankan analisis K-Means terlebih dahulu "
        "untuk menggunakan fitur Gemini AI."
    )

# =====================================================
# 16. RIWAYAT ANALISIS K-MEANS
# =====================================================

st.divider()
st.subheader("📚 Riwayat Analisis K-Means")

try:

    clustering_history = get_clustering_history(USER_ID)

    if not clustering_history:

        st.info(
            "Belum ada riwayat analisis K-Means."
        )

    else:

        history_df = pd.DataFrame(clustering_history)

        # Mengambil data analisis utama
        analysis_df = (
            history_df[
                [
                    "id",
                    "date_start",
                    "date_end",
                    "silhouette_score",
                    "model_version",
                    "analyzed_at"
                ]
            ]
            .drop_duplicates(subset=["id"])
            .reset_index(drop=True)
        )

        analysis_df.columns = [
            "ID Analisis",
            "Tanggal Mulai",
            "Tanggal Akhir",
            "Silhouette Score",
            "Versi Model",
            "Waktu Analisis"
        ]

        st.write(
            f"Total analisis tersimpan: **{len(analysis_df)}**"
        )

        st.dataframe(
            analysis_df,
            use_container_width=True,
            hide_index=True
        )

        st.markdown("### 🔎 Detail Label Cluster")

        selected_history_id = st.selectbox(
            "Pilih ID analisis",
            options=history_df["id"].dropna().unique().tolist()
        )

        detail_df = history_df[
            history_df["id"] == selected_history_id
        ][
            [
                "activity_date",
                "activity_cluster"
            ]
        ].dropna()

        detail_df = detail_df.rename(
            columns={
                "activity_date": "Tanggal Aktivitas",
                "activity_cluster": "Label Cluster"
            }
        )

        st.dataframe(
            detail_df,
            use_container_width=True,
            hide_index=True
        )

except Exception as e:

    st.error(
        f"Gagal mengambil riwayat clustering: {e}"
    )

# =====================================================
# 17. PERBANDINGAN HASIL CLUSTERING
# =====================================================

st.divider()
st.subheader("📊 Perbandingan Hasil Clustering")

try:

    comparison_history = get_clustering_history(USER_ID)

    if not comparison_history:

        st.info(
            "Belum tersedia data untuk perbandingan clustering."
        )

    else:

        comparison_df = pd.DataFrame(comparison_history)

        analysis_comparison = (
            comparison_df[
                [
                    "id",
                    "analyzed_at",
                    "silhouette_score"
                ]
            ]
            .drop_duplicates(subset=["id"])
            .sort_values("analyzed_at")
            .reset_index(drop=True)
        )

        if len(analysis_comparison) < 2:

            st.info(
                "Diperlukan minimal dua analisis K-Means "
                "untuk melakukan perbandingan."
            )

        else:

            st.write(
                "Perbandingan kualitas pengelompokan "
                "berdasarkan Silhouette Score."
            )

            fig_comparison = px.line(
                analysis_comparison,
                x="analyzed_at",
                y="silhouette_score",
                markers=True,
                text="silhouette_score",
                title="Perkembangan Silhouette Score"
            )

            fig_comparison.update_layout(
                xaxis_title="Waktu Analisis",
                yaxis_title="Silhouette Score"
            )

            st.plotly_chart(
                fig_comparison,
                use_container_width=True
            )

            latest_score = analysis_comparison.iloc[-1][
                "silhouette_score"
            ]

            previous_score = analysis_comparison.iloc[-2][
                "silhouette_score"
            ]

            difference = latest_score - previous_score

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Analisis Terbaru",
                f"{latest_score:.3f}"
            )

            col2.metric(
                "Analisis Sebelumnya",
                f"{previous_score:.3f}"
            )

            col3.metric(
                "Perubahan Score",
                f"{difference:+.3f}"
            )

            st.caption(
                "Silhouette Score yang lebih tinggi menunjukkan "
                "pemisahan cluster yang lebih baik pada data "
                "dan konfigurasi analisis tersebut."
            )

except Exception as e:

    st.error(
        f"Gagal membandingkan hasil clustering: {e}"
    )
