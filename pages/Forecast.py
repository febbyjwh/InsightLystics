import streamlit as st
import pandas as pd
import pickle
import numpy as np
from utils.session_manager import save_prediction, clear_all_session, clear_prediction, load_prediction
    
# PAGE CONFIG
st.set_page_config(
    page_title="Prediksi",
    page_icon="inly.png",
    layout="wide"
)

# HEADER (logo + judul + deskripsi)
col1, col2 = st.columns([1, 6])
with col1:
    st.image("inly.png", width=150)
with col2:
    st.title("**Prediksi Pertumbuhan Penjualan**")
    st.markdown(
        "**Fitur ini membantu pelaku bisnis memprediksi nilai dan tren pertumbuhan penjualan** "
        "berdasarkan input kondisi saat ini."
    )
st.markdown(
    "Ingin memulai bisnis tapi bingung mulai dari mana? Lihat kondisi market terlebih dahulu."
)
st.page_link("pages/Market.py")

# SIDEBAR
st.sidebar.header("Forecasting")
st.sidebar.markdown(
    "Fitur ini membantu pelaku bisnis memprediksi tren pertumbuhan penjualan "
    "berdasarkan kondisi saat ini. Gunakan data input untuk mendapatkan prediksi."
)

# LOAD MODEL
with open("models/xgb_growth_best.pkl", "rb") as f:
    model = pickle.load(f)

# LIST KATEGORI
kategori_list = [
    "Makanan & Minuman", "Elektronik", "Handphone & Tablet",
    "Olahraga", "Pertukangan", "Kesehatan"
]
kategori_map = {cat: i for i, cat in enumerate(kategori_list)}

# INPUT USER
st.subheader("**Input Kondisi Penjualan Saat Ini**")

col1, col2 = st.columns(2)
with col1:
    kategori = st.selectbox("**Kategori Produk**", kategori_list)
    avg_price = st.number_input("**Rata-rata Harga Produk (Rp)**", min_value=0, step=1000)
    total_sold = st.number_input("**Total Produk Terjual Bulan Lalu**", min_value=0, step=1)
with col2:
    avg_rating = st.slider("**Rata-rata Rating Produk**", 0.0, 5.0, step=0.1)
    active_products = st.number_input("**Jumlah Produk Aktif di Toko**", min_value=0, step=1)
    promo_active = st.selectbox("**Apakah Ada Promo Saat Ini?**", ["Tidak","Ya"])

if st.button("Reset Semua Analisis"):
    clear_all_session()
    st.success("Semua data berhasil direset.")
    st.rerun()
    
# PREDIKSI BUTTON
if st.button("**Buat Prediksi**"):

    # VALIDASI INPUT
    errors = []
    if avg_price <= 0:
        errors.append("**Rata-rata Harga Produk harus lebih dari 0**")
    if total_sold <= 0:
        errors.append("**Total Produk Terjual Bulan Lalu harus lebih dari 0**")
    if active_products <= 0:
        errors.append("**Jumlah Produk Aktif di Toko harus lebih dari 0**")

    if errors:
        for err in errors:
            st.error(err)
    else:
        # PREPROCESSING
        Revenue_Last_Month = total_sold * avg_price
        Revenue_Two_Months_Ago = Revenue_Last_Month * 0.974
        Three_Month_Average_Revenue = Revenue_Last_Month * 0.98
        Three_Month_Revenue_Volatility = Revenue_Last_Month * 0.46

        # Input dictionary untuk model
        input_dict = {
            "Category_Encoded": kategori_map[kategori],
            "Average_Selling_Price": avg_price,
            "Units_Sold_Total": total_sold,
            "Average_Customer_Rating": avg_rating,
            "Number_of_Active_Sellers": 23,
            "Number_of_Active_Products": active_products,
            "Positive_Review_Ratio": 0.97,
            "Revenue_Last_Month": np.log1p(Revenue_Last_Month),
            "Revenue_Two_Months_Ago": np.log1p(Revenue_Two_Months_Ago),
            "Units_Sold_Last_Month": total_sold,
            "3_Month_Average_Revenue": np.log1p(Three_Month_Average_Revenue),
            "3_Month_Revenue_Volatility": np.log1p(Three_Month_Revenue_Volatility),
            "Price_Change (%)": 0.0 if promo_active=="Tidak" else -0.1
        }

        feature_cols = list(input_dict.keys())
        input_df = pd.DataFrame([input_dict])[feature_cols].astype(float)
        pred = model.predict(input_df)[0]

        # RULE-BASED ADJUSTMENT
    
        # Rating rendah
        if avg_rating < 2:
            pred *= 0.5
        elif avg_rating < 3:
            pred *= 0.8

        # Produk aktif sedikit
        if active_products < 5:
            pred *= 0.6
        elif active_products < 10:
            pred *= 0.85

        # Promo
        if promo_active == "Tidak":
            pred *= 0.9

        # Adjustment revenue per rating
        adj_factor = 5 / (avg_rating + 1e-5)
        adj_factor = min(adj_factor / 5, 1)
        pred *= adj_factor

        # Clip prediksi supaya realistis
        pred = max(min(pred, 70), -20)

        # Trend teks
        if pred > 5:
            trend_text = "**mengalami kenaikan**"
        elif pred < -5:
            trend_text = "**mengalami penurunan**"
        else:
            trend_text = "**stabil**"

    
        # SIMPAN KE SESSION / CACHE
        save_prediction({
            "prediction_result": pred,
            "kategori": kategori,
            "input_df": input_df,
        })
    
        # TAMPILKAN HASIL
    
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("##### **Prediksi Pertumbuhan**")
            st.metric("**Prediksi Pertumbuhan sekitar:**", f"{pred:.2f}%", delta=f"{pred:.2f}%")
        
        with col2:
            st.markdown("##### **Ringkasan Tren**")
            st.markdown(
                f"Kategori **{kategori}** diperkirakan **{trend_text}** "
                f"dengan nilai pertumbuhan {pred:.2f}% pada bulan berikutnya."
            )
        
        with col3:
            st.markdown("##### **Indikasi Risiko**")
            st.markdown(
                "Perubahan ini bisa menunjukkan fluktuasi pasar, strategi bisnis disarankan dilakukan secara terukur."
            )

        st.markdown("---")
        st.subheader("**Untuk penjelasan lebih lanjut, klik tombol Analisis Forecast.**")
        st.page_link("pages/Analisis Forecast.py")