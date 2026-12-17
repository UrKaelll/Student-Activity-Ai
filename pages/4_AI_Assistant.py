
import streamlit as st

from modules.agent import generate_agent_response


# =====================================================
# 1. KONFIGURASI HALAMAN
# =====================================================

st.title("🤖 Student Activity AI Assistant")

st.write(
    "Agen AI untuk menganalisis pola aktivitas mahasiswa "
    "berdasarkan K-Means Clustering, monitoring, "
    "perbandingan aktivitas, dan evaluasi target."
)

st.divider()


# =====================================================
# 2. MEMERIKSA HASIL K-MEANS
# =====================================================

if (
    "cluster_result" not in st.session_state
    or "cluster_profiles" not in st.session_state
):

    st.warning(
        "Hasil K-Means belum tersedia. "
        "Jalankan analisis terlebih dahulu di halaman "
        "Analisis Aktivitas."
    )

    st.stop()


result = st.session_state["cluster_result"]
profiles = st.session_state["cluster_profiles"]

profile_details = st.session_state.get(
    "cluster_profile_details",
    {}
)

evaluation = st.session_state.get(
    "cluster_evaluation",
    {}
)


# =====================================================
# 3. MEMILIH CLUSTER
# =====================================================

st.subheader("Pemilihan Pola Aktivitas")

cluster_options = sorted(
    result["cluster"].unique().tolist()
)

selected_cluster = st.selectbox(
    "Pilih pola aktivitas yang ingin dianalisis:",
    cluster_options,
    format_func=lambda x: f"Cluster {x}"
)


# =====================================================
# 4. MENGAMBIL DATA CLUSTER
# =====================================================

selected_data = result[
    result["cluster"] == selected_cluster
].copy()

profile = profiles.loc[selected_cluster]

cluster_id = int(selected_cluster)


# =====================================================
# 5. MENYIAPKAN DATA AKTIVITAS
# =====================================================

features = [
    "sleep_duration",
    "lecture_duration",
    "self_study_duration",
    "assignment_duration",
    "entertainment_duration",
    "social_media_duration",
    "exercise_duration",
    "other_duration"
]

activity_data = (
    selected_data[features]
    .mean()
    .round(2)
    .to_dict()
)


# =====================================================
# 6. MENGAMBIL PROFIL TERSTRUKTUR
# =====================================================

cluster_profile = profile_details.get(cluster_id)

if cluster_profile is None:

    cluster_profile = {
        "activity_averages": activity_data,
        "activity_categories": {},
        "total_duration": round(
            sum(activity_data.values()), 2
        ),
        "duration_validation": {},
        "interpretation": (
            "Profil karakteristik cluster belum tersedia."
        ),
        "dominant_activity": None,
        "lowest_activity": None,
        "activity_unit": "jam per hari",
        "interpretation_type": "deskriptif",
        "productivity_assessment": False
    }


# =====================================================
# 7. MENGAMBIL KONTEKS TAMBAHAN AGEN AI
# =====================================================

monitoring_data = st.session_state.get(
    "monitoring_data"
)

comparison_data = st.session_state.get(
    "comparison_data"
)

evaluation_data = st.session_state.get(
    "evaluation_data"
)

detected_conditions = st.session_state.get(
    "detected_conditions"
)


# =====================================================
# 8. INFORMASI CLUSTER
# =====================================================

st.subheader(
    f"Informasi Cluster {selected_cluster}"
)

col1, col2 = st.columns(2)

col1.metric(
    "Jumlah Catatan Aktivitas",
    f"{len(selected_data)} hari"
)

col2.metric(
    "Rata-rata Total Aktivitas",
    f"{sum(activity_data.values()):.2f} jam"
)


# =====================================================
# 9. RATA-RATA AKTIVITAS
# =====================================================

st.markdown("### Rata-rata Durasi Aktivitas")

st.dataframe(
    profile.to_frame(
        name="Rata-rata Durasi (Jam)"
    ),
    use_container_width=True
)


# =====================================================
# 10. KARAKTERISTIK CLUSTER
# =====================================================

st.markdown("### Karakteristik Pola Aktivitas")

st.write(
    cluster_profile.get(
        "interpretation",
        "Interpretasi belum tersedia."
    )
)

