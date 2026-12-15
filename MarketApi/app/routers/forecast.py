
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from typing import Literal
from urllib.parse import quote

from app.services.forecast_analysis_service import analyze_prediction
from app.services.forecast_service import (
    PredictionContextError,
    PredictionNotFoundError,
    load_prediction_context,
    run_forecast,
)
from app.services.recommendation_service import recommend_prediction
from utils.pdf_export import generate_strategy_pdf

router = APIRouter(
    prefix="/forecast",
    tags=["Forecast"]
)


class ForecastRequest(BaseModel):
    kategori: str
    avg_price: float = Field(gt=0)
    total_sold: int = Field(gt=0)
    avg_rating: float = Field(ge=0, le=5)
    active_products: int = Field(gt=0)
    promo_active: Literal["Tidak", "Ya"] = "Tidak"


class PredictionIdRequest(BaseModel):
    prediction_id: str = Field(pattern=r"^[0-9a-f]{32}$")


@router.post("/predict")
def predict_forecast(data: ForecastRequest):

    try:
        return run_forecast(data.model_dump())

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
    except FileNotFoundError as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@router.post("/analyze")
def analyze_forecast(data: PredictionIdRequest):
    try:
        return analyze_prediction(data.prediction_id)
    except PredictionNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except PredictionContextError as e:
        raise HTTPException(status_code=409, detail=str(e)) from e


@router.post("/recommend")
def recommend_forecast(data: PredictionIdRequest):
    try:
        return recommend_prediction(data.prediction_id)
    except PredictionNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except PredictionContextError as e:
        raise HTTPException(status_code=409, detail=str(e)) from e


@router.post("/pdf")
def export_forecast_pdf(data: PredictionIdRequest):
    try:
        context = load_prediction_context(data.prediction_id)
    except PredictionNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except PredictionContextError as e:
        raise HTTPException(status_code=409, detail=str(e)) from e

    analysis = context.get("analysis")
    recommendation = context.get("recommendation")
    if not isinstance(analysis, dict) or not isinstance(recommendation, dict):
        raise HTTPException(
            status_code=409,
            detail="Analisis dan rekomendasi harus berhasil sebelum PDF dibuat.",
        )

    report_context = {
        "input": context.get("input_dict"),
        "risk": context.get("risk"),
        "analysis": analysis,
    }
    pdf_buffer = generate_strategy_pdf(
        kategori=context["kategori"],
        pred=context["prediction_result"],
        trend=context["trend"],
        result=recommendation,
        report_context=report_context,
    )
    filename = f"insightlytics_{quote(data.prediction_id)}.pdf"
    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
