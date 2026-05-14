from __future__ import annotations

from ..models.ml_model import SolarFlareXGBoostModel
from ..models.solar_prediction import (
	FlarePredictionRequest,
	FlarePredictionResponse,
	SolarFlareFeatures,
	SolarFlarePrediction,
	SolarFlareModelStatus,
)

_predictor = SolarFlareXGBoostModel()


def train_model() -> SolarFlareModelStatus:
	metrics = _predictor.train()
	return SolarFlareModelStatus(**metrics)


def get_model_status() -> SolarFlareModelStatus:
	status = _predictor.status()
	return SolarFlareModelStatus(**status)


def predict_dangerous_flare(features: SolarFlareFeatures) -> SolarFlarePrediction:
	result = _predictor.predict(features)
	return SolarFlarePrediction(**result)


def predict_flare(request: FlarePredictionRequest) -> FlarePredictionResponse:
	"""Predict flare probability from xray_flux and sunspot_count.
	
	Derives flare_intensity from xray_flux using the inverse of flare class scaling.
	"""
	# Estimate flare intensity from xray_flux using class scale inverse
	scales = {
		'A': 1e-8,
		'B': 1e-7,
		'C': 1e-6,
		'M': 1e-5,
		'X': 1e-4,
	}
	
	# Determine which scale bracket the xray_flux falls into
	if request.xray_flux >= scales['X']:
		flare_intensity = request.xray_flux / scales['X']
	elif request.xray_flux >= scales['M']:
		flare_intensity = request.xray_flux / scales['M']
	elif request.xray_flux >= scales['C']:
		flare_intensity = request.xray_flux / scales['C']
	elif request.xray_flux >= scales['B']:
		flare_intensity = request.xray_flux / scales['B']
	else:
		flare_intensity = request.xray_flux / scales['A']
	
	# Create full features for prediction
	features = SolarFlareFeatures(
		xray_flux=request.xray_flux,
		sunspot_count=request.sunspot_count,
		flare_intensity=flare_intensity,
	)
	
	# Get prediction (returns dict)
	result = _predictor.predict(features)
	
	# Map to the simpler response format
	return FlarePredictionResponse(
		flare_probability=result['probability'],
		risk_level=result['risk_category'],
	)
