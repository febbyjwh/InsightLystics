import streamlit as st
import pandas as pd
import numpy as np
import pickle
import shap
import lime
import lime.lime_tabular
import plotly.graph_objects as go
import re
from PIL import Image
from utils.session_manager import ensure_interpretation_loaded
from utils.session_manager import save_prediction

if not ensure_interpretation_loaded():
    st.markdown("<br><br><br>", unsafe_allow_html=True)

    outer_col1, outer_col2, outer_col3 = st.columns([1, 2, 1])

    with outer_col2:
        st.markdown("""
        <div style="text-align: center;">
            <h3>Belum Ada Data</h3>
            <p>
            Sepertinya kamu belum menjalankan proses prediksi.<br>
            Silakan klik tombol <b>Prediksi</b> terlebih dahulu.
            </p>
        </div>
        """, unsafe_allow_html=True)

        img = Image.open("inly-gradasi.png")

        img_col1, img_col2, img_col3 = st.columns([1,2,1])
        with img_col2:
            st.image(img, width=500)

    st.stop()

pred = st.session_state["prediction_result"]
kategori = st.session_state["kategori"]
input_df = st.session_state["input_df"]

# PAGE CONFIG
st.set_page_config(
    page_title="Analisis Forecast",
    page_icon="inly.png",
    layout="wide"
)

st.sidebar.header("Analisis Forecast")
st.sidebar.markdown(
    "Analisis ini digunakan untuk mempermudah insight analisis hasil forecast"
)

st.title("Analisis Faktor yang Mempengaruhi Prediksi Penjualan")
st.markdown(
    "Halaman ini menjelaskan **hasil analisis prediksi penjualan** yang ditampilkan sebelumnya. "
    "Analisis dilakukan berdasarkan kondisi bisnis saat ini dan disajikan dalam bentuk insight "
    "yang dapat digunakan sebagai **dasar pengambilan keputusan bisnis**."
)

# LOAD MODEL
with open("models/xgb_growth_best.pkl", "rb") as f:
    model = pickle.load(f)
    
@st.cache_data
def load_train_data():
    df = pd.read_csv("data/split/train_data.csv")
    return df

train_df = load_train_data()

# FEATURE PREPARATION
input_df = st.session_state["input_df"]
input_dict = input_df.iloc[0].to_dict()

feature_cols = list(input_df.columns)

#
# # PREDICTION
#
pred = st.session_state["prediction_result"]
# pred = model.predict(input_df)[0]
# st.subheader("Ringkasan Arah Pertumbuhan Penjualan")
# st.metric("Perkiraan Pertumbuhan Penjualan Periode Berikutnya", f"{pred:.2f}%")
st.markdown("---")
st.subheader("Ringkasan Hasil Forecasting")

# Arah tren
if pred > 5:
    trend_text = "pertumbuhan"
elif pred < -5:
    trend_text = "penurunan"
else:
    trend_text = "relatif stabil"

# Level risiko
abs_pred = abs(pred)
if abs_pred > 20:
    risk_text = "Perubahan cukup besar, disarankan strategi agresif namun terukur."
elif abs_pred > 10:
    risk_text = "Terdapat indikasi kenaikan, perlu optimasi strategi untuk mempertahankan kenaikan."
else:
    risk_text = "Perubahan relatif kecil, kondisi pasar cenderung stabil."

# Layout hasil forecast
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("##### **Prediksi Pertumbuhan**")
    st.metric("Perkiraan Pertumbuhan", f"{pred:.2f}%", delta=f"{pred:.2f}%")

with col2:
    st.markdown("##### **Ringkasan Tren**")
    st.markdown(
        f"Kategori **{kategori}** diperkirakan **{trend_text}** "
        f"dengan angka {pred:.2f}% pada bulan berikutnya."
    )

with col3:
    st.markdown("##### **Indikasi Risiko**")
    st.markdown(risk_text)
    
