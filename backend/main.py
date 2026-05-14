from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routes.solar_routes import router as solar_router
from .routes.geomagnetic_routes import router as geomagnetic_router
from .routes.analysis_routes import router as analysis_router
from .routes.prediction_routes import router as prediction_router
from .routes.training_routes import router as training_router
from .routes.workflow_routes import router as workflow_router
from .routes.reasoning_routes import router as reasoning_router
from .routes.satellite_safety_routes import router as satellite_safety_router

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(solar_router)
app.include_router(geomagnetic_router)
app.include_router(analysis_router)
app.include_router(prediction_router)
app.include_router(training_router)
app.include_router(workflow_router)
app.include_router(reasoning_router)
app.include_router(satellite_safety_router)

@app.get("/")
def root():
    return {
        "message": "Space weather API is running.",
        "docs": "/docs",
        "endpoint": "/solar-flares",
    }