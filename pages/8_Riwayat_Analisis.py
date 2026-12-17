
import streamlit as st
import pandas as pd

from modules.analysis_history import get_ai_analysis_history

from database.db import (
    get_clustering_history_summary,
    get_clustering_detail
)


# =====================================================
# 1. KONFIGURASI
# =====================================================

USER_ID = 1

st.set_page_config(
    page_title="Riwayat Analisis",
    page_icon="📚",
    layout="wide"
)

st.title("📚 Riwayat Analisis")

st.write(
    "Halaman untuk melihat kembali riwayat analisis "
    "aktivitas mahasiswa menggunakan K-Means dan Gemini AI."
)


# =====================================================
# 2. MENGAMBIL RIWAYAT DATA
# =====================================================

def load_ai_history():

    try:
        return get_ai_analysis_history(USER_ID)

    except Exception as error:
        st.error(f"Gagal mengambil riwayat AI: {error}")
        return []


def load_clustering_history():

    try:
        return get_clustering_history_summary(USER_ID)

    except Exception as error:
        st.error(
            f"Gagal mengambil riwayat K-Means: {error}"
        )
        return []


ai_history = load_ai_history()
clustering_history = load_clustering_history()


# =====================================================
# 3. RINGKASAN RIWAYAT
# =====================================================

st.divider()

st.subheader("📊 Ringkasan Riwayat")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Analisis AI",
    len(ai_history)
)

col2.metric(
    "Total Analisis K-Means",
    len(clustering_history)
)

monitoring_count = sum(
    1 for item in ai_history
    if item["analysis_type"] == "Monitoring"
)

col3.metric(
    "Analisis Monitoring",
    monitoring_count
)


# =====================================================
# 4. RIWAYAT K-MEANS
# =====================================================

st.divider()

st.header("🤖 Riwayat Analisis K-Means")

if not clustering_history:

    st.info(
        "Belum ada riwayat analisis K-Means. "
        "Silakan lakukan analisis melalui halaman "
        "Analisis Aktivitas."
    )

else:

    st.subheader("Daftar Analisis")

    clustering_df = pd.DataFrame(clustering_history)

    display_columns = [
        "id",
        "date_start",
        "date_end",
        "silhouette_score",
        "total_activities",
        "total_clusters",
        "model_version",
        "analyzed_at"
    ]

    st.dataframe(
        clustering_df[display_columns],
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.subheader("🔎 Detail Hasil Clustering")

    history_options = {
        (
            f"ID {item['id']} | "
            f"{item['date_start']} s.d. {item['date_end']} | "
            f"Silhouette: {item['silhouette_score']:.4f}"
        ): item["id"]
        for item in clustering_history
    }

    selected_history = st.selectbox(
        "Pilih riwayat analisis:",
        options=list(history_options.keys())
    )

    selected_id = history_options[selected_history]

    try:

        detail = get_clustering_detail(
            cluster_result_id=selected_id,
            user_id=USER_ID
        )

        if detail:

            first_record = detail[0]

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Silhouette Score",
                f"{first_record['silhouette_score']:.4f}"
            )

            col2.metric(
                "Total Aktivitas",
                len([
                    item for item in detail
                    if item["activity_date"] is not None
                ])
            )

            col3.metric(
                "Model",
                first_record["model_version"]
            )

            st.write(
                f"**Periode:** {first_record['date_start']} "
                f"sampai {first_record['date_end']}"
            )

            st.write(
                f"**Waktu Analisis:** "
                f"{first_record['analyzed_at']}"
            )

            detail_df = pd.DataFrame(detail)

            detail_df = detail_df[
                detail_df["activity_date"].notna()
            ]

            if not detail_df.empty:

                detail_df = detail_df[
                    ["activity_date", "activity_cluster"]
                ].rename(
                    columns={
                        "activity_date": "Tanggal Aktivitas",
                        "activity_cluster": "Label Cluster"
                    }
                )

                st.subheader("Label Cluster Setiap Aktivitas")

                st.dataframe(
                    detail_df,
                    use_container_width=True,
                    hide_index=True
                )

                cluster_distribution = (
                    detail_df["Label Cluster"]
                    .value_counts()
                    .sort_index()
                )

                st.subheader("Distribusi Cluster")

                distribution_df = pd.DataFrame({
                    "Cluster": [
                        f"Cluster {label}"
                        for label in cluster_distribution.index
                    ],
                    "Jumlah Aktivitas": cluster_distribution.values
                })

                st.bar_chart(
                    distribution_df.set_index("Cluster")
                )

            else:

                st.warning(
                    "Belum terdapat detail label aktivitas "
                    "pada riwayat ini."
                )

        else:

            st.warning(
                "Detail analisis tidak ditemukan."
            )

    except Exception as error:

        st.error(
            f"Gagal mengambil detail clustering: {error}"
        )


# =====================================================
# 5. RIWAYAT GEMINI AI
# =====================================================

st.divider()

st.header("🧠 Riwayat Analisis Gemini AI")

if not ai_history:

    st.info(
        "Belum ada riwayat analisis AI. "
        "Silakan lakukan analisis melalui halaman "
        "AI Assistant atau Monitoring."
    )

else:

    st.subheader("Daftar Riwayat Analisis AI")

    for item in ai_history:

        analysis_id = item["id"]
        analysis_type = item["analysis_type"]
        analysis_result = item["analysis_result"]
        created_at = item["created_at"]

        with st.expander(
            f"{analysis_type} | {created_at} | ID: {analysis_id}"
        ):

            st.markdown("### Hasil Analisis")

            st.markdown(analysis_result)

            st.caption(f"ID Analisis: {analysis_id}")

            st.caption(f"Jenis Analisis: {analysis_type}")

            st.caption(f"Waktu Analisis: {created_at}")


# =====================================================
# 6. MUAT ULANG RIWAYAT
# =====================================================

st.divider()

if st.button("🔄 Muat Ulang Riwayat"):

    st.rerun()
