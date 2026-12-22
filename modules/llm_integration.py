
import os
import json

from dotenv import load_dotenv
from google import genai


# =====================================================
# KONFIGURASI GEMINI
# =====================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

ENV_PATH = os.path.join(BASE_DIR, ".env")

load_dotenv(ENV_PATH, override=True)


def def get_gemini_client():

    # Ambil API Key dari Streamlit Secrets atau .env
    try:
        api_key = st.secrets["GEMINI_API_KEY"]
        model_name = st.secrets["GEMINI_MODEL"]

    except (KeyError, FileNotFoundError):
        api_key = os.getenv("GEMINI_API_KEY")
        model_name = os.getenv("GEMINI_MODEL")

    if not api_key:
        raise ValueError("GEMINI_API_KEY belum diatur.")

    if not model_name:
        raise ValueError("GEMINI_MODEL belum diatur.")

    client = genai.Client(api_key=api_key)

    return client, model_name

# =====================================================
# 1. REKOMENDASI AI BERDASARKAN CLUSTERING
# =====================================================

def generate_recommendation(
    activity_data,
    cluster_profile,
    cluster_label,
    question=None,
    agent_context=None
):
    """
    Menghasilkan analisis dan rekomendasi berdasarkan
    hasil K-Means dan profil aktivitas.

    agent_context digunakan untuk memasukkan informasi
    monitoring, perbandingan, dan evaluasi target.
    """

    client, model_name = get_gemini_client()

    # =================================================
    # VALIDASI PROFIL TERSTRUKTUR
    # =================================================

    if not isinstance(cluster_profile, dict):
        raise ValueError(
            "Format profil cluster tidak valid."
        )

    required_fields = [
        "activity_averages",
        "activity_categories",
        "total_duration",
        "duration_validation",
        "dominant_activity",
        "lowest_activity",
        "interpretation"
    ]

    missing_fields = [
        field
        for field in required_fields
        if field not in cluster_profile
    ]

    if missing_fields:
        raise ValueError(
            "Profil cluster belum memiliki informasi: "
            + ", ".join(missing_fields)
            + ". Jalankan kembali analisis K-Means."
        )

    # =================================================
    # MENYIAPKAN DATA NUMERIK TERVERIFIKASI
    # =================================================

    verified_data = {
        "activity_averages": cluster_profile[
            "activity_averages"
        ],
        "activity_categories": cluster_profile[
            "activity_categories"
        ],
        "total_duration": cluster_profile[
            "total_duration"
        ],
        "duration_validation": cluster_profile[
            "duration_validation"
        ],
        "dominant_activity": cluster_profile[
            "dominant_activity"
        ],
        "lowest_activity": cluster_profile[
            "lowest_activity"
        ],
        "interpretation": cluster_profile[
            "interpretation"
        ],
        "activity_unit": cluster_profile.get(
            "activity_unit",
            "jam per hari"
        )
    }

    # =================================================
    # MENYIAPKAN KONTEKS TAMBAHAN AGEN AI
    # =================================================

    if agent_context is None:
        agent_context = {}

    if not isinstance(agent_context, dict):
        raise ValueError(
            "Konteks tambahan Agen AI harus berupa dictionary."
        )

    additional_context = json.dumps(
        agent_context,
        indent=2,
        ensure_ascii=False,
        default=str
    )

    # =================================================
    # MEMBANGUN PROMPT GEMINI
    # =================================================

    prompt = f"""
Kamu adalah Student Activity AI Assistant.

Tugasmu adalah menganalisis pola aktivitas harian
mahasiswa berdasarkan hasil K-Means Clustering
dan informasi tambahan dari sistem monitoring.

Kamu harus bertindak sebagai analis data yang objektif,
teliti, dan hanya memberikan kesimpulan berdasarkan
informasi yang tersedia.

==================================================
A. IDENTITAS ANALISIS
==================================================

LABEL CLUSTER:
Cluster {cluster_label}

PERTANYAAN MAHASISWA:
{question if question else "Berikan analisis umum terhadap pola aktivitas mahasiswa."}

==================================================
B. DATA AKTIVITAS
==================================================

DATA RATA-RATA AKTIVITAS:
{json.dumps(activity_data, indent=2, ensure_ascii=False, default=str)}

PROFIL DAN HASIL PERHITUNGAN PYTHON:
{json.dumps(verified_data, indent=2, ensure_ascii=False, default=str)}

==================================================
C. KONTEKS TAMBAHAN AGEN AI
==================================================

{additional_context}

Konteks tambahan dapat mencakup:

- Hasil monitoring aktivitas.
- Kondisi aktivitas yang terdeteksi.
- Perbandingan pola aktivitas antarperiode.
- Hasil evaluasi target aktivitas.

Aturan penggunaan konteks:

1. Gunakan informasi tambahan hanya jika tersedia.
2. Jika nilainya null atau kosong, nyatakan bahwa
   informasi tersebut belum tersedia jika relevan.
3. Jangan mengarang hasil monitoring atau evaluasi.
4. Jangan mencampurkan data periode yang berbeda
   tanpa menjelaskan periode masing-masing.
5. Bedakan data aktual, hasil perhitungan,
   dan interpretasi.
6. Jika terdapat perbedaan informasi, prioritaskan
   data numerik yang berasal dari Python.
7. Jangan menyimpulkan pencapaian target jika
   hasil evaluasi target tidak tersedia.

==================================================
D. SUMBER KEBENARAN DATA
==================================================

1. DATA NUMERIK

- Profil dan hasil perhitungan Python merupakan
  sumber utama untuk angka analisis cluster.
- Gunakan activity_averages untuk rata-rata aktivitas.
- Gunakan activity_categories untuk kategori aktivitas.
- Gunakan total_duration untuk total durasi.
- Gunakan duration_validation untuk status validasi.
- Gunakan dominant_activity dan lowest_activity
  untuk aktivitas tertinggi dan terendah.
- Jangan mengarang atau mengubah angka.
- Jangan menghitung ulang total durasi jika nilainya
  sudah tersedia dari Python.

2. PENCEGAHAN PENGHITUNGAN GANDA

- study_time merupakan gabungan:
  self_study_duration + assignment_duration.
- study_time bukan aktivitas tambahan.
- Jangan menjumlahkan study_time kembali dengan
  kedua komponen pembentuknya.
- Total durasi menggunakan delapan fitur aktivitas utama.
- Jangan menambahkan study_time ke total durasi.

3. KATEGORI AKTIVITAS

Gunakan pengelompokan dari Python:

- Akademik:
  Perkuliahan + Belajar Mandiri + Mengerjakan Tugas.

- Digital dan Hiburan:
  Hiburan + Media Sosial.

- Fisik dan Aktivitas Lain:
  Olahraga + Aktivitas Lain.

- Istirahat:
  Tidur.

Jangan menghitung ulang kategori tersebut.

==================================================
E. VALIDASI TOTAL DURASI
==================================================

Batas satu hari adalah 24 jam.

Gunakan informasi total_duration dan duration_validation.

Jika status validasi normal:

- Jelaskan bahwa total pencatatan tidak melebihi 24 jam.
- Jangan menyatakan bahwa tidak mungkin ada aktivitas
  yang tumpang tindih.
- Jangan menyimpulkan bahwa seluruh pencatatan
  pasti sudah akurat.

Jika status validasi warning:

- Jelaskan bahwa total pencatatan melebihi 24 jam.
- Sampaikan kemungkinan aktivitas tumpang tindih
  atau kesalahan pencatatan.
- Jangan langsung menyatakan bahwa data salah.
- Jangan mengubah angka dari Python.

Jangan membuat status validasi sendiri.

==================================================
F. ATURAN INTERPRETASI
==================================================

- Bedakan fakta numerik dengan interpretasi.
- Jangan mengarang penyebab pola aktivitas.
- Jangan berasumsi mengenai ujian, liburan,
  jadwal kuliah, pekerjaan, atau kondisi pribadi.
- Jangan memberikan diagnosis medis.
- Jangan menyebut mahasiswa malas atau tidak disiplin.
- Jangan menganggap durasi tinggi selalu baik.
- Jangan menganggap durasi rendah selalu buruk.
- Nomor cluster bukan peringkat produktivitas.
- Interpretasi ambang durasi merupakan aturan
  deskriptif sistem, bukan standar universal.

==================================================
G. ANALISIS KELEBIHAN
==================================================

- Identifikasi aspek aktivitas yang dapat dipertahankan.
- Gunakan data sebagai dasar.
- Jangan membuat klaim positif yang tidak terbukti.

==================================================
H. HAL YANG PERLU DIPERHATIKAN
==================================================

- Identifikasi aktivitas yang dapat dievaluasi.
- Jelaskan alasan berdasarkan data.
- Perhatikan akademik, tidur, hiburan,
  media sosial, olahraga, dan aktivitas lainnya.
- Jangan menjadikan durasi tertinggi otomatis
  sebagai masalah utama.

==================================================
I. REKOMENDASI
==================================================

Berikan maksimal lima rekomendasi.

Setiap rekomendasi harus mencakup:

1. Aktivitas yang menjadi perhatian.
2. Kondisi berdasarkan data.
3. Tindakan yang disarankan.
4. Target perubahan realistis jika dapat ditentukan.

Ketentuan:

- Rekomendasi relevan dengan data.
- Gunakan perubahan realistis dan bertahap.
- Jangan menentukan target numerik tanpa dasar.
- Perhatikan keseimbangan aktivitas mahasiswa.
- Jangan memberikan rekomendasi medis.

==================================================
J. PRIORITAS PERBAIKAN
==================================================

Urutkan maksimal tiga aspek yang relevan
untuk diperhatikan.

Setiap prioritas harus memiliki alasan berdasarkan data.

Prioritas bukan peringkat produktivitas.

==================================================
K. FORMAT LAPORAN
==================================================

Gunakan struktur:

### 1. Ringkasan Pola Aktivitas

Jelaskan rata-rata durasi aktivitas, aktivitas
tertinggi dan terendah, serta total durasi.

### 2. Interpretasi Karakteristik Cluster

Jelaskan kecenderungan aktivitas berdasarkan profil.

### 3. Analisis Kelebihan Pola Aktivitas

Identifikasi aspek yang dapat dipertahankan.

### 4. Hal yang Perlu Diperhatikan

Jelaskan aktivitas yang dapat dievaluasi.

### 5. Analisis Distribusi Aktivitas

Gunakan empat kategori aktivitas dari Python.

### 6. Hasil Monitoring dan Perubahan Aktivitas

Jika tersedia, jelaskan hasil monitoring
dan perbandingan aktivitas antarperiode.

### 7. Evaluasi Target Aktivitas

Jika tersedia, jelaskan target yang tercapai
dan yang belum tercapai.

### 8. Rekomendasi Perbaikan

Berikan maksimal lima rekomendasi realistis.

### 9. Prioritas Perbaikan

Berikan maksimal tiga aspek yang perlu diperhatikan.

### 10. Kesimpulan

Rangkum karakteristik aktivitas dan arah perbaikan.

==================================================
L. MENJAWAB PERTANYAAN MAHASISWA
==================================================

Jika mahasiswa memberikan pertanyaan:

- Jawab secara langsung.
- Gunakan data sebagai konteks.
- Hubungkan jawaban dengan angka yang tersedia.
- Jangan memberikan jawaban umum yang tidak relevan.
- Jika informasi tidak tersedia, jelaskan keterbatasannya.
- Jangan mengarang informasi.

==================================================
M. VALIDASI SEBELUM MENJAWAB
==================================================

Periksa kembali:

1. Semua angka sesuai data Python.
2. Aktivitas tertinggi dan terendah benar.
3. study_time tidak dihitung dua kali.
4. Total durasi menggunakan hasil Python.
5. Kategori aktivitas menggunakan hasil Python.
6. Status validasi sesuai hasil Python.
7. Fakta dan interpretasi dibedakan.
8. Rekomendasi sesuai karakteristik aktivitas.
9. Tidak ada penyebab yang dikarang.
10. Tidak ada klaim produktivitas tanpa bukti.

Gunakan bahasa Indonesia formal, jelas,
sistematis, dan mudah dipahami mahasiswa.
"""

    # =================================================
    # MEMANGGIL GEMINI
    # =================================================

    response = client.interactions.create(
        model=model_name,
        input=prompt
    )

    answer = response.output_text

    if not answer:
        raise RuntimeError(
            "Gemini tidak menghasilkan jawaban teks."
        )

    return answer


