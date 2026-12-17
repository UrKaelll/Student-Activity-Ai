
import pandas as pd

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


def validate_activity_data(df):
    """
    Memeriksa validitas data aktivitas.
    """

    if df.empty:
        raise ValueError("Data aktivitas masih kosong.")

    missing_columns = [
        col for col in FEATURES if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Kolom tidak ditemukan: {missing_columns}"
        )

    X = df[FEATURES].copy()

    if X.isnull().any().any():
        raise ValueError("Terdapat data aktivitas yang kosong.")

    if (X < 0).any().any():
        raise ValueError("Durasi aktivitas tidak boleh negatif.")

    if (X > 24).any().any():
        raise ValueError("Durasi aktivitas tidak boleh lebih dari 24 jam.")

    if (X.sum(axis=1) > 24).any():
        raise ValueError(
            "Total aktivitas pada suatu hari melebihi 24 jam."
        )

    return X


def preprocess_activity_data(df):
    """
    Mengambil fitur aktivitas yang sudah divalidasi.
    """

    return validate_activity_data(df)
