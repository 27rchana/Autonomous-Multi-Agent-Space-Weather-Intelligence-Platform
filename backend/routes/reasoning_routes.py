"""FastAPI routes for AI reasoning system."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Any, Dict
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from reasoning.reasoning_engine import ReasoningEngine

router = APIRouter(prefix="/reasoning", tags=["reasoning"])


class ReasoningInput(BaseModel):
	"""Input for reasoning system."""
	flare_intensity: float = Field(..., ge=0, le=1, example=0.7, description="Solar flare severity 0-1")
	geomagnetic_risk: float = Field(..., ge=0, le=1, example=0.6, description="Geomagnetic storm risk 0-1")
	cme_probability: float = Field(..., ge=0, le=1, example=0.5, description="CME impact probability 0-1")


class ReasoningResponse(BaseModel):
	"""Detailed reasoning output."""
	event_analysis: Dict[str, Any]
	danger_assessment: Dict[str, Any]
	satellite_impact: Dict[str, Any]
	communication_risk: Dict[str, Any]
	recommended_actions: Dict[str, Any]


@router.post("/analyze", response_model=ReasoningResponse)
async def analyze_space_weather_event(input_data: ReasoningInput) -> ReasoningResponse:
	"""
	Generate detailed AI reasoning for a space weather event.
	
	Provides comprehensive analysis of:
	- Why the event is dangerous
	- Satellite impact mechanisms and risks
	- Communication system vulnerabilities
	- Recommended actions and contingency plans
	
	Args:
		input_data: Event parameters (flare intensity, geomagnetic risk, CME probability)
		
	Returns:
		ReasoningResponse with detailed explanations and recommendations
	"""
	try:
		analysis = ReasoningEngine.analyze_event(
			flare_intensity=input_data.flare_intensity,
			geomagnetic_risk=input_data.geomagnetic_risk,
			cme_probability=input_data.cme_probability,
		)
		return ReasoningResponse(**analysis)
	except Exception as e:
		raise HTTPException(status_code=500, detail=f"Reasoning analysis error: {str(e)}")


@router.post("/danger-assessment")
async def get_danger_assessment(input_data: ReasoningInput) -> Dict[str, Any]:
	"""Get detailed danger assessment only."""
	from reasoning.reasoning_engine import DangerAssessment
	analysis = DangerAssessment.generate(
		input_data.flare_intensity,
		input_data.geomagnetic_risk,
		input_data.cme_probability
	)
	return analysis


@router.post("/satellite-impact")
async def get_satellite_impact(input_data: ReasoningInput) -> Dict[str, Any]:
	"""Get detailed satellite impact assessment only."""
	from reasoning.reasoning_engine import SatelliteImpactAssessment
	analysis = SatelliteImpactAssessment.generate(
		input_data.flare_intensity,
		input_data.cme_probability,
		input_data.geomagnetic_risk
	)
	return analysis


@router.post("/communication-risk")
async def get_communication_risk(input_data: ReasoningInput) -> Dict[str, Any]:
	"""Get detailed communication risk assessment only."""
	from reasoning.reasoning_engine import CommunicationRiskAssessment
	analysis = CommunicationRiskAssessment.generate(
		input_data.flare_intensity,
		input_data.geomagnetic_risk,
		input_data.cme_probability
	)
	return analysis


@router.post("/recommendations")
async def get_recommendations(input_data: ReasoningInput) -> Dict[str, Any]:
	"""Get action recommendations only."""
	from reasoning.reasoning_engine import ActionRecommendations
	analysis = ActionRecommendations.generate(
		input_data.flare_intensity,
		input_data.geomagnetic_risk,
		input_data.cme_probability
	)
	return analysis


@router.get("/status")
async def reasoning_status() -> Dict[str, Any]:
	"""Get status of reasoning system."""
	return {
		"status": "operational",
		"capabilities": [
			"danger_assessment",
			"satellite_impact_analysis",
			"communication_risk_assessment",
			"action_recommendations"
		],
		"version": "1.0",
	}
