
from database.db import get_connection


def save_ai_analysis(user_id, analysis_type, analysis_result):
    conn = get_connection()

    try:
        conn.execute(
            """
            INSERT INTO ai_analysis_history (
                user_id,
                analysis_type,
                analysis_result
            )
            VALUES (?, ?, ?)
            """,
            (
                user_id,
                analysis_type,
                analysis_result
            )
        )

        conn.commit()

    finally:
        conn.close()


def get_ai_analysis_history(user_id):
    conn = get_connection()

    try:
        cursor = conn.execute(
            """
            SELECT id, analysis_type, analysis_result, created_at
            FROM ai_analysis_history
            WHERE user_id = ?
            ORDER BY created_at DESC
            """,
            (user_id,)
        )

        return cursor.fetchall()

    finally:
        conn.close()