# FEATURE ALIAS
feature_alias = {
    "Average_Selling_Price": "Rata-rata Harga Produk",
    "Units_Sold_Total": "Total Produk Terjual",
    "Average_Customer_Rating": "Rating Produk",
    "Number_of_Active_Sellers": "Jumlah Penjual Aktif",
    "Number_of_Active_Products": "Jumlah Produk Aktif",
    "Positive_Review_Ratio": "Rasio Review Positif",
    "Revenue_Last_Month": "Revenue Bulan Lalu",
    "Revenue_Two_Months_Ago": "Revenue Dua Bulan Lalu",
    "Units_Sold_Last_Month": "Unit Terjual Bulan Lalu",
    "3_Month_Average_Revenue": "Rata-rata Revenue 3 Bulan",
    "3_Month_Revenue_Volatility": "Fluktuasi Revenue 3 Bulan",
    "Price_Change (%)": "Promo / Perubahan Harga",
    "Category_Encoded": "Kategori Produk"
}

# FEATURE BUSINESS CATEGORY
feature_category = {
    "Price_Change (%)": "harga",
    "Average_Selling_Price": "harga",

    "Revenue_Last_Month": "historis",
    "Revenue_Two_Months_Ago": "historis",
    "3_Month_Average_Revenue": "historis",
    "3_Month_Revenue_Volatility": "historis",
    "Units_Sold_Last_Month": "historis",

    "Units_Sold_Total": "volume",
    "Number_of_Active_Products": "volume",
    "Number_of_Active_Sellers": "volume",

    "Average_Customer_Rating": "kualitas",
    "Positive_Review_Ratio": "kualitas"
}

# FEATURE DIGITAL MARKETING DIMENSION
feature_dimension = {
    "Price_Change (%)": "bagaimana promo atau perubahan harga memengaruhi minat beli",
    "Average_Selling_Price": "pengaruh harga terhadap keputusan beli pelanggan",

    "Revenue_Last_Month": "penjualan yang terjadi bulan lalu",
    "Revenue_Two_Months_Ago": "tren penjualan beberapa bulan terakhir",
    "3_Month_Average_Revenue": "kestabilan pendapatan rata-rata 3 bulan",
    "3_Month_Revenue_Volatility": "fluktuasi penjualan 3 bulan terakhir",
    "Units_Sold_Last_Month": "permintaan produk bulan lalu",

    "Units_Sold_Total": "jumlah produk yang laku saat ini",
    "Number_of_Active_Products": "total produk yang tersedia di pasar",
    "Number_of_Active_Sellers": "tingkat persaingan dari penjual lain",

    "Average_Customer_Rating": "bagaimana pelanggan menilai kualitas produk",
    "Positive_Review_Ratio": "seberapa banyak pelanggan puas dan percaya produk"
}

# IMPACT LEVEL FUNCTION
def get_impact_level(value):
    abs_val = abs(value)
    if abs_val > 3:
        return "dominan"
    elif abs_val > 1:
        return "moderat"
    elif abs_val > 0.3:
        return "minor"
    else:
        return "netral"

def global_context_insight(shap_global_df, pred):
    arah = "meningkat" if pred > 0 else "menurun" if pred < 0 else "cenderung stabil"
    top_feature_row = shap_global_df.iloc[0]
    top_feature_key = top_feature_row["feature_key"]
    top_feature_name = feature_alias.get(top_feature_key, top_feature_key)
    dimensi = feature_dimension.get(top_feature_key, "performa pemasaran")
    kontribusi_fmt = f"{top_feature_row['Kontribusi']:.1f}%"

    return (
        f"Pertumbuhan penjualan diproyeksikan **{arah}**. "
        f"Faktor dengan pengaruh terbesar berasal dari **{top_feature_name}**, "
        f"dengan kontribusi sekitar {kontribusi_fmt}, hal ini berperan pada **{dimensi}**."
    )
            
