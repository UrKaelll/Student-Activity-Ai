
import streamlit as st
import pandas as pd
import sqlite3

from pathlib import Path

from modules.clustering import run_clustering

from modules.cluster_profiling import (
    interpret_cluster,
    generate_cluster_profile
)


# =====================================================
# 1. KONFIGURASI HALAMAN
# =====================================================

st.title("📊 Analisis Aktivitas Mahasiswa")

st.write(
    "Analisis pola aktivitas mahasiswa menggunakan "
    "algoritma K-Means Clustering."
)

st.divider()

DB_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "student_activity.db"
)

USER_ID = 1

FEATURES = [
    "sleep_duration",
    "lecture_duration",
    "self_study_duration",
    "assignment_duration",
    "entertainment_duration",
    "social_media_duration",
    "exercise_duration",
    "other_duration"
]


# =====================================================
# 2. MENGAMBIL DATA AKTIVITAS
# =====================================================

if not DB_PATH.exists():

    st.error(
        "Database aktivitas tidak ditemukan."
    )

    st.stop()

try:

    with sqlite3.connect(DB_PATH) as conn:

        df = pd.read_sql_query(
            """
            SELECT *
            FROM activities
            WHERE user_id = ?
            ORDER BY activity_date
            """,
            conn,
            params=(USER_ID,)
        )

except sqlite3.Error as error:

    st.error(
        f"Gagal mengambil data aktivitas: {error}"
    )

    st.stop()


# =====================================================
# 3. VALIDASI DATA
# =====================================================

if df.empty:

    st.warning(
        "Belum ada data aktivitas."
    )

    st.info(
        "Silakan masukkan data melalui halaman Input Aktivitas."
    )

    st.stop()

missing_features = [
    feature
    for feature in FEATURES
    if feature not in df.columns
]

if missing_features:

    st.error(
        f"Kolom aktivitas tidak ditemukan: {missing_features}"
    )

    st.stop()

st.subheader("Dataset Aktivitas")

st.write(
    f"Jumlah catatan aktivitas: {len(df)} hari"
)

st.dataframe(
    df[
        [
            "activity_date",
            *FEATURES
        ]
    ],
    use_container_width=True,
    hide_index=True
)

st.divider()


# =====================================================
# 4. STATISTIK DESKRIPTIF
# =====================================================

st.subheader("Statistik Deskriptif")

st.dataframe(
    df[FEATURES].describe().round(2),
    use_container_width=True
)

col1, col2 = st.columns(2)

col1.metric(
    "Jumlah Data",
    len(df)
)

col2.metric(
    "Jumlah Variabel",
    len(FEATURES)
)

st.divider()


# =====================================================
# 5. PROSES K-MEANS
# =====================================================

st.subheader("Proses K-Means Clustering")

if st.button(
    "Jalankan Analisis K-Means",
    type="primary",
    use_container_width=True
):

    try:

        with st.spinner(
            "Sedang menganalisis pola aktivitas..."
        ):

            analysis = run_clustering(df)

            result = analysis["result"]

            profiles = analysis["profiles"]

            evaluation = analysis["evaluation"]

            # -----------------------------------------
            # MEMBENTUK PROFIL TERSTRUKTUR
            # -----------------------------------------

            cluster_profile_details = {}

            for cluster_id, profile in profiles.iterrows():

                cluster_profile_details[int(cluster_id)] = (
                    generate_cluster_profile(profile)
                )

            # -----------------------------------------
            # MENYIMPAN HASIL KE SESSION STATE
            # -----------------------------------------

            st.session_state["cluster_result"] = result

            st.session_state["cluster_profiles"] = profiles

            st.session_state["cluster_profile_details"] = (
                cluster_profile_details
            )

            st.session_state["cluster_score"] = (
                analysis["silhouette_score"]
            )

            st.session_state["cluster_k"] = (
                analysis["best_k"]
            )

            st.session_state["cluster_evaluation"] = evaluation

        st.success(
            "Analisis K-Means dan pembentukan profil cluster berhasil!"
        )

    except ValueError as error:

        st.error(str(error))

    except Exception as error:

        st.error(
            f"Terjadi kesalahan: {error}"
        )


