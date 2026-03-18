from fastapi import FastAPI
from app.routers import trends

app = FastAPI(title="Market API")

# Root friendly
@app.get("/")
def root():
    return {"message": "Market API running! Use /market/trends endpoint."}

# Include router
app.include_router(trends.router)