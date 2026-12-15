from pathlib import Path

import numpy as np
import pandas as pd
import shap
from lime.lime_tabular import LimeTabularExplainer

from .forecast_service import (
    PredictionContextError,
    load_model,
    load_prediction_context,
    save_prediction_context,
)


PROJECT_ROOT = Path(__file__).resolve().parents[3]
TRAIN_DATA_PATH = PROJECT_ROOT / "data" / "split" / "train_data.csv"

FEATURES = [
    "Category_Encoded",
    "Average_Selling_Price",
    "Units_Sold_Total",
    "Average_Customer_Rating",
    "Number_of_Active_Sellers",
    "Number_of_Active_Products",
    "Positive_Review_Ratio",
    "Revenue_Last_Month",
    "Revenue_Two_Months_Ago",
    "Units_Sold_Last_Month",
    "3_Month_Average_Revenue",
    "3_Month_Revenue_Volatility",
    "Price_Change (%)",
]

USER_FEATURES = {
    "Category_Encoded",
    "Average_Selling_Price",
    "Units_Sold_Total",
    "Average_Customer_Rating",
    "Number_of_Active_Products",
    "Price_Change (%)",
}

FEATURE_ALIASES = {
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
    "Category_Encoded": "Kategori Produk",
}

FEATURE_CATEGORIES = {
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
    "Positive_Review_Ratio": "kualitas",
}

FEATURE_DIMENSIONS = {
    "Price_Change (%)": "pengaruh promo atau perubahan harga terhadap minat beli",
    "Average_Selling_Price": "pengaruh harga terhadap keputusan beli pelanggan",
    "Revenue_Last_Month": "penjualan yang terjadi bulan lalu",
    "Revenue_Two_Months_Ago": "tren penjualan beberapa bulan terakhir",
    "3_Month_Average_Revenue": "kestabilan pendapatan rata-rata tiga bulan",
    "3_Month_Revenue_Volatility": "fluktuasi penjualan tiga bulan terakhir",
    "Units_Sold_Last_Month": "permintaan produk bulan lalu",
    "Units_Sold_Total": "jumlah produk yang laku saat ini",
    "Number_of_Active_Products": "total produk yang tersedia",
    "Number_of_Active_Sellers": "tingkat persaingan dari penjual lain",
    "Average_Customer_Rating": "penilaian pelanggan terhadap kualitas produk",
    "Positive_Review_Ratio": "proporsi review positif pelanggan",
}

FEATURE_EXPLANATIONS = {
    "Units_Sold_Total": "Volume penjualan mencerminkan permintaan terhadap kategori produk.",
    "Average_Selling_Price": "Harga rata-rata berkaitan dengan daya beli dan positioning produk.",
    "Average_Customer_Rating": "Rating merangkum persepsi pelanggan terhadap kualitas produk.",
    "Number_of_Active_Products": "Jumlah produk aktif menunjukkan variasi pilihan yang tersedia.",
    "Price_Change (%)": "Perubahan harga pada input forecast merepresentasikan kondisi promo.",
    "Category_Encoded": "Kategori produk dapat memiliki pola permintaan yang berbeda.",
}


def _as_float(value) -> float:
    result = float(np.asarray(value).reshape(-1)[0])
    if not np.isfinite(result):
        raise PredictionContextError("Hasil analisis mengandung nilai non-finite.")
    return result


def _lime_narrative(feature_key: str, contribution: float) -> str:
    feature_name = FEATURE_ALIASES.get(feature_key, feature_key)
    dimension = FEATURE_DIMENSIONS.get(feature_key, "kondisi pasar saat ini")
    category = FEATURE_CATEGORIES.get(feature_key, "pasar")
    contexts = {
        "volume": "permintaan pasar",
        "harga": "strategi harga",
        "kualitas": "kepercayaan pelanggan",
        "historis": "tren penjualan sebelumnya",
        "pasar": "dinamika pasar",
    }

    if contribution > 0:
        direction = "cenderung mendukung"
        implication = {
            "volume": "ini dapat menjadi peluang untuk mendorong pertumbuhan",
            "harga": "strategi harga saat ini cukup kompetitif",
            "kualitas": "kepercayaan pelanggan masih terjaga",
            "historis": "tren sebelumnya memberikan dorongan positif",
        }
    elif contribution < 0:
        direction = "cenderung memberi tekanan"
        implication = {
            "volume": "permintaan perlu dipantau agar tidak melemah",
            "harga": "strategi promo atau positioning harga perlu dievaluasi",
            "kualitas": "konsistensi pengalaman pelanggan perlu dijaga",
            "historis": "tekanan dari tren sebelumnya perlu diantisipasi",
        }
    else:
        direction = "belum memberikan dorongan kuat"
        implication = {
            "volume": "masih ada ruang optimasi untuk meningkatkan permintaan",
            "harga": "masih ada ruang eksplorasi strategi harga",
            "kualitas": "kualitas dapat ditingkatkan untuk memperkuat loyalitas",
            "historis": "tren masih netral dan dapat dipantau",
        }

    return (
        f"{feature_name} {direction} pada output model. "
        f"Faktor ini berkaitan dengan {dimension} ({contexts.get(category, 'dinamika pasar')}); "
        f"{implication.get(category, 'kondisi ini dapat menjadi area optimasi')}."
    )