# =====================================================
# 2. REKOMENDASI AI UNTUK EVALUASI TARGET
# =====================================================

def generate_evaluation_recommendation(evaluation_data):

    client, model_name = get_gemini_client()

    prompt = f"""
Kamu adalah Student Activity AI Agent.

Analisis hasil evaluasi aktivitas mahasiswa berikut:

{json.dumps(evaluation_data, indent=2, ensure_ascii=False, default=str)}

Berikan evaluasi dalam bahasa Indonesia dengan struktur:

1. Ringkasan kondisi aktivitas mahasiswa.
2. Aktivitas yang sudah mencapai target.
3. Aktivitas yang belum mencapai target.
4. Hubungan antara pola aktivitas yang terlihat.
5. Rekomendasi perbaikan yang realistis.
6. Prioritas perubahan aktivitas untuk 7 hari berikutnya.

Ketentuan:
- Gunakan data yang diberikan.
- Jangan mengarang informasi.
- Jangan menganggap semua aktivitas harus dimaksimalkan.
- Perhatikan keseimbangan belajar, tidur,
  olahraga, dan hiburan.
- Jangan memberikan diagnosis medis.
- Jangan menyimpulkan pencapaian target jika
  status target tidak tersedia.
"""

    response = client.interactions.create(
        model=model_name,
        input=prompt
    )

    answer = response.output_text

    if not answer:
        raise RuntimeError(
            "Gemini tidak menghasilkan jawaban."
        )

    return answer