# =====================================================
# 6. MENAMPILKAN HASIL CLUSTERING
# =====================================================

if "cluster_result" in st.session_state:

    result = st.session_state["cluster_result"]

    profiles = st.session_state["cluster_profiles"]

    profile_details = st.session_state.get(
        "cluster_profile_details",
        {}
    )

    evaluation = st.session_state["cluster_evaluation"]

    st.divider()

    st.subheader("Hasil Evaluasi K-Means")


    # =================================================
    # 6A. METRIK UTAMA
    # =================================================

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Jumlah Cluster Terbaik",
        evaluation["best_k"]
    )

    col2.metric(
        "Silhouette Score",
        f"{evaluation['silhouette_score']:.3f}"
    )

    col3.metric(
        "Jumlah Data",
        evaluation["total_samples"]
    )

    st.caption(
        "Silhouette Score mengukur kekompakan dan "
        "pemisahan cluster. Nilai yang lebih tinggi "
        "umumnya menunjukkan struktur cluster yang lebih baik."
    )


    # =================================================
    # 6B. INTERPRETASI KUALITAS CLUSTER
    # =================================================

    st.subheader("Interpretasi Kualitas Cluster")

    st.info(
        evaluation["silhouette_interpretation"]
    )

    st.write(
        evaluation["cluster_warning"]
    )

    st.write(
        evaluation["distribution_warning"]
    )

    if evaluation["constant_features"]:

        st.warning(
            "Fitur dengan nilai konstan: "
            + ", ".join(evaluation["constant_features"])
        )


    # =================================================
    # 6C. DISTRIBUSI ANGGOTA CLUSTER
    # =================================================

    st.subheader("Distribusi Anggota Cluster")

    cluster_sizes = pd.DataFrame(
        [
            {
                "Cluster": f"Cluster {cluster_id}",
                "Jumlah Anggota": jumlah,
                "Distribusi (%)": evaluation[
                    "cluster_distribution"
                ][cluster_id]
            }
            for cluster_id, jumlah
            in evaluation["cluster_sizes"].items()
        ]
    )

    st.dataframe(
        cluster_sizes,
        use_container_width=True,
        hide_index=True
    )

    st.bar_chart(
        cluster_sizes.set_index("Cluster")[
            ["Jumlah Anggota"]
        ]
    )


    # =================================================
    # 6D. EVALUASI SETIAP K
    # =================================================

    st.subheader(
        "Perbandingan Silhouette Score Setiap K"
    )

    candidate_results = pd.DataFrame(
        evaluation["candidate_results"]
    )

    if not candidate_results.empty:

        candidate_display = candidate_results[
            [
                "k",
                "silhouette_score",
                "min_cluster_size",
                "is_balanced"
            ]
        ].rename(
            columns={
                "k": "Jumlah Cluster (K)",
                "silhouette_score": "Silhouette Score",
                "min_cluster_size": "Ukuran Cluster Terkecil",
                "is_balanced": "Minimal 2 Anggota per Cluster"
            }
        )

        st.dataframe(
            candidate_display,
            use_container_width=True,
            hide_index=True
        )

        chart_data = candidate_display[
            [
                "Jumlah Cluster (K)",
                "Silhouette Score"
            ]
        ].set_index("Jumlah Cluster (K)")

        st.line_chart(chart_data)

        st.caption(
            "Jumlah cluster terbaik dipilih berdasarkan "
            "Silhouette Score tertinggi."
        )


    # =================================================
    # 6E. HASIL PENGELOMPOKAN DATA
    # =================================================

    st.divider()

    st.subheader("Hasil Pengelompokan Data")

    st.dataframe(
        result[
            [
                "activity_date",
                "cluster"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )


    # =================================================
    # 6F. PROFIL RATA-RATA CLUSTER
    # =================================================

    st.divider()

    st.subheader("Profil Aktivitas Setiap Cluster")

    st.caption(
        "Angka menunjukkan rata-rata durasi aktivitas "
        "dalam satuan jam per hari."
    )

    st.dataframe(
        profiles,
        use_container_width=True
    )


    # =================================================
    # 6G. INTERPRETASI DAN PROFIL TERSTRUKTUR
    # =================================================

    st.divider()

    st.subheader(
        "Karakteristik dan Interpretasi Cluster"
    )

    for cluster_id, profile in profiles.iterrows():

        cluster_id = int(cluster_id)

        with st.expander(
            f"Interpretasi Cluster {cluster_id}",
            expanded=False
        ):

            # -----------------------------------------
            # INTERPRETASI TEKS
            # -----------------------------------------

            st.markdown("**Interpretasi Karakteristik**")

            st.write(
                interpret_cluster(profile)
            )

            # -----------------------------------------
            # PROFIL TERSTRUKTUR
            # -----------------------------------------

            details = profile_details.get(cluster_id)

            if details:

                st.markdown(
                    "**Aktivitas dengan Durasi Tertinggi**"
                )

                st.write(
                    ", ".join(
                        details["dominant_activity"]["activities"]
                    )
                    + f" — {details['dominant_activity']['duration']} jam"
                )

                st.markdown(
                    "**Aktivitas dengan Durasi Terendah**"
                )

                st.write(
                    ", ".join(
                        details["lowest_activity"]["activities"]
                    )
                    + f" — {details['lowest_activity']['duration']} jam"
                )

                st.markdown(
                    "**Data Profil Terstruktur**"
                )

                st.json(details)

            else:

                st.warning(
                    "Profil terstruktur belum tersedia. "
                    "Jalankan ulang analisis K-Means."
                )

            # -----------------------------------------
            # RATA-RATA AKTIVITAS
            # -----------------------------------------

            st.markdown(
                "**Rata-rata Durasi Aktivitas (Jam)**"
            )

            st.json(
                profile.to_dict()
            )


    # =================================================
    # 6H. STATUS INTEGRASI AI
    # =================================================

    st.divider()

    st.subheader(
        "Integrasi Profil dengan AI Assistant"
    )

    if profile_details:

        st.success(
            "Profil seluruh cluster berhasil dibentuk "
            "dan disimpan ke session state."
        )

        st.write(
            f"Jumlah profil terstruktur: {len(profile_details)} cluster."
        )

        st.caption(
            "Data profil ini dapat digunakan sebagai konteks "
            "untuk menghasilkan interpretasi dan rekomendasi "
            "pada halaman AI Assistant."
        )

    else:

        st.warning(
            "Profil cluster belum tersedia. "
            "Jalankan analisis K-Means terlebih dahulu."
        )


    # =================================================
    # 6I. KESIMPULAN EVALUASI
    # =================================================

    st.divider()

    st.subheader("Kesimpulan Evaluasi")

    score = evaluation["silhouette_score"]

    if score >= 0.70:

        st.success(
            "Pemisahan cluster tergolong kuat."
        )

    elif score >= 0.50:

        st.info(
            "Pemisahan cluster tergolong cukup baik."
        )

    elif score >= 0.25:

        st.warning(
            "Pemisahan cluster masih moderat. "
            "Beberapa cluster mungkin memiliki "
            "karakteristik yang tumpang tindih."
        )

    else:

        st.error(
            "Pemisahan cluster masih lemah. "
            "Perlu evaluasi lebih lanjut terhadap data "
            "dan karakteristik cluster."
        )

    st.write(
        f"Model memilih **{evaluation['best_k']} cluster** "
        f"dengan Silhouette Score **{score:.3f}**."
    )

    st.caption(
        "Kategori skor merupakan panduan interpretasi praktis, "
        "bukan standar universal validitas clustering. "
        "Nomor cluster bukan peringkat produktivitas."
    )
