import pandas as pd
import numpy as np
import joblib


class GrowthForecastPipeline:
    def __init__(self, preprocessor_path, model_path):
        self.preprocessor = joblib.load(preprocessor_path)
        self.model = joblib.load(model_path)

        # URUTAN FITUR WAJIB SAMA DENGAN TRAINING
        self.feature_order = [
            "category_encoded",
            "avg_price",
            "total_sold",
            "avg_rating",
            "active_shop_count",
            "active_product_count",
            "positive_sentiment_ratio",
            "revenue_lag_1",
            "revenue_lag_2",
            "sold_lag_1",
            "rolling_mean_revenue_3",
            "rolling_std_revenue_3",
            "price_change"
        ]

        self.category_map = {
            "Makanan & Minuman": 0,
            "Elektronik": 1,
            "Handphone & Tablet": 2,
            "Olahraga": 3,
            "Pertukangan": 4,
            "Kesehatan": 5
        }

    # =============================
    # BUILD FEATURES
    # =============================
    def _build_features(self, input_dict, history):
        category = input_dict["category"]
        avg_price = input_dict["avg_price"]
        total_sold = input_dict["total_sold"]
        avg_rating = input_dict["avg_rating"]
        active_products = input_dict["active_product_count"]

        rev_lag1, rev_lag2, rev_lag3 = history

        data = {
            "category_encoded": self.category_map.get(category, 0),
            "avg_price": avg_price,
            "total_sold": total_sold,
            "avg_rating": avg_rating,
            "active_shop_count": 50,
            "active_product_count": active_products,
            "positive_sentiment_ratio": 0.7,
            "revenue_lag_1": rev_lag1,
            "revenue_lag_2": rev_lag2,
            "sold_lag_1": total_sold * 0.9,
            "rolling_mean_revenue_3": np.mean(history),
            "rolling_std_revenue_3": np.std(history),
            "price_change": 0.05
        }

        # PENTING: enforce order
        df = pd.DataFrame([data])[self.feature_order]
        return df

    # =============================
    def _predict_step(self, input_dict, history):
        features = self._build_features(input_dict, history)
        X = self.preprocessor.transform(features)
        return self.model.predict(X)[0]

    # =============================
    def forecast_3_months(self, input_dict):
        base_revenue = input_dict["avg_price"] * input_dict["total_sold"]

        history = [
            base_revenue * 0.8,
            base_revenue * 0.9,
            base_revenue
        ]

        predictions = [0]

        for _ in range(3):
            pred = self._predict_step(input_dict, history)
            predictions.append(pred)

            new_rev = history[-1] * (1 + pred)
            history = history[1:] + [new_rev]

        return predictions