# =====================================================
# 3. REKOMENDASI AI UNTUK MONITORING
# =====================================================

def generate_monitoring_recommendation(
    conditions,
    activity_data
):

    client, model_name = get_gemini_client()

    prompt = f"""
Kamu adalah Student Activity AI Assistant.

KONDISI:
{json.dumps(conditions, ensure_ascii=False, default=str)}

DATA AKTIVITAS:
{json.dumps(activity_data, ensure_ascii=False, default=str)}

Berikan analisis dalam bahasa Indonesia:

1. Ringkasan kondisi mahasiswa.
2. Penjelasan hasil deteksi.
3. Hal yang perlu diperhatikan.
4. Rekomendasi perbaikan.
5. Prioritas aktivitas untuk minggu berikutnya.

Gunakan data yang tersedia.
Jangan mengarang informasi atau memberikan diagnosis medis.
"""

    response = client.interactions.create(
        model=model_name,
        input=prompt
    )

    answer = response.output_text

    if not answer:
        raise RuntimeError(
            "Gemini tidak menghasilkan jawaban."
        )

    return answer


# =====================================================
# 4. ANALISIS MONITORING AKTIVITAS
# =====================================================

def generate_monitoring_insight(
    activity_data,
    detected_conditions
):

    client, model_name = get_gemini_client()

    prompt = f"""
Kamu adalah Student Activity AI Assistant.

DATA AKTIVITAS:
{json.dumps(activity_data, indent=2, ensure_ascii=False, default=str)}

KONDISI YANG TERDETEKSI:
{json.dumps(detected_conditions, indent=2, ensure_ascii=False, default=str)}

Buat analisis dalam bahasa Indonesia dengan struktur:

1. Gambaran Umum Aktivitas.
2. Pola Aktivitas Mahasiswa.
3. Permasalahan yang Ditemukan.
4. Hal yang Perlu Diperhatikan.
5. Rekomendasi Perbaikan.
6. Prioritas Aktivitas untuk 7 Hari Berikutnya.

Ketentuan:
- Analisis harus berdasarkan data.
- Jangan mengarang informasi.
- Jangan memberikan diagnosis medis.
- Perhatikan keseimbangan belajar, tidur,
  olahraga, dan hiburan.
- Berikan rekomendasi realistis.
"""

    response = client.interactions.create(
        model=model_name,
        input=prompt
    )

    answer = response.output_text

    if not answer:
        raise RuntimeError(
            "Gemini tidak menghasilkan jawaban."
        )

    return answer


