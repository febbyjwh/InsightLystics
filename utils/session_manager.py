import streamlit as st
import pickle
import os

CACHE_PATH = "cache/prediction_cache.pkl"

# =====================================================
# SAVE SESSION (PREDIKSI → INTERPRETASI → REKOMENDASI)
# =====================================================
def save_prediction(data: dict):
    """
    Save data ke session + file cache
    Bisa dipakai untuk:
    - hasil prediksi
    - interpretasi SHAP/LIME
    - data rekomendasi
    """

    # Save ke session
    for k, v in data.items():
        st.session_state[k] = v

    # Save ke file
    os.makedirs("cache", exist_ok=True)

    # Merge dengan cache lama (biar ga overwrite)
    existing = {}
    if os.path.exists(CACHE_PATH):
        try:
            with open(CACHE_PATH, "rb") as f:
                existing = pickle.load(f)
        except:
            existing = {}

    existing.update(data)

    with open(CACHE_PATH, "wb") as f:
        pickle.dump(existing, f)


# =====================================================
# LOAD SESSION (AUTO FALLBACK FILE)
# =====================================================
def load_prediction():
    """
    Load session dari memory atau cache file
    Dipakai di halaman:
    - Interpretasi
    - Rekomendasi
    """

    # Kalau sudah ada di session → skip
    if "prediction" in st.session_state or "prediction_result" in st.session_state:
        return True

    # Fallback file cache
    if os.path.exists(CACHE_PATH):
        try:
            with open(CACHE_PATH, "rb") as f:
                data = pickle.load(f)
                for k, v in data.items():
                    st.session_state[k] = v
            return True
        except:
            return False

    return False


# =====================================================
# LOAD INTERPRETATION (KHUSUS HALAMAN ANALISIS)
# =====================================================
def ensure_interpretation_loaded():
    """
    Pastikan data interpretasi tersedia:
    - shap_local_df
    - feature_category
    - kategori
    """

    if "shap_local_df" in st.session_state:
        return True

    if not load_prediction():
        return False

    return "shap_local_df" in st.session_state


# =====================================================
# LOAD RECOMMENDATION CONTEXT
# =====================================================
def ensure_recommendation_ready():
    """
    Digunakan di halaman rekomendasi
    Pastikan semua context tersedia
    """

    required_keys = [
        "predictions",
        "shap_local_df",
        "feature_category",
        "kategori"
    ]

    # Kalau sudah lengkap
    if all(k in st.session_state for k in required_keys):
        return True

    # Coba load dari cache
    if not load_prediction():
        return False

    return all(k in st.session_state for k in required_keys)


# =====================================================
# CLEAR CACHE (RESET TOTAL)
# =====================================================
def clear_prediction():
    """Reset cache + session"""

    if os.path.exists(CACHE_PATH):
        os.remove(CACHE_PATH)

    keys = [
        # Prediksi
        "prediction",
        "prediction_result",
        "predictions",
        "input_df",
        "kategori",

        # Interpretasi
        "shap_local_df",
        "feature_alias",
        "feature_category",
        "feature_dimension",

        # Rekomendasi
        "dominant_dims",
        "go_to_recommendation",
        "input_dict"
    ]

    for k in keys:
        st.session_state.pop(k, None)