def analyze_prediction(prediction_id: str) -> dict:
    context = load_prediction_context(prediction_id)
    input_df = context.get("input_df")
    if not isinstance(input_df, pd.DataFrame):
        raise PredictionContextError("Fitur input forecast tidak tersedia.")

    missing_features = [name for name in FEATURES if name not in input_df.columns]
    if missing_features:
        raise PredictionContextError(
            f"Fitur input forecast tidak lengkap: {', '.join(missing_features)}."
        )

    model_input = input_df.loc[:, FEATURES].astype(float)
    training_data = pd.read_csv(TRAIN_DATA_PATH)
    missing_training_features = [
        name for name in FEATURES if name not in training_data.columns
    ]
    if missing_training_features:
        raise PredictionContextError(
            "Kolom training untuk analisis tidak lengkap: "
            f"{', '.join(missing_training_features)}."
        )

    training_features = training_data.loc[:, FEATURES].astype(float)
    if training_features.empty:
        raise PredictionContextError("Data training untuk analisis kosong.")

    model = load_model()
    local_explainer = shap.TreeExplainer(
        model,
        feature_perturbation="tree_path_dependent",
    )
    local_values = np.asarray(local_explainer.shap_values(model_input)).squeeze()
    if local_values.ndim != 1 or len(local_values) != len(FEATURES):
        raise PredictionContextError("Bentuk hasil SHAP lokal tidak sesuai.")

    base_value = _as_float(local_explainer.expected_value)
    local_records = []
    for feature, raw_value, raw_contribution in zip(
        FEATURES, model_input.iloc[0].tolist(), local_values.tolist()
    ):
        contribution = _as_float(raw_contribution)
        local_records.append(
            {
                "feature": feature,
                "label": FEATURE_ALIASES.get(feature, feature),
                "value": _as_float(raw_value),
                "contribution": contribution,
                "direction": (
                    "increases"
                    if contribution > 0
                    else "decreases"
                    if contribution < 0
                    else "neutral"
                ),
                "business_dimension": FEATURE_CATEGORIES.get(feature, "lain"),
                "interpretation": (
                    f"{FEATURE_ALIASES.get(feature, feature)} "
                    f"{'memperkuat' if contribution > 0 else 'menahan' if contribution < 0 else 'tidak mengubah'} "
                    "output model. "
                    f"{FEATURE_EXPLANATIONS.get(feature, 'Faktor ini turut diperhitungkan oleh model.')}"
                ),
            }
        )

    sample = training_features.sample(
        n=min(200, len(training_features)),
        random_state=42,
    )
    global_values = np.asarray(shap.Explainer(model)(sample).values)
    if global_values.ndim != 2 or global_values.shape[1] != len(FEATURES):
        raise PredictionContextError("Bentuk hasil SHAP global tidak sesuai.")

    global_importance = [
        {
            "feature": feature,
            "label": FEATURE_ALIASES.get(feature, feature),
            "contribution": _as_float(value),
        }
        for feature, value in zip(FEATURES, np.abs(global_values).mean(axis=0))
    ]
    global_importance.sort(key=lambda item: item["contribution"], reverse=True)

    lime_background = training_features.sample(
        n=min(200, len(training_features)),
        random_state=42,
    )
    lime_explainer = LimeTabularExplainer(
        lime_background.to_numpy(),
        feature_names=FEATURES,
        mode="regression",
        random_state=42,
    )

    def predict_lime_rows(rows):
        frame = pd.DataFrame(rows, columns=FEATURES).astype(float)
        return model.predict(frame)

    lime_explanation = lime_explainer.explain_instance(
        model_input.iloc[0].to_numpy(),
        predict_lime_rows,
        num_features=len(FEATURES),
    )
    lime_records = []
    for lime_feature, raw_contribution in lime_explanation.as_list():
        feature = next(
            (
                item
                for item in FEATURES
                if item.lower() in lime_feature.lower()
            ),
            None,
        )
        if feature is None:
            raise PredictionContextError(
                f"Fitur LIME tidak dapat dipetakan: {lime_feature}."
            )
        contribution = _as_float(raw_contribution)
        lime_records.append(
            {
                "feature": feature,
                "label": FEATURE_ALIASES.get(feature, feature),
                "contribution": contribution,
                "direction": (
                    "increases"
                    if contribution > 0
                    else "decreases"
                    if contribution < 0
                    else "neutral"
                ),
                "interpretation": _lime_narrative(feature, contribution),
            }
        )
    lime_records.sort(
        key=lambda item: abs(item["contribution"]),
        reverse=True,
    )

    positive_factors = [
        item for item in local_records if item["contribution"] > 0
    ]
    negative_factors = [
        item for item in local_records if item["contribution"] < 0
    ]
    positive_factors.sort(
        key=lambda item: item["contribution"],
        reverse=True,
    )
    negative_factors.sort(key=lambda item: item["contribution"])

    top_global = global_importance[0]
    conclusion = (
        f"SHAP lokal menemukan {len(positive_factors)} fitur dengan kontribusi "
        f"positif dan {len(negative_factors)} fitur dengan kontribusi negatif. "
        f"Fitur dengan kepentingan global tertinggi adalah {top_global['label']}. "
        "SHAP dan LIME menjelaskan output mentah XGBoost; nilai forecast akhir "
        "juga mencakup adjustment rule-based yang diterapkan setelah prediksi."
    )

    result = {
        "prediction_id": prediction_id,
        "prediction_result": _as_float(context["prediction_result"]),
        "raw_prediction_result": _as_float(
            context.get("raw_prediction_result", context["prediction_result"])
        ),
        "kategori": context["kategori"],
        "trend": context["trend"],
        "risk": context["risk"],
        "shap_base_value": base_value,
        "global_importance": global_importance,
        "shap_local": local_records,
        "lime_local": lime_records,
        "positive_factors": positive_factors,
        "negative_factors": negative_factors,
        "conclusion": conclusion,
    }

    context["analysis"] = result
    save_prediction_context(context)
    return result