# =====================================================
# 5. ANALISIS PERUBAHAN POLA AKTIVITAS
# =====================================================

def generate_activity_comparison_insight(comparison_data):

    client, model_name = get_gemini_client()

    prompt = f"""
Kamu adalah Student Activity AI Agent.

DATA PERBANDINGAN:
{json.dumps(comparison_data, indent=2, ensure_ascii=False, default=str)}

TUGAS:

Buat laporan perbandingan pola aktivitas mahasiswa
antara periode sebelumnya dan periode terbaru.

ATURAN:

1. Gunakan hanya angka dari data.
2. Jangan mengarang tanggal atau durasi.
3. Kelompokkan aktivitas menjadi meningkat,
   menurun, dan stabil berdasarkan hasil perbandingan.
4. Jangan menganggap peningkatan selalu positif.
5. Jangan menganggap penurunan selalu negatif.
6. Bedakan fakta dan interpretasi.
7. Jangan mengarang penyebab perubahan.
8. Jangan menyimpulkan produktivitas tanpa bukti.
9. Jangan memberikan diagnosis medis.
10. Rekomendasi harus realistis.

URUTAN DURASI:

- Urutkan semua aktivitas berdasarkan rata-rata
  periode terbaru dari terbesar ke terkecil.
- Sertakan tidur jika tersedia.
- Jangan menyebut urutan sebagai prioritas.
- Jangan menghilangkan aktivitas yang tersedia.

FORMAT:

### 1. Ringkasan Perubahan Aktivitas
### 2. Aktivitas yang Mengalami Peningkatan
### 3. Aktivitas yang Mengalami Penurunan
### 4. Aktivitas yang Relatif Stabil
### 5. Interpretasi Perubahan Pola Aktivitas
### 6. Rekomendasi Perbaikan
### 7. Urutan Aktivitas Berdasarkan Durasi
### 8. Kesimpulan

Gunakan bahasa Indonesia formal dan mudah dipahami.
"""

    response = client.interactions.create(
        model=model_name,
        input=prompt
    )

    answer = response.output_text

    if not answer:
        raise RuntimeError(
            "Gemini tidak menghasilkan analisis perubahan aktivitas."
        )

    return answer


# =====================================================
# 6. INTEGRASI MENYELURUH AGEN AI
# =====================================================

def generate_integrated_agent_response(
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
    Mengintegrasikan hasil clustering, monitoring,
    perbandingan aktivitas, dan evaluasi target.
    """

    agent_context = {
        "monitoring_data": monitoring_data,
        "comparison_data": comparison_data,
        "evaluation_data": evaluation_data,
        "detected_conditions": detected_conditions or []
    }

    response = generate_recommendation(
        activity_data=activity_data,
        cluster_profile=cluster_profile,
        cluster_label=cluster_label,
        question=question,
        agent_context=agent_context
    )

    return response
