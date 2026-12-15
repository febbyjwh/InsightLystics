from .forecast_service import (
    PredictionContextError,
    load_prediction_context,
    save_prediction_context,
)


USER_FEATURES = {
    "Category_Encoded",
    "Average_Selling_Price",
    "Units_Sold_Total",
    "Average_Customer_Rating",
    "Number_of_Active_Products",
    "Price_Change (%)",
}

STRATEGY_PLAYBOOK = {
    "bundling": {
        "label": "Bundling Produk",
        "impact": "Meningkatkan nilai pembelian per transaksi",
        "how": [
            "Gunakan produk best seller sebagai magnet utama bundle dan tonjolkan di landing page atau marketplace",
            "Padukan dengan produk margin tinggi atau item slow moving",
            "Tawarkan diskon paket agar terasa lebih bernilai dibanding beli satuan",
        ],
        "example": "Gabungkan produk best seller dengan produk slow moving sebagai paket hemat dengan diskon 15%.",
    },
    "upselling": {
        "label": "Upselling Premium",
        "impact": "Meningkatkan average order value tanpa perlu menambah traffic",
        "how": [
            "Tampilkan varian premium atau paket upgrade di halaman produk",
            "Tambahkan opsi add-on atau upgrade saat proses checkout",
            "Gunakan label seperti 'Best Value' atau 'Paling Favorit' untuk meningkatkan konversi",
        ],
        "example": "Tawarkan upgrade dari paket basic ke premium dengan bonus mini size eksklusif.",
    },
    "promo_taktis": {
        "label": "Promo Simple",
        "impact": "Mendorong konversi cepat dengan memanfaatkan momentum jangka pendek",
        "how": [
            "Jalankan flash sale dengan durasi terbatas untuk menciptakan urgency",
            "Fokuskan promo ke audience retargeting yang sudah menunjukkan minat",
            "Gunakan copywriting yang menekankan kelangkaan dan batas waktu",
        ],
        "example": "Flash sale 3 jam khusus untuk pengunjung yang sudah add-to-cart tapi belum checkout.",
    },
    "premium_pricing": {
        "label": "Premium Pricing",
        "impact": "Mengoptimalkan margin melalui persepsi kualitas dan positioning brand",
        "how": [
            "Naikkan harga secara bertahap agar tetap terasa wajar bagi pasar",
            "Perkuat social proof seperti testimoni, review, dan before-after",
            "Bangun citra eksklusif lewat visual branding dan messaging iklan",
        ],
        "example": "Naikkan harga produk unggulan 8% sambil menambahkan badge 'Best Quality' dan testimoni premium.",
    },
    "reactivation": {
        "label": "Reaktivasi Pelanggan Lama",
        "impact": "Menghasilkan penjualan cepat dari basis pelanggan yang sudah ada",
        "how": [
            "Identifikasi pelanggan yang tidak bertransaksi dalam 60–90 hari terakhir",
            "Kirim penawaran personal melalui WhatsApp, email, atau push notification",
            "Gunakan retargeting ads dengan pesan yang lebih relevan dan personal",
        ],
        "example": "Kirim voucher personal via WhatsApp ke pelanggan lama dengan pesan eksklusif.",
    },
    "awareness": {
        "label": "Campaign Awareness",
        "impact": "Meningkatkan jangkauan brand dan membuka peluang demand baru",
        "how": [
            "Tingkatkan alokasi budget untuk campaign reach atau video views",
            "Gunakan konten edukatif yang membangun kepercayaan pasar",
            "Kolaborasi dengan micro-influencer yang relevan dengan niche brand",
        ],
        "example": "Video edukasi manfaat produk dikombinasikan dengan ads untuk menjangkau audience baru.",
    },
}


def _strategy_mode(trend: str) -> tuple[list[str], str]:
    if trend == "kenaikan":
        return [
            "Tren penjualan menunjukkan arah pertumbuhan yang positif.",
            "Fokus Strategi: percepat pertumbuhan dan memaksimalkan nilai tiap transaksi.",
        ], "growth"
    if trend == "penurunan":
        return [
            "Tren penjualan menunjukkan arah penurunan performa.",
            "Fokus Strategi: jaga stabilitas performa dan tingkatkan efisiensi marketing.",
        ], "defensive"
    return [
        "Tren penjualan menunjukkan arah pertumbuhan yang fluktuatif.",
        "Fokus Strategi: tetap fleksibel dan eksplorasi channel atau pendekatan baru.",
    ], "adaptive"


