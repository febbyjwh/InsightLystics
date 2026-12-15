from fastapi import Query
from app.services import trend_service
from app.models.trend_model import TrendResponse
from typing import List, Optional

def get_trends_controller(
    level: str = Query("yearly", regex="^(yearly|monthly)$"),
    year: Optional[int] = None,
    categories: Optional[str] = None
) -> List[TrendResponse]:

    category_list = categories.split(",") if categories else None
    data = trend_service.fetch_trends(level=level, year=year, categories=category_list)
    return data
