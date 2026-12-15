from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from fastapi import FastAPI
from app.routers import trends, forecast

app = FastAPI(title="Market API")

@app.get("/")
def root():
    return {"message": "Market API running!"}

app.include_router(trends.router)
app.include_router(forecast.router)