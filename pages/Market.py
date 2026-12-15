import os
import streamlit as st
import pandas as pd
import requests
import altair as alt

# PAGE CONFIG
st.set_page_config(
    page_title="Market Growth & Tren",
    page_icon="inly.png",
    layout="wide"
)

with st.sidebar:
    st.header("📈 Analisis Market")

    st.markdown("""
    Fitur Analisis Market menampilkan tren pertumbuhan penjualan berdasarkan kategori produk.  
    Gunakan informasi ini untuk memahami arah pergerakan pasar dan merancang strategi bisnis yang tepat.
    """)

st.title("Market Growth & Tren")
st.markdown(
    "Halaman ini menampilkan prediksi tren penjualan "
    "berdasarkan kategori produk untuk membantu pelaku bisnis "
    "memahami arah pergerakan pasar."
)

# Ambil data dari FastAPI dengan handling
API_BASE_URL = os.getenv(
    "INSIGHTLYTICS_API_BASE_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

API_URL = f"{API_BASE_URL}/market/trends"

try:
    res = requests.get(API_URL, timeout=5)
    res.raise_for_status()  # trigger exception kalau status bukan 200
    df = pd.DataFrame(res.json())
except requests.exceptions.RequestException:
    st.warning(
        """
        Saat ini kami tidak dapat mengambil data tren dari server silahkan coba lagi nanti.  
        Untuk sementara, analisis tren tidak dapat ditampilkan.
        """
    )
    st.stop() 

# FILTER
years = sorted(df["year"].unique())
selected_year = st.selectbox(
    "Pilih Tahun",
    options=[None] + years,
    format_func=lambda x: "Semua" if x is None else str(x)
)

kategori_cols = [c for c in df.columns if c != "year"]
selected_categories = st.multiselect("Pilih Kategori", options=kategori_cols, default=kategori_cols)

# FILTER DATA
df_filtered = df.copy()
if selected_year:
    res_monthly = requests.get(
        f"{API_BASE_URL}/market/trends?level=monthly&year={selected_year}"
    )
    if res_monthly.status_code == 200:
        df_filtered = pd.DataFrame(res_monthly.json())
    else:
        st.error("Gagal ambil data monthly")
        st.stop()

# Pilih kolom kategori yang ada di df_filtered
available_categories = [c for c in selected_categories if c in df_filtered.columns]

# Pastikan ada kolom tersisa
if not available_categories:
    st.warning("Tidak ada data untuk kategori yang dipilih pada tahun ini.")
    st.stop()

# Kolom yang akan dipakai
if "year" in df_filtered.columns:
    id_var = "year"
elif "month_str" in df_filtered.columns:
    id_var = "month_str"
else:
    st.error("Format data tidak dikenali")
    st.stop()

cols_to_keep = [id_var] + available_categories
df_filtered = df_filtered[cols_to_keep]

# Convert to long format
id_var = id_var
df_long = df_filtered.melt(id_vars=id_var, var_name="Kategori", value_name="Revenue")

# Hover-only points
nearest = alt.selection_point(
    nearest=True, on="mouseover", fields=[id_var], empty="none"
)

# Garis utama tanpa titik
line = alt.Chart(df_long).mark_line().encode(
    x=f"{id_var}:O",
    y="Revenue:Q",
    color="Kategori:N"
)

# Titik hanya muncul saat hover
hover_points = alt.Chart(df_long).mark_point(filled=True, size=80).encode(
    x=f"{id_var}:O",
    y="Revenue:Q",
    color="Kategori:N",
    opacity=alt.condition(nearest, alt.value(1), alt.value(0)),
    tooltip=[alt.Tooltip(id_var), alt.Tooltip("Kategori:N"), alt.Tooltip("Revenue:Q")]
).add_selection(nearest)

chart = (line + hover_points).properties(height=400).interactive()

# Render chart
st.subheader("Tren Pertumbuhan Market")
st.altair_chart(chart, use_container_width=True)

# Insight otomatis
if not df_long.empty:
    df_summary = df_long.groupby("Kategori")["Revenue"].mean().reset_index()
    top_cat = df_summary.sort_values("Revenue", ascending=False).iloc[0]
    low_cat = df_summary.sort_values("Revenue").iloc[0]

    st.subheader("Insight Kondisi Pasar")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            label="**Potensi Pertumbuhan Tertinggi**",
            value=top_cat["Kategori"],
            help="Kategori dengan rata-rata pertumbuhan tertinggi"
        )
        st.caption("Disarankan jadi fokus ekspansi.")

    with col2:
        st.metric(
            label="**Pertumbuhan Relatif Moderat**",
            value=low_cat["Kategori"],
            help="Kategori lebih stabil"
        )
        st.caption("Strategi lebih selektif & efisien.")