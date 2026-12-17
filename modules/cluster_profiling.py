
import pandas as pd
import numpy as np


# =====================================================
# 1. KONFIGURASI FITUR AKTIVITAS
# =====================================================

ACTIVITY_LABELS = {
    "sleep_duration": "Tidur",
    "lecture_duration": "Perkuliahan",
    "self_study_duration": "Belajar Mandiri",
    "assignment_duration": "Mengerjakan Tugas",
    "entertainment_duration": "Hiburan",
    "social_media_duration": "Media Sosial",
    "exercise_duration": "Olahraga",
    "other_duration": "Aktivitas Lain"
}

REQUIRED_FEATURES = list(ACTIVITY_LABELS.keys())

ACTIVITY_CATEGORIES = {
    "academic": [
        "lecture_duration",
        "self_study_duration",
        "assignment_duration"
    ],
    "digital_entertainment": [
        "entertainment_duration",
        "social_media_duration"
    ],
    "physical_other": [
        "exercise_duration",
        "other_duration"
    ],
    "rest": [
        "sleep_duration"
    ]
}


# =====================================================
# 2. VALIDASI PROFIL CLUSTER
# =====================================================

def validate_cluster_profile(profile):

    if profile is None:
        raise ValueError(
            "Profil cluster tidak tersedia."
        )

    if not isinstance(profile, (pd.Series, dict)):
        raise ValueError(
            "Format profil cluster tidak valid."
        )

    if len(profile) == 0:
        raise ValueError(
            "Profil cluster masih kosong."
        )

    missing_features = [
        feature
        for feature in REQUIRED_FEATURES
        if feature not in profile
    ]

    if missing_features:
        raise ValueError(
            "Variabel profil tidak tersedia: "
            + ", ".join(missing_features)
        )

    values = pd.to_numeric(
        pd.Series(profile)[REQUIRED_FEATURES],
        errors="coerce"
    )

    if values.isnull().any():
        raise ValueError(
            "Profil cluster mengandung nilai kosong "
            "atau bukan numerik."
        )

    if not np.isfinite(
        values.to_numpy(dtype=float)
    ).all():

        raise ValueError(
            "Profil cluster mengandung nilai tidak terbatas."
        )

    if (values < 0).any():
        raise ValueError(
            "Profil cluster mengandung durasi negatif."
        )

    return values.astype(float)


# =====================================================
# 3. MENGIDENTIFIKASI AKTIVITAS TERTINGGI
# =====================================================

def get_dominant_activity(values):

    highest_value = values.max()

    dominant_activities = [
        ACTIVITY_LABELS[feature]
        for feature, value in values.items()
        if np.isclose(value, highest_value)
    ]

    return {
        "activities": dominant_activities,
        "duration": round(float(highest_value), 2)
    }


# =====================================================
# 4. MENGIDENTIFIKASI AKTIVITAS TERENDAH
# =====================================================

def get_lowest_activity(values):

    lowest_value = values.min()

    lowest_activities = [
        ACTIVITY_LABELS[feature]
        for feature, value in values.items()
        if np.isclose(value, lowest_value)
    ]

    return {
        "activities": lowest_activities,
        "duration": round(float(lowest_value), 2)
    }


# =====================================================
# 5. MENGHITUNG TOTAL DURASI AKTIVITAS
# =====================================================

def calculate_total_duration(values):

    total = float(values.sum())

    return {
        "total_duration": round(total, 2),

        "daily_limit": 24.0,

        "remaining_duration": round(
            24.0 - total, 2
        ),

        "exceeds_24_hours": bool(
            total > 24.0 + 1e-9
        ),

        "duration_status": (
            "melebihi_24_jam"
            if total > 24.0 + 1e-9
            else "tidak_melebihi_24_jam"
        )
    }


# =====================================================
# 6. MENGHITUNG KATEGORI AKTIVITAS
# =====================================================

def calculate_activity_categories(values):

    academic = sum(
        values[feature]
        for feature in ACTIVITY_CATEGORIES["academic"]
    )

    digital = sum(
        values[feature]
        for feature in ACTIVITY_CATEGORIES["digital_entertainment"]
    )

    physical_other = sum(
        values[feature]
        for feature in ACTIVITY_CATEGORIES["physical_other"]
    )

    rest = values["sleep_duration"]

    return {
        "academic_duration": round(
            float(academic), 2
        ),

        "digital_entertainment_duration": round(
            float(digital), 2
        ),

        "physical_other_duration": round(
            float(physical_other), 2
        ),

        "rest_duration": round(
            float(rest), 2
        ),

        "category_unit": "jam per hari",

        "category_definitions": {
            "academic": "Perkuliahan + Belajar Mandiri + Tugas",
            "digital_entertainment": "Hiburan + Media Sosial",
            "physical_other": "Olahraga + Aktivitas Lain",
            "rest": "Tidur"
        }
    }


# =====================================================
# 7. MENGHITUNG RINGKASAN AKTIVITAS
# =====================================================

def calculate_activity_summary(values):

    summary = {
        feature: round(float(values[feature]), 2)
        for feature in REQUIRED_FEATURES
    }

    summary["study_time"] = round(
        float(
            values["self_study_duration"]
            + values["assignment_duration"]
        ),
        2
    )

    return summary


# =====================================================
# 8. MEMERIKSA KONSISTENSI DURASI
# =====================================================

