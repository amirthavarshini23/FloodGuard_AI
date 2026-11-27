import os
os.environ["LOKY_MAX_CPU_COUNT"] = "2"
import sys
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.health import router as health_router
from backend.api.dashboard import router as dashboard_router
from backend.api.predict import router as predict_router
from backend.api.map import router as map_router
from backend.api.routes import router as routes_router
from backend.api.dataset import router as dataset_router
from backend.api.models import router as models_router
from backend.api.incidents import router as incidents_router
from backend.api.real_forecast import router as real_forecast_router

app = FastAPI(
    title="FloodGuard AI — Environmental Intelligence API",
    description="High-performance backend API serving ML flood risk forecasting and NetworkX evacuation route optimization.",
    version="2.5.0",
)

# Configure CORS for local development and production
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "*",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Routers under /api
app.include_router(health_router, prefix="/api")
app.include_router(dashboard_router, prefix="/api")
app.include_router(predict_router, prefix="/api")
app.include_router(map_router, prefix="/api")
app.include_router(routes_router, prefix="/api")
app.include_router(dataset_router, prefix="/api")
app.include_router(models_router, prefix="/api")
app.include_router(incidents_router, prefix="/api")
app.include_router(real_forecast_router, prefix="/api")


@app.get("/")
def root():
    return {
        "service": "FloodGuard AI — Flood Risk Forecasting & Smart Evacuation API",
        "status": "operational",
        "docs_url": "/docs",
        "api_prefix": "/api",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
