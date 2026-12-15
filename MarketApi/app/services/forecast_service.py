
from pathlib import Path
from functools import lru_cache
import pickle
import re
import uuid

import numpy as np
import pandas as pd


# Lokasi project utama
PROJECT_ROOT = Path(__file__).resolve().parents[3]

MODEL_PATH = PROJECT_ROOT / "models" / "xgb_growth_best.pkl"
CACHE_DIR = PROJECT_ROOT / "cache" / "react_predictions"


KATEGORI_LIST = [
    "Makanan & Minuman",
    "Elektronik",
    "Handphone & Tablet",
    "Olahraga",
    "Pertukangan",
    "Kesehatan"
]

KATEGORI_MAP = {
    cat: i for i, cat in enumerate(KATEGORI_LIST)
}


class PredictionNotFoundError(Exception):
    pass


class PredictionContextError(Exception):
    pass


def _prediction_path(prediction_id: str) -> Path:
    if not re.fullmatch(r"[0-9a-f]{32}", prediction_id):
        raise ValueError("Prediction ID tidak valid.")
    return CACHE_DIR / f"{prediction_id}.pkl"


def load_prediction_context(prediction_id: str) -> dict:
    cache_file = _prediction_path(prediction_id)
    if not cache_file.is_file():
        raise PredictionNotFoundError("Hasil forecast tidak ditemukan.")

    with cache_file.open("rb") as f:
        context = pickle.load(f)

    if not isinstance(context, dict) or context.get("prediction_id") != prediction_id:
        raise PredictionContextError("Konteks forecast tidak valid.")

    return context


def save_prediction_context(context: dict) -> None:
    prediction_id = context.get("prediction_id")
    if not isinstance(prediction_id, str):
        raise PredictionContextError("Prediction ID tidak tersedia.")

    cache_file = _prediction_path(prediction_id)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    temporary_file = cache_file.with_suffix(".tmp")

    with temporary_file.open("wb") as f:
        pickle.dump(context, f)

    temporary_file.replace(cache_file)


# Load model sekali saja
@lru_cache(maxsize=1)
def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Model tidak ditemukan: {MODEL_PATH}"
        )

    with open(MODEL_PATH, "rb") as f:
        return pickle.load(f)


def run_forecast(data: dict):

    kategori = data["kategori"]
    avg_price = float(data["avg_price"])
    total_sold = int(data["total_sold"])
    avg_rating = float(data["avg_rating"])
    active_products = int(data["active_products"])
    promo_active = data["promo_active"]

    if kategori not in KATEGORI_MAP:
        raise ValueError("Kategori produk tidak valid.")

    # PREPROCESSING
    revenue_last_month = total_sold * avg_price
    revenue_two_months_ago = revenue_last_month * 0.974
    three_month_average = revenue_last_month * 0.98
    revenue_volatility = revenue_last_month * 0.46

    input_dict = {
        "Category_Encoded": KATEGORI_MAP[kategori],
        "Average_Selling_Price": avg_price,
        "Units_Sold_Total": total_sold,
        "Average_Customer_Rating": avg_rating,
        "Number_of_Active_Sellers": 23,
        "Number_of_Active_Products": active_products,
        "Positive_Review_Ratio": 0.97,
        "Revenue_Last_Month": np.log1p(revenue_last_month),
        "Revenue_Two_Months_Ago": np.log1p(
            revenue_two_months_ago
        ),
        "Units_Sold_Last_Month": total_sold,
        "3_Month_Average_Revenue": np.log1p(
            three_month_average
        ),
        "3_Month_Revenue_Volatility": np.log1p(
            revenue_volatility
        ),
        "Price_Change (%)": (
            0.0 if promo_active == "Tidak" else -0.1
        )
    }

    input_df = pd.DataFrame(
        [input_dict],
        columns=list(input_dict.keys())
    ).astype(float)

    # PREDICTION
    model = load_model()
    raw_pred = float(model.predict(input_df)[0])
    pred = raw_pred

    # RULE-BASED ADJUSTMENT
    if avg_rating < 2:
        pred *= 0.5
    elif avg_rating < 3:
        pred *= 0.8

    if active_products < 5:
        pred *= 0.6
    elif active_products < 10:
        pred *= 0.85

    if promo_active == "Tidak":
        pred *= 0.9

    adj_factor = 5 / (avg_rating + 1e-5)
    adj_factor = min(adj_factor / 5, 1)

    pred *= adj_factor

    pred = max(min(pred, 70), -20)

    # TREND
    if pred > 5:
        trend = "kenaikan"
    elif pred < -5:
        trend = "penurunan"
    else:
        trend = "fluktuatif"

    # INDIKASI RISIKO
    abs_pred = abs(pred)

    if abs_pred > 20:
        risk_text = (
            "Perubahan cukup besar, disarankan "
            "strategi agresif namun terukur."
        )
    elif abs_pred > 10:
        risk_text = (
            "Terdapat indikasi kenaikan, perlu optimasi "
            "strategi untuk mempertahankan kenaikan."
        )
    else:
        risk_text = (
            "Perubahan relatif kecil, kondisi pasar "
            "cenderung stabil."
        )
    # SIMPAN CONTEXT UNTUK REACT
    prediction_id = uuid.uuid4().hex

    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    context = {
        "prediction_id": prediction_id,
        "prediction_result": pred,
        "raw_prediction_result": raw_pred,
        "kategori": kategori,
        "input_df": input_df,
        "input_dict": input_dict,
        "trend": trend,
        "risk": risk_text,
    }

    save_prediction_context(context)

    return {
        "prediction_id": prediction_id,
        "prediction_result": pred,
        "raw_prediction_result": raw_pred,
        "kategori": kategori,
        "trend": trend,
        "risk": risk_text,
        "message": (
            f"Kategori {kategori} diperkirakan "
            f"mengalami {trend} sebesar {pred:.2f}%."
        )
    }
    
