import streamlit as st
import pandas as pd
from PIL import Image
from utils.pdf_export import generate_strategy_pdf

from utils.session_manager import ensure_recommendation_ready

ensure_recommendation_ready()
required_keys = ["prediction_result", "shap_local_df", "feature_category", "kategori"]
missing = [k for k in required_keys if k not in st.session_state]
if missing:
    st.markdown("<br><br><br>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1,2,1])

    with col2:
        st.markdown("""
        <div style="text-align: center;">
            <h3>Rekomendasi Belum Tersedia</h3>
            <p>
            Untuk menampilkan rekomendasi, sistem perlu hasil forecast dan analisisnya terlebih dahulu.<br>
            Jalankan analisisnya dulu ya, nanti saran rekomendasi akan muncul di sini.
            </p>
        </div>
        """, unsafe_allow_html=True)

        img = Image.open("inly-gradasi.png")

        img_col1, img_col2, img_col3 = st.columns([1,2,1])
        with img_col2:
            st.image(img, width=360)

    st.stop()

# ================================
# LOAD DATA
# ================================
pred = st.session_state["prediction_result"]
shap_df = st.session_state["shap_local_df"].copy()
feature_category = st.session_state["feature_category"]
kategori = st.session_state["kategori"]

# ================================
# PAGE CONFIG
# ================================
st.set_page_config(
    page_title="Rekomendasi",
    page_icon="inly.png",
    layout="wide"
)

st.sidebar.header("Rekomendasi")
st.sidebar.markdown(
    "Sistem menganalisis pola data yang ada untuk membantu Anda menentukan langkah marketing."
)

st.markdown("""
<style>
[data-testid="stExpander"] {
    border: 1px solid #e6e6e6;
    border-radius: 14px;
    padding: 10px 12px;
    background-color: #ffffff;
    box-shadow: 0 4px 14px rgba(0,0,0,0.06);
    transition: 0.2s ease;
}
[data-testid="stExpander"]:hover {
    box-shadow: 0 6px 18px rgba(0,0,0,0.1);
}
</style>
""", unsafe_allow_html=True)

st.title("Rekomendasi Strategi Digital Marketing")
st.subheader(f"Rekomendasi ini dibuat berdasarkan hasil forecasting dan hasil analisisnya pada kategori **{kategori}**")

# STRATEGY PLAYBOOK (KNOWLEDGE BASE)
STRATEGY_PLAYBOOK = {
    "bundling": {
        "label": "Bundling Produk",
        "impact": "Meningkatkan nilai pembelian per transaksi",
        "how": [
            "Gunakan produk best seller sebagai magnet utama bundle dan tonjolkan di landing page atau marketplace",
            "Padukan dengan produk margin tinggi atau item slow moving",
            "Tawarkan diskon paket agar terasa lebih bernilai dibanding beli satuan",
        ],
        "example": "Gabungkan produk (a) best seller dengan produk (b) slow moving sebagai paket hemat dengan diskon 15%."
    },
    "upselling": {
        "label": "Upselling Premium",
        "impact": "Meningkatkan average order value tanpa perlu menambah traffic",
        "how": [
            "Tampilkan varian premium atau paket upgrade di halaman produk",
            "Tambahkan opsi add-on atau upgrade saat proses checkout",
            "Gunakan label seperti 'Best Value' atau 'Paling Favorit' untuk meningkatkan konversi"
        ],
        "example": "Tawarkan upgrade dari paket basic ke premium dengan bonus mini size eksklusif."
    },
    "promo_taktis": {
        "label": "Promo Simple",
        "impact": "Mendorong konversi cepat dengan memanfaatkan momentum jangka pendek",
        "how": [
            "Jalankan flash sale dengan durasi terbatas untuk menciptakan urgency",
            "Fokuskan promo ke audience retargeting yang sudah menunjukkan minat",
            "Gunakan copywriting yang menekankan kelangkaan dan batas waktu"
        ],
        "example": "Flash sale 3 jam khusus untuk pengunjung yang sudah add-to-cart tapi belum checkout."
    },
    "premium_pricing": {
        "label": "Premium Pricing",
        "impact": "Mengoptimalkan margin melalui persepsi kualitas dan positioning brand",
        "how": [
            "Naikkan harga secara bertahap agar tetap terasa wajar bagi pasar",
            "Perkuat social proof seperti testimoni, review, dan before-after",
            "Bangun citra eksklusif lewat visual branding dan messaging iklan"
        ],
        "example": "Naikkan harga produk unggulan 8% sambil menambahkan badge 'Best Quality' dan testimoni premium."
    },
    "reactivation": {
        "label": "Reaktivasi Pelanggan Lama",
        "impact": "Menghasilkan penjualan cepat dari basis pelanggan yang sudah ada",
        "how": [
            "Identifikasi pelanggan yang tidak bertransaksi dalam 60–90 hari terakhir",
            "Kirim penawaran personal melalui WhatsApp, email, atau push notification",
            "Gunakan retargeting ads dengan pesan yang lebih relevan dan personal"
        ],
        "example": "Kirim voucher personal via WhatsApp ke pelanggan lama dengan pesan eksklusif."
    },
    "awareness": {
        "label": "Campaign Awareness",
        "impact": "Meningkatkan jangkauan brand dan membuka peluang demand baru",
        "how": [
            "Tingkatkan alokasi budget untuk campaign reach atau video views",
            "Gunakan konten edukatif yang membangun kepercayaan pasar",
            "Kolaborasi dengan micro-influencer yang relevan dengan niche brand"
        ],
        "example": "Video edukasi manfaat produk dikombinasikan dengan ads untuk menjangkau audience baru."
    }
}

# DETEKSI TREND
if pred > 5:
    trend = "kenaikan"
elif pred < -5:
    trend = "penurunan"
else:
    trend = "fluktuatif"

# SHAP → DIMENSI DOMINAN
shap_df["impact"] = shap_df["Kontribusi"].apply(lambda x: "pos" if x > 0 else "neg")
shap_df["dimensi"] = shap_df["feature_key"].map(lambda k: feature_category.get(k, "lain"))

agg = shap_df.groupby(["dimensi", "impact"]).size().unstack(fill_value=0)

dominant_dims = {}
for dim in agg.index:
    dominant_dims[dim] = "pos" if agg.loc[dim].get("pos", 0) >= agg.loc[dim].get("neg", 0) else "neg"

# KNOWLEDGE ENGINE
def knowledge_based_recommendation(trend, dominant_dims):
    diagnosis = []
    strategies = []

    # Forecast reasoning
    if trend == "naik":
        diagnosis.append("Tren penjualan menunjukkan arah pertumbuhan yang positif.")
        mode = "growth"
    elif trend == "turun":
        diagnosis.append("Tren penjualan menunjukkan arah penurunan performa.")
        mode = "defensive"
    else:
        diagnosis.append("Tren penjualan menunjukkan arah pertumbuhan yang fluktuatif.")
        mode = "adaptive"

    # Dimensi reasoning
    if dominant_dims.get("harga") == "neg":
        diagnosis.append("Pasar terlihat cukup sensitif terhadap perubahan harga.")
        strategies += ["bundling", "promo_taktis"]

    if dominant_dims.get("volume") == "pos":
        diagnosis.append("Permintaan masih tergolong kuat dan stabil")
        strategies += ["upselling", "bundling"]

    if dominant_dims.get("kualitas") == "pos":
        diagnosis.append("Persepsi kualitas mendukung positioning produk di segmen premium.")
        strategies += ["premium_pricing"]

    if dominant_dims.get("historis") == "neg":
        diagnosis.append("Tren historis memberi tekanan jangka pendek.")
        strategies += ["reactivation"]

    if dominant_dims.get("volume") == "neg":
        diagnosis.append("Volume penjualan terlihat melemah dan perlu dorongan permintaan.")
        strategies += ["awareness"]

    # Strategy mode
    if mode == "growth":
        diagnosis.append("Fokus Strategi: percepat pertumbuhan dan memaksimalkan nilai tiap transaksi.")
    elif mode == "defensive":
        diagnosis.append("Fokus Strategi: jaga stabilitas performa dan tingkatkan efisiensi marketing.")
    else:
        diagnosis.append("Fokus Strategi: tetap fleksibel dan eksplorasi channel atau pendekatan baru.")

    strategies = list(set(strategies))
    return diagnosis, strategies, mode

# HELPER FUNCTIONS
def marketing_impact_interpretation(strategies):
    return [STRATEGY_PLAYBOOK[s]["impact"] for s in strategies]

def build_strategy_output(strategies):
    outputs = []
    for strat in strategies:
        data = STRATEGY_PLAYBOOK[strat]
        outputs.append({
            "title": data["label"],
            "impact": data["impact"],
            "steps": data["how"],
            "example": data["example"]
        })
    return outputs

def get_smart_badge(impact_text):
    text = impact_text.lower()

    if "nilai" in text or "transaksi" in text or "penjualan" in text:
        return "Pendorong Penjualan"
    elif "margin" in text or "profit" in text:
        return "Optimasi Profit"
    elif "pelanggan lama" in text:
        return "Aktifkan Pelanggan Lama"
    elif "traffic" in text or "demand" in text or "jangkauan" in text:
        return "Peluang Pertumbuhan"
    else:
        return "Insight Marketing"
  
def get_badge_html(text):
    mapping = {
        "Pendorong Penjualan": "#D1FADF",   # green soft strong
        "Peluang Pertumbuhan": "#FFE7C2",   # orange soft strong
        "Optimasi Profit": "#E9D7FE",       # purple soft strong
        "Aktifkan Pelanggan Lama": "#D6E4FF", # blue soft strong
        "Insight Marketing": "#E5E7EB"      # neutral
    }

    color = mapping.get(text, "#E5E7EB")

    return f"""
    <div style="
        display:inline-block;
        background:{color};
        padding:5px 12px;
        border-radius:999px;
        font-size:12px;
        font-weight:600;
        margin-bottom:6px;
    ">
        {text}
    </div>
    """
    
def get_badge_microcopy(text):
    micro = {
        "Pendorong Penjualan": "Fokus meningkatkan konversi & transaksi",
        "Peluang Pertumbuhan": "Membuka potensi demand baru",
        "Optimasi Profit": "Meningkatkan margin & nilai produk",
        "Aktifkan Pelanggan Lama": "Menghidupkan kembali pelanggan lama",
    }
    return micro.get(text, "")

def generate_full_recommendation(trend, dominant_dims):
    diagnosis, strategies, mode = knowledge_based_recommendation(trend, dominant_dims)
    impacts = marketing_impact_interpretation(strategies)
    strategy_details = build_strategy_output(strategies)

    return {
        "diagnosis": diagnosis,
        "mode": mode,
        "marketing_impacts": impacts,
        "strategies": strategy_details
    }

# RUN ENGINE
result = generate_full_recommendation(trend, dominant_dims)

# OUTPUT UI
st.markdown("---")
st.markdown("## Ringkasan Kondisi Bisnis")

diagnosis_list = result["diagnosis"][:4]
col1, col2, col3, col4 = st.columns(4)

cols = [col1, col2, col3, col4]

for i, (col, diag) in enumerate(zip(cols, diagnosis_list), start=1):
    with col:
        with st.container(border=True):
            st.caption(f"Insight {i}")
            st.write(diag)

st.markdown("---")
st.markdown("## Dampak Marketing")

impacts = result["marketing_impacts"][:3]
col1, col2, col3 = st.columns(3)
cols = [col1, col2, col3]

for col, imp in zip(cols, impacts):
    with col:
        with st.container():
            st.caption("Potensi Dampak Marketing")
            badge = get_smart_badge(imp)
            st.markdown(get_badge_html(badge), unsafe_allow_html=True)
            # st.caption(get_badge_microcopy(badge))
            st.write(imp)

st.markdown("---")
st.markdown("## Strategi Rekomendasi")

cols = st.columns(3)

for i, strat in enumerate(result["strategies"][:3]):
    with cols[i]:
        with st.expander(f"📌 {strat['title']}", expanded=False):
            st.write(f"**Dampak Marketing:** {strat['impact']}")
            st.write("**Cara Eksekusi:**")
            for step in strat["steps"]:
                st.write(f"- {step}")
            st.info(f"Contoh: {strat['example']}")

# SUMMARY
st.markdown("---")
st.markdown("## 🤖 Ringkasan")

st.info(
    f"""
    Bisnis kamu diprediksi akan mengalami **{trend}**. 
    Rekomendasi di atas disusun dari pola data penjualan dan faktor utama yang paling berpengaruh,
    jadi bisa langsung digunakan sebagai dasar keputusan strategi marketing.
    """
)

st.markdown("---")
st.markdown("### Download Laporan")

pdf_file = generate_strategy_pdf(
    kategori=kategori,
    pred=pred,
    trend=trend,
    result=result
)

st.download_button(
    label="Download PDF Strategi",
    data=pdf_file,
    file_name=f"strategi_marketing_{kategori}.pdf",
    mime="application/pdf"
)