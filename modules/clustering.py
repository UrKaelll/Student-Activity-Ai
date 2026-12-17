
import joblib
import pandas as pd
import numpy as np

from pathlib import Path
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score

from modules.preprocessing import (
    preprocess_activity_data,
    FEATURES
)


BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "models"


# =====================================================
# FUNGSI UTAMA K-MEANS CLUSTERING
# =====================================================

def run_clustering(df):
    """
    Melakukan K-Means Clustering dengan pemilihan
    jumlah cluster berdasarkan Silhouette Score.

    Evaluasi meliputi:
    1. Validasi data.
    2. Normalisasi data.
    3. Pemilihan jumlah cluster terbaik.
    4. Evaluasi Silhouette Score.
    5. Pemeriksaan ukuran cluster.
    6. Pemeriksaan profil cluster.
    7. Penyimpanan model.
    """

    # =================================================
    # 1. VALIDASI DATA
    # =================================================

    if df is None or df.empty:
        raise ValueError(
            "Data aktivitas masih kosong."
        )

    if not FEATURES:
        raise ValueError(
            "Daftar fitur clustering belum tersedia."
        )

    X = preprocess_activity_data(df)

    if not isinstance(X, pd.DataFrame):
        X = pd.DataFrame(
            X,
            columns=FEATURES
        )

    if X.empty:
        raise ValueError(
            "Tidak terdapat data yang dapat dianalisis."
        )

    if len(X) != len(df):
        raise ValueError(
            "Jumlah data hasil preprocessing tidak sesuai "
            "dengan data aktivitas."
        )

    missing_features = [
        feature for feature in FEATURES
        if feature not in X.columns
    ]

    if missing_features:
        raise ValueError(
            f"Fitur tidak ditemukan: {missing_features}"
        )

    X = X[FEATURES].copy()

    # Memastikan seluruh fitur berupa numerik
    try:
        X = X.astype(float)
    except (ValueError, TypeError):
        raise ValueError(
            "Terdapat fitur aktivitas yang bukan numerik."
        )

    # Memeriksa nilai kosong
    if X.isnull().any().any():
        raise ValueError(
            "Data mengandung nilai kosong. "
            "Periksa kembali data aktivitas."
        )

    # Memeriksa nilai tak hingga
    if not np.isfinite(X.to_numpy()).all():
        raise ValueError(
            "Data mengandung nilai tidak valid."
        )

    n_samples = len(X)

    if n_samples < 6:
        raise ValueError(
            "Minimal diperlukan 6 hari data untuk analisis awal. "
            "Tambahkan data aktivitas terlebih dahulu."
        )

    # =================================================
    # 2. PEMERIKSAAN VARIASI DATA
    # =================================================

    feature_std = X.std(axis=0)

    constant_features = feature_std[
        feature_std == 0
    ].index.tolist()

    if len(constant_features) == len(FEATURES):
        raise ValueError(
            "Seluruh variabel aktivitas memiliki nilai konstan. "
            "K-Means tidak dapat menghasilkan pengelompokan "
            "yang bermakna."
        )

    # =================================================
    # 3. NORMALISASI DATA
    # =================================================

    scaler = StandardScaler()

    X_scaled = scaler.fit_transform(X)

    if not np.isfinite(X_scaled).all():
        raise ValueError(
            "Hasil normalisasi mengandung nilai tidak valid."
        )

    if np.allclose(
        np.std(X_scaled, axis=0),
        0
    ):
        raise ValueError(
            "Tidak terdapat variasi data yang cukup "
            "untuk melakukan clustering."
        )

    # =================================================
    # 4. PEMILIHAN JUMLAH CLUSTER
    # =================================================

    best_k = None
    best_score = float("-inf")
    best_model = None
    evaluation_results = []

    max_k = min(5, n_samples - 1)

    for k in range(2, max_k + 1):

        model = KMeans(
            n_clusters=k,
            random_state=42,
            n_init=10
        )

        labels = model.fit_predict(X_scaled)

        unique_labels, counts = np.unique(
            labels,
            return_counts=True
        )

        # Memastikan jumlah cluster valid
        if len(unique_labels) < 2:
            continue

        if len(unique_labels) >= n_samples:
            continue

        # Menghitung Silhouette Score
        score = silhouette_score(
            X_scaled,
            labels
        )

        cluster_sizes = {
            int(label): int(count)
            for label, count in zip(
                unique_labels,
                counts
            )
        }

        # Pemeriksaan cluster kecil
        min_cluster_size = int(np.min(counts))

        evaluation_results.append({
            "k": int(k),
            "silhouette_score": round(
                float(score), 4
            ),
            "cluster_sizes": cluster_sizes,
            "min_cluster_size": min_cluster_size,
            "is_balanced": min_cluster_size >= 2
        })

        # Memilih model dengan Silhouette Score tertinggi
        if score > best_score:
            best_score = score
            best_k = k
            best_model = model

    if best_model is None:
        raise ValueError(
            "K-Means tidak dapat membentuk cluster yang valid. "
            "Periksa variasi dan jumlah data aktivitas."
        )

    # =================================================
    # 5. HASIL CLUSTERING
    # =================================================

    result = df.copy()

    result["cluster"] = best_model.labels_

    # =================================================
    # 6. PROFIL CLUSTER
    # =================================================

    profiles = (
        result.groupby("cluster")[FEATURES]
        .mean()
        .round(2)
    )

    if profiles.empty:
        raise ValueError(
            "Profil cluster gagal dibentuk."
        )

    if profiles.isnull().any().any():
        raise ValueError(
            "Profil cluster mengandung nilai kosong."
        )

    # =================================================
    # 7. UKURAN DAN DISTRIBUSI CLUSTER
    # =================================================

    cluster_sizes = (
        result["cluster"]
        .value_counts()
        .sort_index()
    )

    cluster_distribution = (
        cluster_sizes / n_samples * 100
    ).round(2)

    # =================================================
    # 8. EVALUASI KUALITAS CLUSTER
    # =================================================

    min_cluster_size = int(
        cluster_sizes.min()
    )

    max_cluster_size = int(
        cluster_sizes.max()
    )

    cluster_size_ratio = round(
        min_cluster_size / max_cluster_size,
        4
    )

    # Interpretasi Silhouette Score
    if best_score >= 0.70:
        silhouette_interpretation = (
            "Struktur cluster sangat baik."
        )

    elif best_score >= 0.50:
        silhouette_interpretation = (
            "Struktur cluster cukup baik."
        )

    elif best_score >= 0.25:
        silhouette_interpretation = (
            "Struktur cluster relatif lemah "
            "dan perlu diperiksa lebih lanjut."
        )

    elif best_score >= 0:
        silhouette_interpretation = (
            "Pemisahan cluster kurang jelas."
        )

    else:
        silhouette_interpretation = (
            "Struktur cluster kurang baik. "
            "Terdapat kemungkinan anggota cluster "
            "lebih dekat dengan cluster lain."
        )

    # Pemeriksaan cluster kecil
    if min_cluster_size < 2:
        cluster_warning = (
            "Terdapat cluster dengan hanya satu anggota. "
            "Hasil perlu diperiksa lebih lanjut."
        )
    else:
        cluster_warning = (
            "Setiap cluster memiliki minimal dua anggota."
        )

    # Pemeriksaan distribusi
    if cluster_size_ratio < 0.10:
        distribution_warning = (
            "Distribusi anggota cluster sangat tidak seimbang."
        )
    elif cluster_size_ratio < 0.25:
        distribution_warning = (
            "Distribusi anggota cluster relatif tidak seimbang."
        )
    else:
        distribution_warning = (
            "Distribusi anggota cluster tidak menunjukkan "
            "ketimpangan ekstrem berdasarkan rasio ukuran."
        )

    # =================================================
    # 9. RINGKASAN EVALUASI
    # =================================================

    evaluation = {
        "total_samples": int(n_samples),

        "best_k": int(best_k),

        "silhouette_score": round(
            float(best_score), 4
        ),

        "silhouette_interpretation":
            silhouette_interpretation,

        "cluster_sizes": {
            int(label): int(size)
            for label, size in cluster_sizes.items()
        },

        "cluster_distribution": {
            int(label): float(value)
            for label, value in cluster_distribution.items()
        },

        "min_cluster_size": min_cluster_size,

        "max_cluster_size": max_cluster_size,

        "cluster_size_ratio": cluster_size_ratio,

        "cluster_warning": cluster_warning,

        "distribution_warning": distribution_warning,

        "constant_features": constant_features,

        "candidate_results": evaluation_results
    }

    # =================================================
    # 10. SIMPAN MODEL
    # =================================================

    MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    model_path = MODEL_DIR / "kmeans_latest.pkl"

    joblib.dump(
        {
            "model": best_model,
            "scaler": scaler,
            "features": FEATURES,
            "best_k": best_k,
            "silhouette_score": best_score,
            "evaluation": evaluation
        },
        model_path
    )

    # =================================================
    # 11. KEMBALIKAN HASIL
    # =================================================

    return {
        "result": result,
        "profiles": profiles,
        "best_k": best_k,
        "silhouette_score": best_score,
        "evaluation": evaluation
    }