dominant = cluster_profile.get("dominant_activity")
lowest = cluster_profile.get("lowest_activity")

col1, col2 = st.columns(2)

with col1:

    st.markdown("**Aktivitas dengan Durasi Tertinggi**")

    if dominant:
        st.write(
            ", ".join(dominant["activities"])
            + f" — {dominant['duration']} jam"
        )
    else:
        st.write("Belum tersedia.")

with col2:

    st.markdown("**Aktivitas dengan Durasi Terendah**")

    if lowest:
        st.write(
            ", ".join(lowest["activities"])
            + f" — {lowest['duration']} jam"
        )
    else:
        st.write("Belum tersedia.")


# =====================================================
# 11. EVALUASI K-MEANS
# =====================================================

if evaluation:

    st.markdown("### Evaluasi Model K-Means")

    col1, col2 = st.columns(2)

    col1.metric(
        "Jumlah Cluster",
        evaluation.get("best_k", "-")
    )

    score = evaluation.get("silhouette_score")

    col2.metric(
        "Silhouette Score",
        f"{score:.3f}" if score is not None else "-"
    )


# =====================================================
# 12. STATUS KONTEKS TAMBAHAN
# =====================================================

st.divider()

st.subheader("Konteks Tambahan Agen AI")

context_status = {
    "Monitoring aktivitas": monitoring_data is not None,
    "Perbandingan aktivitas": comparison_data is not None,
    "Evaluasi target": evaluation_data is not None,
    "Kondisi aktivitas terdeteksi": detected_conditions is not None
}

for context_name, available in context_status.items():

    if available:
        st.success(f"{context_name}: tersedia")
    else:
        st.info(f"{context_name}: belum tersedia")


# =====================================================
# 13. PERTANYAAN PENGGUNA
# =====================================================

st.divider()

st.subheader("Tanyakan kepada Agen AI")

question = st.text_area(
    "Pertanyaan untuk Agen AI",
    placeholder=(
        "Contoh: Bagaimana cara memperbaiki pola belajar saya? "
        "Bagaimana cara mengatur waktu media sosial? "
        "Apa rekomendasi berdasarkan pola aktivitas saya?"
    ),
    height=120
)


# =====================================================
# 14. ANALISIS DENGAN AGEN AI
# =====================================================

if st.button(
    "Analisis dengan Agen AI",
    type="primary",
    use_container_width=True
):

    if not question.strip():

        st.warning(
            "Masukkan pertanyaan terlebih dahulu."
        )

    else:

        try:

            with st.spinner(
                "Agen AI sedang menganalisis data aktivitas..."
            ):

                answer = generate_agent_response(
                    activity_data=activity_data,
                    cluster_profile=cluster_profile,
                    cluster_label=cluster_id,
                    question=question,
                    monitoring_data=monitoring_data,
                    comparison_data=comparison_data,
                    evaluation_data=evaluation_data,
                    detected_conditions=detected_conditions
                )

                st.session_state["agent_answer"] = answer
                st.session_state["agent_answer_cluster"] = cluster_id
                st.session_state["agent_question"] = question

            st.success(
                "Analisis Agen AI berhasil dibuat!"
            )

        except Exception as error:

            st.error(
                f"Gagal menjalankan Agen AI: {error}"
            )


# =====================================================
# 15. MENAMPILKAN HASIL ANALISIS
# =====================================================

if (
    "agent_answer" in st.session_state
    and st.session_state.get("agent_answer_cluster")
    == cluster_id
):

    st.divider()

    st.subheader("Hasil Analisis Agen AI")

    st.markdown(
        st.session_state["agent_answer"]
    )

    st.caption(
        "Hasil analisis dibuat berdasarkan konteks "
        "aktivitas yang tersedia pada sesi aplikasi."
    )


# =====================================================
# 16. INFORMASI KONTEKS AI
# =====================================================

st.divider()

with st.expander("Lihat Data Konteks Agen AI"):

    st.json({
        "cluster": cluster_id,
        "jumlah_data": len(selected_data),
        "activity_data": activity_data,
        "cluster_profile": cluster_profile,
        "model_evaluation": evaluation,
        "monitoring_data": monitoring_data,
        "comparison_data": comparison_data,
        "evaluation_data": evaluation_data,
        "detected_conditions": detected_conditions
    })