# FEATURE EXPLANATION 
feature_explanation = {
    "Units_Sold_Total":
        "Permintaan produk mencerminkan kekuatan pasar terhadap kategori ini. Volume penjualan yang tinggi biasanya menjadi indikator utama minat konsumen dan sangat memengaruhi arah pertumbuhan penjualan berikutnya.",

    "Average_Selling_Price":
        "Harga rata-rata produk berperan penting dalam menentukan daya beli konsumen. Penyesuaian harga atau strategi promosi dapat mengubah persepsi nilai produk dan berdampak langsung pada performa penjualan.",

    "Average_Customer_Rating":
        "Rating pelanggan mencerminkan persepsi kualitas produk di mata konsumen. Penilaian yang baik dapat meningkatkan kepercayaan pasar dan memperkuat keputusan pembelian.",

    "Number_of_Active_Products":
        "Jumlah produk aktif mencerminkan tingkat variasi pilihan di pasar. Semakin banyak produk yang tersedia, semakin besar peluang menjangkau berbagai segmen pelanggan, namun juga dapat memengaruhi distribusi permintaan antar produk.",

    "Price_Change (%)":
        "Perubahan harga atau promo memengaruhi sensitivitas konsumen terhadap produk. Diskon atau kenaikan harga dapat memicu perubahan perilaku beli dalam jangka pendek.",

    "Category_Encoded":
        "Karakteristik kategori produk memiliki pola permintaan yang berbeda-beda. Setiap kategori menunjukkan dinamika pasar tersendiri yang dapat memengaruhi potensi pertumbuhan penjualan."
}

# Arah prediksi global
if pred > 0.01:
    arah_prediksi = "pertumbuhan"
elif pred < -0.01:
    arah_prediksi = "penurunan"
else:
    arah_prediksi = "kestabilan"

# Insight Generator (Business Friendly)
def insight_generator(feature_key, feature_value, shap_percent, shap_value, arah_prediksi, derived=False):
    penjelasan = feature_explanation.get(
        feature_key,
        "Faktor ini berperan dalam prediksi pertumbuhan penjualan."
    )

    feature_name = feature_alias.get(feature_key, feature_key)
    
    # Gunakan tanda ± sesuai arah kontribusi
    if shap_value > 0:
        arah_kontribusi = "memperkuat"
        tanda = "+"
    elif shap_value < 0:
        arah_kontribusi = "menahan"
        tanda = "-"
    else:
        arah_kontribusi = "belum memberikan pengaruh signifikan"
        tanda = "±"

    persen_fmt = f"{tanda}{abs(shap_value):.2f}%"

    if derived:
        return (
            f"{feature_name} {arah_kontribusi} prediksi {arah_prediksi} penjualan. {penjelasan}"
        )
    else:
        return (
            f"{feature_name} saat ini {arah_kontribusi} pertumbuhan penjualan ({persen_fmt}). {penjelasan}"
        )
                                            
# Filter hanya fitur input user
user_features = [
    "Category_Encoded",         # Kategori Produk
    "Average_Selling_Price",    # Rata-rata Harga Produk
    "Units_Sold_Total",         # Total Produk Terjual
    "Average_Customer_Rating",  # Rating Produk
    "Number_of_Active_Products",# Jumlah Produk Aktif
    "Price_Change (%)"          # Promo Aktif
]

input_df_user = input_df[user_features]
input_dict_user = {k: input_dict[k] for k in user_features}

# Semua fitur model saat training
all_features = [
    "Category_Encoded","Average_Selling_Price","Units_Sold_Total",
    "Average_Customer_Rating","Number_of_Active_Sellers","Number_of_Active_Products",
    "Positive_Review_Ratio","Revenue_Last_Month","Revenue_Two_Months_Ago",
    "Units_Sold_Last_Month","3_Month_Average_Revenue","3_Month_Revenue_Volatility",
    "Price_Change (%)"
]

train_df = train_df[all_features]

# Gunakan konteks fitur yang sama dengan prediksi, bukan nilai rata-rata sintetis.
input_df_full = input_df.loc[:, all_features].astype(float)
    
# Render SHAP Lokal
explainer_shap = shap.TreeExplainer(
    model,
    feature_perturbation="tree_path_dependent"
)

shap_values = explainer_shap.shap_values(input_df_full)

base_value = explainer_shap.expected_value

# debug
# pred_normal = model.predict(input_df_full)

# pred_raw = model.predict(
#     input_df_full,
#     output_margin=True
# )

# st.write("Prediksi model:", pred_normal)
# st.write("Raw prediction:", pred_raw)

