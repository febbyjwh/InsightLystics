import os 
import streamlit as st
from PIL import Image
import requests

# PAGE CONFIG
icon = Image.open("inly.png")

st.set_page_config(
    page_title="Insightlytics",
    page_icon=icon,
    layout="wide"
)

# SIDEBAR
st.sidebar.title("Insightlytics")
st.sidebar.markdown("Sistem Prediksi & Rekomendasi Digital Marketing")
st.sidebar.markdown("---")

# HEADER / BRANDING
col1, col2 = st.columns([1, 6])
with col1:
    st.image("inly.png", width=150)
with col2:
    st.title("Insightlytics -  ECommerce Marketing")
    st.markdown("Decision Support System for E-Commerce Marketing")

st.markdown("---")

# INTRO & VALUE PROPOSITION
st.markdown("""
Selamat datang di **Insightlytics**, sistem pendukung keputusan untuk pelaku bisnis e-commerce.
Sistem ini membantu Anda:
- Memprediksi tren pertumbuhan penjualan kategori produk
- Memahami faktor-faktor yang memengaruhi performa penjualan
- Menyusun strategi digital marketing berbasis data dan rekomendasi actionable

"Insightlytics menghadirkan insight berbasis data untuk mengoptimalkan strategi marketing, meningkatkan penjualan, dan mendorong pertumbuhan bisnis."
""")

# FETCH DATA DARI API
API_BASE_URL = os.getenv(
    "INSIGHTLYTICS_API_BASE_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

API_URL = f"{API_BASE_URL}/market/trends"

try:
    response = requests.get(API_URL, timeout=5)
    response.raise_for_status()
    api_data = response.json()
except requests.exceptions.RequestException as e:
    st.error(f"Gagal mengambil data dari API: {e}")
    api_data = []

# RINGKASAN PASAR DENGAN DATA DARI API
if api_data:
    total_categories = len(api_data[0].keys()) - 1  # kecuali 'year'
    total_transactions = 65543  # jumlah baris dataset, sekarang disebut transaksi
    total_sales = sum(
        sum(v for k, v in year_data.items() if k != "year")
        for year_data in api_data
    )
    data_period = f"{api_data[0]['year']} – {api_data[-1]['year']}"

    st.header("Ringkasan Pasar E-Commerce Indonesia")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Kategori Produk", total_categories)
    with col2:
        st.metric("Total Transaksi", f"{total_transactions:,}".replace(",", "."))
    with col3:
        st.metric("Total Penjualan", f"Rp {total_sales/1e12:.2f} T")
    with col4:
        st.metric("Periode Data", data_period)
else:
    st.info("Data pasar belum tersedia.")

st.markdown("---")

# KONSEP & Latar Belakang
st.subheader("E-Commerce & Digital Marketing")

st.markdown("""
Perkembangan e-commerce di Indonesia meningkat pesat, dengan jutaan pelaku bisnis
bersaing untuk menjangkau konsumen digital. Pertumbuhan yang cepat ini menuntut strategi
marketing yang **efektif, adaptif, dan berbasis data**.

Digital marketing memanfaatkan teknologi untuk promosi terukur, meningkatkan awareness,
mendorong preferensi konsumen, dan mendorong peningkatan penjualan.
""")

st.markdown("""
**Insightlytics menganalisis tren pasar dan performa produk**, lalu menyajikan insight yang mudah dipahami,
sehingga Anda dapat **mengambil keputusan marketing yang strategis dan terukur**, tanpa harus memahami
detail teknis algoritma di baliknya.
""")