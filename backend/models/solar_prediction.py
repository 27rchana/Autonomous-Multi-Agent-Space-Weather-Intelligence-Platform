from pydantic import BaseModel, Field


class SolarFlareFeatures(BaseModel):
	xray_flux: float = Field(..., gt=0, description="GOES X-ray flux value.")
	sunspot_count: int = Field(..., ge=0, description="Observed sunspot count.")
	flare_intensity: float = Field(..., ge=0, description="Flare intensity value.")


class SolarFlarePrediction(BaseModel):
	probability: float = Field(..., ge=0, le=1)
	risk_category: str


class FlarePredictionRequest(BaseModel):
	xray_flux: float = Field(..., gt=0, description="GOES X-ray flux value")
	sunspot_count: int = Field(..., ge=0, description="Observed sunspot count")


class FlarePredictionResponse(BaseModel):
	flare_probability: float = Field(..., ge=0, le=1, description="Probability of dangerous flare")
	risk_level: str = Field(..., description="Risk category: LOW, MODERATE, HIGH, CRITICAL")


class SolarFlareModelStatus(BaseModel):
	trained_at: str | None = None
	sample_count: int = 0
	positive_ratio: float = 0.0
	roc_auc: float | None = None
	accuracy: float | None = None
