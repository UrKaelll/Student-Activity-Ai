
import pandas as pd


# =====================================================
# 1. KONFIGURASI
# =====================================================

ACTIVITY_COLUMNS = [
    "sleep_duration",
    "lecture_duration",
    "self_study_duration",
    "assignment_duration",
    "entertainment_duration",
    "social_media_duration",
    "exercise_duration",
    "other_duration"
]

ACTIVITY_NAMES = {
    "sleep_duration": "Tidur",
    "lecture_duration": "Perkuliahan",
    "self_study_duration": "Belajar Mandiri",
    "assignment_duration": "Mengerjakan Tugas",
    "entertainment_duration": "Hiburan",
    "social_media_duration": "Media Sosial",
    "exercise_duration": "Olahraga",
    "other_duration": "Aktivitas Lain"
}

STABILITY_TOLERANCE = 0.25


# =====================================================
# 2. VALIDASI DATA
# =====================================================

def validate_monitoring_data(df):

    if df is None or df.empty:
        raise ValueError("Data aktivitas belum tersedia.")

    required_columns = [
        "activity_date",
        *ACTIVITY_COLUMNS
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Kolom berikut tidak ditemukan: {missing_columns}"
        )

    data = df.copy()

    data["activity_date"] = pd.to_datetime(
        data["activity_date"],
        errors="coerce"
    )

    data = data.dropna(
        subset=["activity_date"]
    )

    if data.empty:
        raise ValueError("Tidak ada tanggal aktivitas yang valid.")

    for column in ACTIVITY_COLUMNS:
        data[column] = pd.to_numeric(
            data[column],
            errors="coerce"
        )

    return data


# =====================================================
# 3. DETEKSI KONDISI AKTIVITAS
# =====================================================

def detect_activity_conditions(df):

    if df is None or df.empty:
        return ["Belum tersedia data aktivitas."]

    try:
        data = validate_monitoring_data(df)

    except ValueError as error:
        return [str(error)]

    avg = data[ACTIVITY_COLUMNS].mean()

    conditions = []

    if pd.isna(avg["sleep_duration"]):
        conditions.append(
            "Data durasi tidur belum mencukupi."
        )
    elif avg["sleep_duration"] < 6:
        conditions.append(
            "Rata-rata durasi tidur kurang dari 6 jam."
        )

    study = (
        avg["self_study_duration"]
        + avg["assignment_duration"]
    )

    if pd.isna(study):
        conditions.append(
            "Data aktivitas belajar belum mencukupi."
        )
    elif study < 2:
        conditions.append(
            "Waktu belajar mandiri dan pengerjaan tugas relatif rendah."
        )

    if pd.isna(avg["social_media_duration"]):
        conditions.append(
            "Data penggunaan media sosial belum mencukupi."
        )
    elif avg["social_media_duration"] > 3:
        conditions.append(
            "Penggunaan media sosial relatif tinggi."
        )

    if pd.isna(avg["exercise_duration"]):
        conditions.append(
            "Data olahraga belum mencukupi."
        )
    elif avg["exercise_duration"] < 0.5:
        conditions.append(
            "Aktivitas olahraga relatif rendah."
        )

    if not conditions:
        conditions.append(
            "Tidak ditemukan kondisi khusus berdasarkan aturan monitoring."
        )

    return conditions


# =====================================================
# 4. MENENTUKAN ARAH PERUBAHAN
# =====================================================

def determine_change(previous_value, recent_value):

    difference = recent_value - previous_value

    if abs(difference) <= STABILITY_TOLERANCE:
        return "Stabil"

    if difference > 0:
        return "Meningkat"

    return "Menurun"


# =====================================================
# 5. MEMBANDINGKAN POLA AKTIVITAS
# =====================================================

def compare_activity_periods(df):

    data = validate_monitoring_data(df)

    data = data.sort_values(
        "activity_date"
    ).reset_index(drop=True)

    # Memastikan terdapat minimal 8 pencatatan
    if len(data) < 8:
        raise ValueError(
            "Diperlukan minimal 8 hari pencatatan "
            "untuk membandingkan dua periode."
        )

    # Mengambil maksimal 7 pencatatan terbaru
    recent_data = data.tail(7)

    # Mengambil maksimal 7 pencatatan sebelumnya
    previous_data = data.iloc[-14:-7]

    if previous_data.empty:
        raise ValueError(
            "Data periode sebelumnya tidak tersedia."
        )

    recent_avg = recent_data[
        ACTIVITY_COLUMNS
    ].mean()

    previous_avg = previous_data[
        ACTIVITY_COLUMNS
    ].mean()

    comparisons = []

    for column in ACTIVITY_COLUMNS:

        previous_value = previous_avg[column]
        recent_value = recent_avg[column]

        if pd.isna(previous_value) or pd.isna(recent_value):
            continue

        difference = recent_value - previous_value

        if previous_value != 0:
            percentage_change = (
                difference / previous_value
            ) * 100
        else:
            percentage_change = None

        comparisons.append({
            "activity": ACTIVITY_NAMES[column],
            "previous_average": round(float(previous_value), 2),
            "recent_average": round(float(recent_value), 2),
            "difference": round(float(difference), 2),
            "percentage_change": (
                round(float(percentage_change), 2)
                if percentage_change is not None
                else None
            ),
            "direction": determine_change(
                previous_value,
                recent_value
            )
        })

    return {
        "previous_period": {
            "start": previous_data["activity_date"].min().strftime("%Y-%m-%d"),
            "end": previous_data["activity_date"].max().strftime("%Y-%m-%d"),
            "total_records": len(previous_data)
        },
        "recent_period": {
            "start": recent_data["activity_date"].min().strftime("%Y-%m-%d"),
            "end": recent_data["activity_date"].max().strftime("%Y-%m-%d"),
            "total_records": len(recent_data)
        },
        "comparisons": comparisons,
        "stability_tolerance": STABILITY_TOLERANCE
    }
