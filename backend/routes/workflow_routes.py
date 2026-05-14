"""FastAPI routes for multi-agent space weather workflow."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Any, Dict, List
import sys
from pathlib import Path

# Add agents path
sys.path.insert(0, str(Path(__file__).parent.parent / "agents"))

from langgraph_workflow import SolarAgent, CMEAgent, RiskAgent, AlertAgent

router = APIRouter(prefix="/workflow", tags=["workflow"])


class WorkflowInput(BaseModel):
	"""Input for space weather intelligence workflow."""
	solar_flare_class: str = Field(..., example="M5.6", description="Solar flare classification (A-X scale)")
	xray_flux: float = Field(..., example=1.2e-5, description="GOES X-ray flux value")
	sunspot_count: int = Field(..., example=150, description="Current sunspot count")
	cme_speed: float = Field(default=0, example=1500, description="CME speed in km/s")
	cme_direction: str = Field(default="no", example="yes", description="CME directed at Earth: 'yes' or 'no'")


class AgentAnalysis(BaseModel):
	"""Output from individual agent."""
	data: Dict[str, Any]
	status: str = "success"


class WorkflowResponse(BaseModel):
	"""Final response from space weather workflow."""
	solar_analysis: Dict[str, Any]
	cme_analysis: Dict[str, Any]
	risk_analysis: Dict[str, Any]
	alert_message: Dict[str, Any]
	final_risk_level: str = Field(..., description="LOW, MODERATE, HIGH, or CRITICAL")
	final_probability: float = Field(..., description="Risk probability 0-1")
	executive_summary: str = Field(..., description="Concise warning message")


@router.post("/space-weather", response_model=WorkflowResponse)
async def analyze_space_weather(input_data: WorkflowInput) -> WorkflowResponse:
	"""
	Run multi-agent space weather intelligence workflow.
	
	Analyzes solar flares, CMEs, and estimates satellite/infrastructure risk
	using a coordinated multi-agent system.
	
	Args:
		input_data: Solar and CME event parameters
		
	Returns:
		WorkflowResponse with all agent analyses and final risk assessment
	"""
	try:
		# Initialize state
		state = {
			"solar_flare_class": input_data.solar_flare_class,
			"xray_flux": input_data.xray_flux,
			"sunspot_count": input_data.sunspot_count,
			"cme_speed": input_data.cme_speed,
			"cme_direction": input_data.cme_direction,
			"solar_analysis": {},
			"cme_analysis": {},
			"risk_analysis": {},
			"alert_message": {},
		}
		
		# Run agents sequentially
		state["solar_analysis"] = SolarAgent.analyze(state)
		state["cme_analysis"] = CMEAgent.analyze(state)
		state["risk_analysis"] = RiskAgent.analyze(state)
		alert = AlertAgent.analyze(state)
		
		state["alert_message"] = alert
		
		return WorkflowResponse(
			solar_analysis=state["solar_analysis"],
			cme_analysis=state["cme_analysis"],
			risk_analysis=state["risk_analysis"],
			alert_message=alert,
			final_risk_level=alert["alert_level"],
			final_probability=alert["combined_risk_score"],
			executive_summary=alert["message"],
		)
		
	except Exception as e:
		raise HTTPException(status_code=500, detail=f"Workflow error: {str(e)}")


@router.get("/status")
async def workflow_status() -> Dict[str, Any]:
	"""Get status of workflow service."""
	return {
		"status": "operational",
		"agents": ["SolarAgent", "CMEAgent", "RiskAgent", "AlertAgent"],
		"mode": "sequential",
		"version": "1.0",
	}


@router.post("/solar-analysis", response_model=AgentAnalysis)
async def solar_analysis(input_data: WorkflowInput) -> AgentAnalysis:
	"""Get solar analysis only."""
	state = {
		"solar_flare_class": input_data.solar_flare_class,
		"xray_flux": input_data.xray_flux,
		"sunspot_count": input_data.sunspot_count,
		"cme_speed": 0,
		"cme_direction": "no",
		"solar_analysis": {},
		"cme_analysis": {},
		"risk_analysis": {},
		"alert_message": {},
	}
	analysis = SolarAgent.analyze(state)
	return AgentAnalysis(data=analysis)


@router.post("/cme-analysis", response_model=AgentAnalysis)
async def cme_analysis(input_data: WorkflowInput) -> AgentAnalysis:
	"""Get CME analysis only."""
	state = {
		"solar_flare_class": input_data.solar_flare_class,
		"xray_flux": input_data.xray_flux,
		"sunspot_count": input_data.sunspot_count,
		"cme_speed": input_data.cme_speed,
		"cme_direction": input_data.cme_direction,
		"solar_analysis": {},
		"cme_analysis": {},
		"risk_analysis": {},
		"alert_message": {},
	}
	analysis = CMEAgent.analyze(state)
	return AgentAnalysis(data=analysis)
