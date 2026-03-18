from fastapi import APIRouter
from app.controllers import trends_controller

router = APIRouter()

@router.get("/market/trends")
def trends(
    level: str = "yearly",
    year: int = None,
    categories: str = None
):
    return trends_controller.get_trends_controller(level=level, year=year, categories=categories)