# st.write("SHAP reconstruction:", base_value + shap_values[0].sum())

# st.write("Prediksi model:", pred)
# st.write("Rekonstruksi SHAP:", base_value + shap_values[0].sum())

shap_local_df = pd.DataFrame({
    "feature_key": all_features,
    "Fitur": [feature_alias.get(f, f) for f in all_features],
    "Nilai": [input_df_full[f].values[0] for f in all_features],
    "Kontribusi": shap_values[0]
})

shap_local_df["Kontribusi"] = shap_local_df["Kontribusi"].round(3)

# filter hanya fitur input user
shap_local_df = shap_local_df[
    shap_local_df["feature_key"].isin(user_features)
]

# Top 3 fitur dari input user
# Top 3 fitur lokal murni
top_features = (
    shap_local_df
    .sort_values(by="Kontribusi", key=abs, ascending=False)
    .head(3)["feature_key"]
    .tolist()
)

# SHAP GLOBAL
st.markdown("---")
st.subheader("Faktor Utama yang Mempengaruhi Pertumbuhan Penjualan")

# SHAP GLOBAL (pakai data training)
train_sample = train_df.sample(200, random_state=42)

explainer_global = shap.Explainer(model)
shap_global = explainer_global(train_sample)

mean_abs_shap = np.abs(shap_global.values).mean(axis=0)

shap_global_df = pd.DataFrame({
    "feature_key": all_features,
    "Fitur": [feature_alias.get(f, f) for f in all_features],
    "Kontribusi": mean_abs_shap
})

# filter hanya fitur input user
shap_global_df = shap_global_df[
    shap_global_df["feature_key"].isin(user_features)
]

# Ambil top N fitur input user
top6_global_df = shap_global_df.sort_values("Kontribusi", ascending=False).head(6)

# Ambil top 1 fitur untuk insight
top1_global_feature = top6_global_df.iloc[0]["feature_key"]

# Layout 2 kolom: kiri diagram, kanan insight
col_g1, col_g2 = st.columns([2, 1])

with col_g1:
    # Plot batang horizontal 6 fitur
    fig = go.Figure(go.Bar(
        x=top6_global_df["Kontribusi"],
        y=top6_global_df["Fitur"],
        orientation="h",
        marker_color='teal'
    ))
    fig.update_layout(
        height=450,
        margin=dict(l=180, r=20, t=20, b=20),
        yaxis=dict(autorange="reversed")
    )
    st.plotly_chart(fig, use_container_width=True)

with col_g2:
    st.markdown("### Insight Utama")

    shap_percent_global = top6_global_df.iloc[0]["Kontribusi"] / top6_global_df["Kontribusi"].sum() * 100
    
    insight_text = global_context_insight(top6_global_df, pred)
    st.markdown(f"{insight_text}")
        
# LIME INSIGHT GENERATOR
def lime_narrative_dynamic(feat_key, contrib_value):
    feature_name = feature_alias.get(feat_key, feat_key)
    dimensi = feature_dimension.get(feat_key, "kondisi pasar saat ini")
    kategori = feature_category.get(feat_key, "pasar")

    # Mapping konteks kategori bisnis
    kategori_context = {
        "volume": "permintaan pasar",
        "harga": "strategi harga",
        "kualitas": "kepercayaan pelanggan",
        "historis": "tren penjualan sebelumnya"
    }

    konteks = kategori_context.get(kategori, "dinamika pasar")

    # ===== ARAH KONDISI =====
    if contrib_value > 0:
        arah = "cenderung mendukung"
        implikasi = {
            "volume": "ini bisa menjadi peluang untuk mendorong pertumbuhan lebih lanjut",
            "harga": "strategi harga saat ini sudah cukup kompetitif",
            "kualitas": "kepercayaan pelanggan masih terjaga",
            "historis": "tren sebelumnya masih memberikan dorongan positif"
        }
    elif contrib_value < 0:
        arah = "cenderung memberi tekanan"
        implikasi = {
            "volume": "perlu perhatian agar permintaan tidak melemah",
            "harga": "perlu evaluasi strategi promo atau positioning harga",
            "kualitas": "perlu menjaga konsistensi pengalaman pelanggan",
            "historis": "ada tekanan dari tren sebelumnya yang perlu diantisipasi"
        }
    else:
        arah = "belum memberikan dorongan kuat"
        implikasi = {
            "volume": "bisa menjadi area optimasi untuk meningkatkan permintaan",
            "harga": "masih ada ruang untuk eksplorasi strategi harga",
            "kualitas": "bisa ditingkatkan untuk memperkuat loyalitas pelanggan",
            "historis": "tren masih netral dan perlu dorongan tambahan"
        }

    pesan_implikasi = implikasi.get(kategori, "masih ada ruang untuk optimasi performa")

    return (
        f"{feature_name} saat ini {arah} pada penjualan. "
        f"Kondisi ini berkaitan dengan {dimensi}, "
        f"yang mencerminkan {konteks}, sehingga {pesan_implikasi}."
    )
                            
