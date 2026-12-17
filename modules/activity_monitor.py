
import pandas as pd


def detect_activity_conditions(df):

    if df.empty:
        return ["Belum tersedia data aktivitas."]

    conditions = []
    avg = df.mean(numeric_only=True)

    # Deteksi tidur
    if avg.get("sleep_duration", 0) < 6:
        conditions.append(
            "Rata-rata durasi tidur kurang dari 6 jam."
        )

    # Deteksi waktu belajar
    study = (
        avg.get("self_study_duration", 0)
        + avg.get("assignment_duration", 0)
    )

    if study < 2:
        conditions.append(
            "Waktu belajar dan tugas relatif rendah."
        )

    # Deteksi media sosial
    if avg.get("social_media_duration", 0) > 3:
        conditions.append(
            "Penggunaan media sosial relatif tinggi."
        )

    # Deteksi olahraga
    if avg.get("exercise_duration", 0) < 0.5:
        conditions.append(
            "Aktivitas olahraga relatif rendah."
        )

    if not conditions:
        conditions.append(
            "Tidak ditemukan kondisi khusus berdasarkan aturan monitoring."
        )

    return conditions
