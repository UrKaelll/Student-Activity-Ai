
from datetime import date

from database.db import get_connection

from modules.llm_integration import (
    generate_recommendation,
    generate_monitoring_insight,
    generate_activity_comparison_insight,
    generate_evaluation_recommendation,
    generate_integrated_agent_response
)


# =====================================================
# 1. MENYIMPAN REKOMENDASI
# =====================================================

def save_recommendation(
    user_id,
    cluster_label,
    recommendation_text
):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO cluster_results (
                user_id,
                date_start,
                date_end,
                cluster_label,
                analyzed_at
            )
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
            """,
            (
                user_id,
                date.today().isoformat(),
                date.today().isoformat(),
                int(cluster_label)
            )
        )

        cluster_result_id = cursor.lastrowid

        cursor.execute(
            """
            INSERT INTO recommendations (
                cluster_result_id,
                recommendation_text,
                recommendation_type
            )
            VALUES (?, ?, ?)
            """,
            (
                cluster_result_id,
                recommendation_text,
                "AI Recommendation"
            )
        )

        conn.commit()

        return cluster_result_id

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# =====================================================
# 2. ANALISIS POLA AKTIVITAS
# =====================================================

def analyze_activity_pattern(
    activity_data,
    cluster_profile,
    cluster_label,
    question=None
):

    return generate_recommendation(
        activity_data=activity_data,
        cluster_profile=cluster_profile,
        cluster_label=cluster_label,
        question=question
    )


# =====================================================
# 3. ANALISIS MONITORING
# =====================================================

def analyze_activity_monitoring(
    activity_data,
    detected_conditions
):

    return generate_monitoring_insight(
        activity_data=activity_data,
        detected_conditions=detected_conditions
    )


# =====================================================
# 4. ANALISIS PERBANDINGAN AKTIVITAS
# =====================================================

def analyze_activity_comparison(comparison_data):

    return generate_activity_comparison_insight(
        comparison_data=comparison_data
    )


# =====================================================
# 5. ANALISIS EVALUASI TARGET
# =====================================================

def analyze_activity_evaluation(evaluation_data):

    return generate_evaluation_recommendation(
        evaluation_data=evaluation_data
    )


# =====================================================
# 6. INTEGRASI MENYELURUH AGEN AI
# =====================================================

def generate_agent_response(
    activity_data,
    cluster_profile,
    cluster_label,
    question,
    monitoring_data=None,
    comparison_data=None,
    evaluation_data=None,
    detected_conditions=None
):
    """
    Menghasilkan jawaban Agen AI berdasarkan
    clustering dan konteks aktivitas mahasiswa.

    Konteks tambahan:
    - Monitoring aktivitas.
    - Perbandingan aktivitas.
    - Evaluasi target.
    - Kondisi aktivitas terdeteksi.
    """

    return generate_integrated_agent_response(
        activity_data=activity_data,
        cluster_profile=cluster_profile,
        cluster_label=cluster_label,
        question=question,
        monitoring_data=monitoring_data,
        comparison_data=comparison_data,
        evaluation_data=evaluation_data,
        detected_conditions=detected_conditions
    )
