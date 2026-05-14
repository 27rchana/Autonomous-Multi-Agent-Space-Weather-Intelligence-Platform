from fastapi import APIRouter, HTTPException

from ..models.solar_prediction import (
	FlarePredictionRequest,
	FlarePredictionResponse,
	SolarFlareFeatures,
	SolarFlareModelStatus,
	SolarFlarePrediction,
)
from ..services.prediction_service import get_model_status, predict_dangerous_flare, predict_flare, train_model

router = APIRouter(prefix="/prediction", tags=["prediction"])


@router.get("/status", response_model=SolarFlareModelStatus)
def prediction_status() -> SolarFlareModelStatus:
	return get_model_status()


@router.post("/train", response_model=SolarFlareModelStatus)
def prediction_train() -> SolarFlareModelStatus:
	try:
		return train_model()
	except Exception as exc:
		raise HTTPException(status_code=500, detail=f"Training failed: {exc}") from exc


@router.post("/dangerous-flare", response_model=SolarFlarePrediction)
def prediction_dangerous_flare(features: SolarFlareFeatures) -> SolarFlarePrediction:
	try:
		return predict_dangerous_flare(features)
	except Exception as exc:
		raise HTTPException(status_code=500, detail=f"Prediction failed: {exc}") from exc


@router.post("/predict-flare", response_model=FlarePredictionResponse)
def predict_flare_endpoint(request: FlarePredictionRequest) -> FlarePredictionResponse:
	try:
		return predict_flare(request)
	except Exception as exc:
		raise HTTPException(status_code=500, detail=f"Prediction failed: {exc}") from exc
