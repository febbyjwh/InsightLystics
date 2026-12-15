import unittest

from MarketApi.app.services.recommendation_service import (
    PredictionContextError,
    generate_recommendation,
)


class RecommendationServiceTests(unittest.TestCase):
    def test_selects_existing_rules_from_shap_dimensions(self):
        shap_local = [
            {"feature": "Average_Selling_Price", "contribution": -1.2},
            {"feature": "Units_Sold_Total", "contribution": 0.8},
            {"feature": "Average_Customer_Rating", "contribution": 0.4},
            {"feature": "Revenue_Last_Month", "contribution": -9.0},
        ]
        feature_category = {
            "Average_Selling_Price": "harga",
            "Units_Sold_Total": "volume",
            "Average_Customer_Rating": "kualitas",
        }

        result = generate_recommendation(
            "kenaikan",
            shap_local,
            feature_category,
        )

        self.assertEqual(result["mode"], "growth")
        self.assertEqual(
            [item["key"] for item in result["strategies"]],
            ["bundling", "promo_taktis", "upselling", "premium_pricing"],
        )
        self.assertEqual(
            [item["priority"] for item in result["strategies"]],
            [1, 2, 3, 4],
        )
        self.assertTrue(result["strategies"][0]["reasons"])
        self.assertFalse(result["success_indicators_available"])

    def test_ties_keep_legacy_positive_dominance_rule(self):
        result = generate_recommendation(
            "fluktuatif",
            [
                {"feature": "Units_Sold_Total", "contribution": 0.3},
                {"feature": "Number_of_Active_Products", "contribution": -0.3},
            ],
            {
                "Units_Sold_Total": "volume",
                "Number_of_Active_Products": "volume",
            },
        )

        self.assertIn(
            "upselling",
            [item["key"] for item in result["strategies"]],
        )
        self.assertNotIn(
            "awareness",
            [item["key"] for item in result["strategies"]],
        )

    def test_rejects_recommendation_without_user_feature_shap(self):
        with self.assertRaisesRegex(PredictionContextError, "SHAP lokal"):
            generate_recommendation(
                "fluktuatif",
                [{"feature": "Revenue_Last_Month", "contribution": -0.5}],
                {"Revenue_Last_Month": "historis"},
            )


if __name__ == "__main__":
    unittest.main()
