
import sqlite3
from pathlib import Path

# =====================================================
# 1. KONFIGURASI DATABASE
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "student_activity.db"

SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"


# =====================================================
# 2. KONEKSI DATABASE
# =====================================================

def get_connection():
    """
    Membuat koneksi ke database SQLite.
    """

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)

    connection.execute("PRAGMA foreign_keys = ON")
    connection.row_factory = sqlite3.Row

    return connection


# =====================================================
# 3. INISIALISASI DATABASE
# =====================================================

def init_db():
    """
    Membuat database dan tabel apabila belum tersedia.
    """

    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(
            f"File schema tidak ditemukan: {SCHEMA_PATH}"
        )

    connection = get_connection()

    try:
        with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
            schema = file.read()

        connection.executescript(schema)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS ai_analysis_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                analysis_type TEXT NOT NULL,
                analysis_result TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        connection.commit()

        print("Database berhasil diinisialisasi.")

    except sqlite3.Error as error:
        connection.rollback()
        raise RuntimeError(
            f"Gagal membuat database: {error}"
        ) from error

    finally:
        connection.close()


# =====================================================
# 4. MENYIMPAN HASIL CLUSTERING
# =====================================================

def save_clustering_result(
    user_id,
    date_start,
    date_end,
    cluster_labels,
    silhouette_score,
    model_version="KMeans-v1"
):
    """
    Menyimpan hasil analisis K-Means dan label cluster
    untuk setiap tanggal aktivitas.
    """

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO cluster_results (
                user_id,
                date_start,
                date_end,
                cluster_label,
                silhouette_score,
                model_version
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                date_start,
                date_end,
                -1,
                silhouette_score,
                model_version
            )
        )

        cluster_result_id = cursor.lastrowid

        assignments = [
            (
                cluster_result_id,
                str(activity_date)[:10],
                int(cluster_label)
            )
            for activity_date, cluster_label in cluster_labels
        ]

        if assignments:
            connection.executemany(
                """
                INSERT INTO cluster_assignments (
                    cluster_result_id,
                    activity_date,
                    cluster_label
                )
                VALUES (?, ?, ?)
                """,
                assignments
            )

        connection.commit()

        return cluster_result_id

    except sqlite3.Error as error:
        connection.rollback()
        raise RuntimeError(
            f"Gagal menyimpan hasil clustering: {error}"
        ) from error

    finally:
        connection.close()


# =====================================================
# 5. MENGAMBIL RIWAYAT CLUSTERING
# =====================================================

def get_clustering_history(user_id):
    """
    Mengambil riwayat analisis clustering
    beserta label cluster setiap tanggal aktivitas.
    """

    connection = get_connection()

    try:
        history = connection.execute(
            """
            SELECT
                cr.id,
                cr.user_id,
                cr.date_start,
                cr.date_end,
                cr.cluster_label,
                cr.silhouette_score,
                cr.model_version,
                cr.analyzed_at,
                ca.activity_date,
                ca.cluster_label AS activity_cluster
            FROM cluster_results cr
            LEFT JOIN cluster_assignments ca
                ON cr.id = ca.cluster_result_id
            WHERE cr.user_id = ?
            ORDER BY
                cr.analyzed_at DESC,
                ca.activity_date ASC
            """,
            (user_id,)
        ).fetchall()

        return [dict(row) for row in history]

    except sqlite3.Error as error:
        raise RuntimeError(
            f"Gagal mengambil riwayat clustering: {error}"
        ) from error

    finally:
        connection.close()


# =====================================================
# 6. MENGAMBIL RINGKASAN RIWAYAT CLUSTERING
# =====================================================

def get_clustering_history_summary(user_id):
    """
    Mengambil satu baris untuk setiap proses analisis.
    """

    connection = get_connection()

    try:
        history = connection.execute(
            """
            SELECT
                cr.id,
                cr.user_id,
                cr.date_start,
                cr.date_end,
                cr.silhouette_score,
                cr.model_version,
                cr.analyzed_at,
                COUNT(ca.id) AS total_activities,
                COUNT(DISTINCT ca.cluster_label) AS total_clusters
            FROM cluster_results cr
            LEFT JOIN cluster_assignments ca
                ON cr.id = ca.cluster_result_id
            WHERE cr.user_id = ?
            GROUP BY cr.id
            ORDER BY cr.analyzed_at DESC
            """,
            (user_id,)
        ).fetchall()

        return [dict(row) for row in history]

    except sqlite3.Error as error:
        raise RuntimeError(
            f"Gagal mengambil ringkasan clustering: {error}"
        ) from error

    finally:
        connection.close()


# =====================================================
# 7. MENGAMBIL DETAIL SATU HASIL CLUSTERING
# =====================================================

def get_clustering_detail(cluster_result_id, user_id):
    """
    Mengambil detail satu hasil clustering
    berdasarkan ID analisis dan ID pengguna.
    """

    connection = get_connection()

    try:
        result = connection.execute(
            """
            SELECT
                cr.id,
                cr.user_id,
                cr.date_start,
                cr.date_end,
                cr.silhouette_score,
                cr.model_version,
                cr.analyzed_at,
                ca.activity_date,
                ca.cluster_label AS activity_cluster
            FROM cluster_results cr
            LEFT JOIN cluster_assignments ca
                ON cr.id = ca.cluster_result_id
            WHERE cr.id = ?
              AND cr.user_id = ?
            ORDER BY ca.activity_date ASC
            """,
            (cluster_result_id, user_id)
        ).fetchall()

        return [dict(row) for row in result]

    except sqlite3.Error as error:
        raise RuntimeError(
            f"Gagal mengambil detail clustering: {error}"
        ) from error

    finally:
        connection.close()