def validate_daily_duration(total_data):

    total = total_data["total_duration"]

    if total > 24.0 + 1e-9:

        return {
            "status": "warning",

            "message": (
                f"Total durasi aktivitas mencapai {total:.2f} jam, "
                "melebihi batas 24 jam dalam sehari. "
                "Periksa kemungkinan aktivitas tumpang tindih "
                "atau kesalahan pencatatan."
            ),

            "possible_overlap": True,

            "automatic_correction": False
        }

    return {
        "status": "normal",

        "message": (
            f"Total durasi aktivitas mencapai {total:.2f} jam "
            "dan tidak melebihi batas 24 jam."
        ),

        "possible_overlap": False,

        "automatic_correction": False
    }


# =====================================================
# 9. INTERPRETASI TIDUR
# =====================================================

def interpret_sleep(value):

    if value < 6:
        return "Durasi tidur rata-rata relatif rendah."

    elif value < 7:
        return "Durasi tidur rata-rata berada di bawah 7 jam."

    elif value <= 9:
        return "Durasi tidur rata-rata berada pada rentang 7–9 jam."

    return "Durasi tidur rata-rata relatif tinggi."


# =====================================================
# 10. INTERPRETASI PERKULIAHAN
# =====================================================

def interpret_lecture(value):

    if value >= 4:
        return "Alokasi waktu perkuliahan relatif tinggi."

    elif value >= 2:
        return "Alokasi waktu perkuliahan berada pada tingkat sedang."

    return "Alokasi waktu perkuliahan relatif rendah."


# =====================================================
# 11. INTERPRETASI BELAJAR DAN TUGAS
# =====================================================

def interpret_study(value):

    if value >= 5:
        return (
            "Waktu belajar mandiri dan pengerjaan tugas "
            "relatif tinggi."
        )

    elif value >= 2:
        return (
            "Alokasi waktu belajar mandiri dan tugas "
            "berada pada tingkat sedang."
        )

    return (
        "Waktu belajar mandiri dan pengerjaan tugas "
        "relatif rendah."
    )


# =====================================================
# 12. INTERPRETASI HIBURAN
# =====================================================

def interpret_entertainment(value):

    if value >= 4:
        return "Alokasi waktu hiburan relatif tinggi."

    elif value >= 2:
        return "Alokasi waktu hiburan berada pada tingkat sedang."

    return "Alokasi waktu hiburan relatif rendah."


# =====================================================
# 13. INTERPRETASI MEDIA SOSIAL
# =====================================================

def interpret_social_media(value):

    if value >= 4:
        return "Durasi penggunaan media sosial relatif tinggi."

    elif value >= 2:
        return (
            "Durasi penggunaan media sosial berada "
            "pada tingkat sedang."
        )

    return "Durasi penggunaan media sosial relatif rendah."


# =====================================================
# 14. INTERPRETASI OLAHRAGA
# =====================================================

def interpret_exercise(value):

    if value >= 2:
        return "Alokasi waktu olahraga relatif tinggi."

    elif value >= 1:
        return "Alokasi waktu olahraga berada pada tingkat sedang."

    return "Alokasi waktu olahraga relatif rendah."


# =====================================================
# 15. INTERPRETASI AKTIVITAS LAIN
# =====================================================

def interpret_other(value):

    if value >= 3:
        return "Alokasi waktu aktivitas lainnya relatif tinggi."

    elif value > 0:
        return "Terdapat alokasi waktu untuk aktivitas lainnya."

    return "Tidak terdapat alokasi waktu untuk aktivitas lainnya."


# =====================================================
# 16. INTERPRETASI KARAKTERISTIK CLUSTER
# =====================================================

def interpret_cluster(profile):

    try:

        values = validate_cluster_profile(profile)

        summary = calculate_activity_summary(values)

        dominant = get_dominant_activity(values)

        lowest = get_lowest_activity(values)

        interpretation = [
            interpret_sleep(summary["sleep_duration"]),

            interpret_lecture(summary["lecture_duration"]),

            interpret_study(summary["study_time"]),

            interpret_entertainment(
                summary["entertainment_duration"]
            ),

            interpret_social_media(
                summary["social_media_duration"]
            ),

            interpret_exercise(summary["exercise_duration"]),

            interpret_other(summary["other_duration"])
        ]

        dominant_text = ", ".join(
            dominant["activities"]
        )

        lowest_text = ", ".join(
            lowest["activities"]
        )

        result = (
            "Karakteristik cluster: "
            + " ".join(interpretation)
            + f" Aktivitas dengan durasi rata-rata tertinggi "
            f"adalah {dominant_text} "
            f"({dominant['duration']} jam)."
            + f" Aktivitas dengan durasi rata-rata terendah "
            f"adalah {lowest_text} "
            f"({lowest['duration']} jam)."
        )

        return result

    except ValueError as error:

        return str(error)


# =====================================================
# 17. MENGHASILKAN PROFIL TERSTRUKTUR
# =====================================================

def generate_cluster_profile(profile):
    """
    Menghasilkan profil cluster terstruktur untuk
    visualisasi dan integrasi dengan Gemini AI.
    """

    values = validate_cluster_profile(profile)

    summary = calculate_activity_summary(values)

    dominant = get_dominant_activity(values)

    lowest = get_lowest_activity(values)

    total_data = calculate_total_duration(values)

    categories = calculate_activity_categories(values)

    duration_validation = validate_daily_duration(
        total_data
    )

    interpretation = interpret_cluster(values)

    return {
        "activity_averages": summary,

        "activity_categories": categories,

        "total_duration": total_data,

        "duration_validation": duration_validation,

        "dominant_activity": dominant,

        "lowest_activity": lowest,

        "interpretation": interpretation,

        "activity_unit": "jam per hari",

        "interpretation_type": "deskriptif",

        "productivity_assessment": False
    }