def generate_recommendation(
    trend: str,
    shap_local: list[dict],
    feature_category: dict[str, str],
) -> dict:
    diagnosis, mode = _strategy_mode(trend)
    impacts_by_dimension: dict[str, dict[str, int]] = {}

    for row in shap_local:
        feature = row.get("feature_key", row.get("feature"))
        if feature not in USER_FEATURES:
            continue

        contribution = float(row.get("Kontribusi", row.get("contribution", 0)))
        dimension = feature_category.get(
            feature,
            row.get("business_dimension", "lain"),
        )
        counts = impacts_by_dimension.setdefault(
            dimension,
            {"pos": 0, "neg": 0},
        )
        counts["pos" if contribution > 0 else "neg"] += 1

    if not impacts_by_dimension:
        raise PredictionContextError(
            "SHAP lokal untuk fitur bisnis belum tersedia."
        )

    dominant_dimensions = {
        dimension: "pos" if counts["pos"] >= counts["neg"] else "neg"
        for dimension, counts in impacts_by_dimension.items()
    }

    strategy_reasons: dict[str, list[str]] = {}

    def add_strategy(strategy: str, reason: str) -> None:
        reasons = strategy_reasons.setdefault(strategy, [])
        if reason not in reasons:
            reasons.append(reason)

    if dominant_dimensions.get("harga") == "neg":
        diagnosis.append("Pasar terlihat cukup sensitif terhadap perubahan harga.")
        add_strategy(
            "bundling",
            "Kontribusi fitur harga dominan negatif pada SHAP lokal.",
        )
        add_strategy(
            "promo_taktis",
            "Kontribusi fitur harga dominan negatif pada SHAP lokal.",
        )

    if dominant_dimensions.get("volume") == "pos":
        diagnosis.append("Permintaan masih tergolong kuat dan stabil")
        add_strategy(
            "upselling",
            "Kontribusi fitur volume dominan positif pada SHAP lokal.",
        )
        add_strategy(
            "bundling",
            "Kontribusi fitur volume dominan positif pada SHAP lokal.",
        )

    if dominant_dimensions.get("kualitas") == "pos":
        diagnosis.append(
            "Persepsi kualitas mendukung positioning produk di segmen premium."
        )
        add_strategy(
            "premium_pricing",
            "Kontribusi fitur kualitas dominan positif pada SHAP lokal.",
        )

    if dominant_dimensions.get("historis") == "neg":
        diagnosis.append("Tren historis memberi tekanan jangka pendek.")
        add_strategy(
            "reactivation",
            "Kontribusi fitur historis dominan negatif pada SHAP lokal.",
        )

    if dominant_dimensions.get("volume") == "neg":
        diagnosis.append(
            "Volume penjualan terlihat melemah dan perlu dorongan permintaan."
        )
        add_strategy(
            "awareness",
            "Kontribusi fitur volume dominan negatif pada SHAP lokal.",
        )

    strategies = []
    for priority, (strategy_key, reasons) in enumerate(
        strategy_reasons.items(),
        start=1,
    ):
        strategy = STRATEGY_PLAYBOOK[strategy_key]
        strategies.append(
            {
                "key": strategy_key,
                "title": strategy["label"],
                "impact": strategy["impact"],
                "reasons": reasons,
                "priority": priority,
                "priority_label": f"Prioritas {priority}",
                "steps": strategy["how"],
                "example": strategy["example"],
                "success_indicators": [],
            }
        )

    marketing_impacts = [
        STRATEGY_PLAYBOOK[key]["impact"]
        for key in strategy_reasons
    ]

    return {
        "diagnosis": diagnosis,
        "mode": mode,
        "marketing_impacts": marketing_impacts,
        "strategies": strategies,
        "success_indicators_available": False,
    }


def recommend_prediction(prediction_id: str) -> dict:
    context = load_prediction_context(prediction_id)
    analysis = context.get("analysis")
    if not isinstance(analysis, dict):
        raise PredictionContextError(
            "Analisis SHAP/LIME harus berhasil sebelum rekomendasi dibuat."
        )

    local_shap = analysis.get("shap_local")
    if not isinstance(local_shap, list):
        raise PredictionContextError("Hasil SHAP lokal tidak valid.")

    feature_categories = {
        row["feature"]: row.get("business_dimension", "lain")
        for row in local_shap
        if isinstance(row, dict) and isinstance(row.get("feature"), str)
    }
    result = generate_recommendation(
        trend=context["trend"],
        shap_local=local_shap,
        feature_category=feature_categories,
    )
    context["recommendation"] = result
    save_prediction_context(context)
    return {"prediction_id": prediction_id, **result}
