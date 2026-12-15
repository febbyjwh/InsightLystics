import streamlit as st
from PIL import Image

from MarketApi.app.services.recommendation_service import (
    generate_recommendation,
)
from utils.pdf_export import generate_strategy_pdf
from utils.session_manager import ensure_recommendation_ready


ensure_recommendation_ready()
required_keys = ["prediction_result", "shap_local_df", "feature_category", "kategori"]
missing = [key for key in required_keys if key not in st.session_state]
if missing:
    st.markdown("<br><br><br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown(
            """
            <div style="text-align: center;">
                <h3>Rekomendasi Belum Tersedia</h3>
                <p>
                Untuk menampilkan rekomendasi, sistem perlu hasil forecast dan analisisnya terlebih dahulu.<br>
                Jalankan analisisnya dulu ya, nanti saran rekomendasi akan muncul di sini.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        img = Image.open("inly-gradasi.png")
        img_col1, img_col2, img_col3 = st.columns([1, 2, 1])
        with img_col2:
            st.image(img, width=360)
    st.stop()

pred = st.session_state["prediction_result"]
shap_df = st.session_state["shap_local_df"].copy()
feature_category = st.session_state["feature_category"]
kategori = st.session_state["kategori"]

st.set_page_config(
    page_title="Rekomendasi",
    page_icon="inly.png",
    layout="wide",
)

if pred > 5:
    trend = "kenaikan"
elif pred < -5:
    trend = "penurunan"
else:
    trend = "fluktuatif"

result = generate_recommendation(
    trend=trend,
    shap_local=shap_df.to_dict(orient="records"),
    feature_category=feature_category,
)

st.sidebar.header("Rekomendasi")
st.sidebar.markdown(
    "Sistem menganalisis pola data yang ada untuk membantu Anda menentukan langkah marketing."
)
st.markdown(
    """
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
    """,
    unsafe_allow_html=True,
)


def get_smart_badge(impact_text):
    text = impact_text.lower()
    if "nilai" in text or "transaksi" in text or "penjualan" in text:
        return "Pendorong Penjualan"
    if "margin" in text or "profit" in text:
        return "Optimasi Profit"
    if "pelanggan lama" in text:
        return "Aktifkan Pelanggan Lama"
    if "traffic" in text or "demand" in text or "jangkauan" in text:
        return "Peluang Pertumbuhan"
    return "Insight Marketing"


def get_badge_html(text):
    mapping = {
        "Pendorong Penjualan": "#D1FADF",
        "Peluang Pertumbuhan": "#FFE7C2",
        "Optimasi Profit": "#E9D7FE",
        "Aktifkan Pelanggan Lama": "#D6E4FF",
        "Insight Marketing": "#E5E7EB",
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


st.title("Rekomendasi Strategi Digital Marketing")
st.subheader(
    f"Rekomendasi ini dibuat berdasarkan hasil forecasting dan hasil analisisnya pada kategori **{kategori}**"
)

st.markdown("---")
st.markdown("## Ringkasan Kondisi Bisnis")
diagnosis_list = result["diagnosis"][:4]
cols = st.columns(4)
for index, (col, diagnosis) in enumerate(zip(cols, diagnosis_list), start=1):
    with col:
        with st.container(border=True):
            st.caption(f"Insight {index}")
            st.write(diagnosis)

st.markdown("---")
st.markdown("## Dampak Marketing")
cols = st.columns(3)
for col, impact in zip(cols, result["marketing_impacts"][:3]):
    with col:
        with st.container():
            st.caption("Potensi Dampak Marketing")
            st.markdown(
                get_badge_html(get_smart_badge(impact)),
                unsafe_allow_html=True,
            )
            st.write(impact)

st.markdown("---")
st.markdown("## Strategi Rekomendasi")
cols = st.columns(3)
for index, strategy in enumerate(result["strategies"][:3]):
    with cols[index]:
        with st.expander(
            f"📌 {strategy['priority_label']} · {strategy['title']}",
            expanded=False,
        ):
            st.write(f"**Dampak Marketing:** {strategy['impact']}")
            st.write("**Alasan:**")
            for reason in strategy["reasons"]:
                st.write(f"- {reason}")
            st.write("**Cara Eksekusi:**")
            for step in strategy["steps"]:
                st.write(f"- {step}")
            st.info(f"Contoh: {strategy['example']}")

st.markdown("---")
st.markdown("## Ringkasan")
st.info(
    f"Bisnis kamu diprediksi akan mengalami **{trend}**. "
    "Rekomendasi di atas disusun dari hasil forecast dan kontribusi SHAP lokal."
)

st.markdown("---")
st.markdown("### Download Laporan")
pdf_file = generate_strategy_pdf(
    kategori=kategori,
    pred=pred,
    trend=trend,
    result=result,
)
st.download_button(
    label="Download PDF Strategi",
    data=pdf_file,
    file_name=f"strategi_marketing_{kategori}.pdf",
    mime="application/pdf",
)