# SHAP & LIME LOKAL FINAL
st.markdown("---")
st.markdown(
    '<h2 style="text-align: center;">Analisis Faktor pada Kondisi Bisnis</h2>',
    unsafe_allow_html=True
)

col_l1, col_l2 = st.columns(2)

# ---------- SHAP LOKAL ---------- 
with col_l1:
    st.markdown("### Insight Utama Berdasarkan Kondisi Saat Ini")
    for f in top_features:
        val = input_dict[f]
        shap_val = shap_local_df.loc[
            shap_local_df["feature_key"] == f, "Kontribusi"
        ].values[0]

        st.markdown(
            f"- {insight_generator(f, val, shap_val, shap_val, arah_prediksi=trend_text)}"
        )

# ---------- LIME LOKAL FINAL ---------- 
with col_l2:
    st.markdown("### Dampak Faktor pada setiap kondisi")

    # Inisialisasi LIME
    # Sample data untuk LIME
    lime_background = train_df.sample(200, random_state=42)

    explainer_lime = lime.lime_tabular.LimeTabularExplainer(
        lime_background.values,
        feature_names=all_features,
        mode="regression",
        random_state=42,
    )

    lime_exp = explainer_lime.explain_instance(
        input_df_full.values[0],
        model.predict,
        num_features=len(all_features)
    )

    # Mapping nama fitur LIME ke key asli
    def map_lime_feat_to_key(lime_name):
        for f in user_features:
            if f.lower() in lime_name.lower():
                return f
        return None

    # Ambil data kontribusi top fitur input user
    lime_data = []
    for feat_name, val in lime_exp.as_list():
        key = map_lime_feat_to_key(feat_name)
        if key:
            lime_data.append((key, val))

    # Ambil top 3 fitur berdasarkan kontribusi absolut
    lime_data_top3 = sorted(lime_data, key=lambda x: abs(x[1]), reverse=True)[:3]

    # Render insight LIME
    # Ambil top 3 fitur dari LIME
    for feat_key, val in lime_data_top3:
        st.markdown(f"- {lime_narrative_dynamic(feat_key, val)}")

save_prediction({
    "shap_local_df": shap_local_df,
    "feature_alias": feature_alias,
    "feature_category": feature_category,
    "feature_dimension": feature_dimension,
    "kategori": kategori,
    "input_dict": input_dict
})
                            
# SIMPAN DATA UNTUK REKOMENDASI
# st.session_state["shap_local_df"] = shap_local_df
# st.session_state["feature_alias"] = feature_alias
# st.session_state["feature_category"] = feature_category
# st.session_state["feature_dimension"] = feature_dimension

# # context bisnis
# st.session_state["kategori"] = kategori
# st.session_state["input_dict"] = input_dict

# Set session state supaya halaman Rekomendasi tahu data tersedia
# if st.button("Lihat Rekomendasi"):
st.markdown("---")
st.markdown("#### **Untuk melihat Rekomendasi Strategis Berdasarkan Analisis ini, klik button rekomendasi**")
st.session_state["go_to_recommendation"] = True

st.page_link("pages/Rekomendasi.py", label="Rekomendasi")