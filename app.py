
import streamlit as st
from database.db import init_db

# Konfigurasi halaman
st.set_page_config(
    page_title="Student Activity AI",
    page_icon="🎓",
    layout="wide"
)

# Inisialisasi database
init_db()

# Judul aplikasi
st.title("🎓 Student Activity AI")

st.subheader(
    "Analisis, Pemantauan, dan Optimalisasi "
    "Pola Aktivitas Harian Mahasiswa"
)

st.divider()

# Sambutan
st.write(
    """
    Selamat datang di Student Activity AI.

    Aplikasi ini dikembangkan untuk membantu mahasiswa
    memahami pola aktivitas harian melalui algoritma
    K-Means Clustering dan Large Language Model (Gemini).
    """
)

# Ringkasan dashboard
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Aktivitas", "0")

with col2:
    st.metric("Total Analisis AI", "0")

with col3:
    st.metric("Target Aktif", "0")

st.divider()

st.info(
    "Silakan pilih halaman melalui menu navigasi "
    "di sebelah kiri untuk mulai menggunakan aplikasi."
)
