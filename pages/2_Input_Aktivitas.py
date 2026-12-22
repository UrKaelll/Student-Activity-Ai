
import streamlit as st
from datetime import date

from database.db import get_connection


# =====================================================
# 1. KONFIGURASI
# =====================================================

DEFAULT_USER_ID = 1
DEFAULT_USER_NAME = "Mahasiswa"
DEFAULT_USER_EMAIL = "mahasiswa@studentactivity.ai"
DEFAULT_PASSWORD_HASH = ""

st.title("📝 Input Aktivitas Harian")

st.write(
    "Masukkan durasi aktivitas harian mahasiswa."
)

st.divider()


# =====================================================
# 2. MEMASTIKAN PENGGUNA DEFAULT TERSEDIA
# =====================================================

def ensure_default_user():

    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Periksa apakah pengguna ID 1 tersedia
        cursor.execute(
            """
            SELECT id
            FROM users
            WHERE id = ?
            """,
            (DEFAULT_USER_ID,)
        )

        user = cursor.fetchone()

        if user is None:

            # Periksa apakah email default sudah digunakan
            cursor.execute(
                """
                SELECT id
                FROM users
                WHERE email = ?
                """,
                (DEFAULT_USER_EMAIL,)
            )

            existing_email = cursor.fetchone()

            if existing_email is not None:
                raise RuntimeError(
                    "Email pengguna default sudah digunakan "
                    "oleh ID pengguna lain. Periksa tabel users."
                )

            # Buat pengguna default
            cursor.execute(
                """
                INSERT INTO users (
                    id,
                    name,
                    email,
                    password_hash
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    DEFAULT_USER_ID,
                    DEFAULT_USER_NAME,
                    DEFAULT_USER_EMAIL,
                    DEFAULT_PASSWORD_HASH
                )
            )

            conn.commit()

        return True

    except Exception:
        if conn:
            conn.rollback()
        raise

    finally:
        if conn:
            conn.close()


# Pastikan pengguna tersedia sebelum halaman digunakan
try:
    ensure_default_user()

except Exception as error:
    st.error(
        f"Gagal menyiapkan pengguna: {error}"
    )
    st.stop()


USER_ID = DEFAULT_USER_ID


# =====================================================
# 3. FORM INPUT AKTIVITAS
# =====================================================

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

    st.write(
        f"**Total durasi: {total:.1f} jam**"
    )

    submitted = st.form_submit_button(
        "Simpan Aktivitas",
        use_container_width=True
    )


# =====================================================
# 4. PROSES PENYIMPANAN
# =====================================================

if submitted:

    if total > 24:

        st.error(
            "Total aktivitas tidak boleh melebihi 24 jam."
        )

    elif total == 0:

        st.error(
            "Masukkan setidaknya satu aktivitas."
        )

    else:

        conn = None

        try:

            conn = get_connection()
            cursor = conn.cursor()

            # Periksa kembali keberadaan pengguna
            cursor.execute(
                """
                SELECT id
                FROM users
                WHERE id = ?
                """,
                (USER_ID,)
            )

            if cursor.fetchone() is None:
                raise RuntimeError(
                    "Pengguna tidak ditemukan di database."
                )

            cursor.execute(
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

            conn.commit()

            st.success(
                "Aktivitas berhasil disimpan!"
            )

        except Exception as error:

            if conn:
                conn.rollback()

            st.error(
                f"Gagal menyimpan aktivitas: {error}"
            )

        finally:

            if conn:
                conn.close()


# =====================================================
# 5. INFORMASI JUMLAH DATA
# =====================================================

st.divider()

st.subheader("Data Aktivitas Tersimpan")

conn = None

try:

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM activities
        WHERE user_id = ?
        """,
        (USER_ID,)
    )

    total_records = cursor.fetchone()[0]

    st.metric(
        "Jumlah Catatan Aktivitas",
        total_records
    )

except Exception as error:

    st.error(
        f"Gagal mengambil jumlah data: {error}"
    )

finally:

    if conn:
        conn.close()


# =====================================================
# 6. RESET DATA AKTIVITAS
# =====================================================

st.divider()

st.subheader("🗑️ Reset Data Aktivitas")

st.warning(
    "Fitur ini akan menghapus seluruh catatan aktivitas "
    "harian pengguna. Data yang sudah dihapus tidak dapat "
    "dikembalikan."
)

if st.button(
    "Reset Seluruh Data Aktivitas",
    type="secondary",
    use_container_width=True
):

    st.session_state["confirm_reset_activities"] = True


# =====================================================
# 7. KONFIRMASI RESET
# =====================================================

if st.session_state.get("confirm_reset_activities", False):

    st.error(
        "Apakah kamu yakin ingin menghapus seluruh data "
        "aktivitas harian?"
    )

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "Ya, Hapus Semua Data",
            type="primary",
            use_container_width=True
        ):

            conn = None

            try:

                conn = get_connection()
                cursor = conn.cursor()

                cursor.execute(
                    """
                    DELETE FROM activities
                    WHERE user_id = ?
                    """,
                    (USER_ID,)
                )

                deleted_records = cursor.rowcount

                conn.commit()

                temporary_keys = [
                    "cluster_result",
                    "cluster_profiles",
                    "cluster_profile_details",
                    "cluster_score",
                    "cluster_k",
                    "cluster_evaluation",
                    "monitoring_data",
                    "comparison_data",
                    "evaluation_data",
                    "detected_conditions",
                    "gemini_answer",
                    "agent_answer",
                    "agent_answer_cluster",
                    "agent_question",
                    "gemini_answer_cluster",
                    "comparison_result",
                    "comparison_ai_result"
                ]

                for key in temporary_keys:
                    st.session_state.pop(key, None)

                st.session_state.pop(
                    "confirm_reset_activities",
                    None
                )

                st.success(
                    f"Berhasil menghapus {deleted_records} "
                    "catatan aktivitas."
                )

                st.rerun()

            except Exception as error:

                if conn:
                    conn.rollback()

                st.error(
                    f"Gagal mereset data: {error}"
                )

            finally:

                if conn:
                    conn.close()

    with col2:

        if st.button(
            "Batal",
            use_container_width=True
        ):

            st.session_state.pop(
                "confirm_reset_activities",
                None
            )

            st.rerun()
