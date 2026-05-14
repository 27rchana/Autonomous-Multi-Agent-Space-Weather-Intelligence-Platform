"""LangGraph multi-agent workflow for space weather intelligence."""

from typing import Any, TypedDict
from langgraph.graph import StateGraph, START, END
import math


class SpaceWeatherState(TypedDict):
	"""Shared state for space weather intelligence agents."""
	
	# Input data
	solar_flare_class: str  # e.g., "M5.6", "X2.4"
	xray_flux: float  # GOES X-ray flux value
	sunspot_count: int  # Observed sunspot count
	cme_speed: float  # CME speed in km/s (optional)
	cme_direction: str  # Direction toward Earth: "yes" or "no"
	
	# Agent outputs
	solar_analysis: dict[str, Any]  # SolarAgent output
	cme_analysis: dict[str, Any]  # CMEAgent output
	risk_analysis: dict[str, Any]  # RiskAgent output
	alert_message: dict[str, Any]  # AlertAgent output
	
	# Final assessment
	final_risk_level: str  # LOW, MODERATE, HIGH, CRITICAL
	final_probability: float  # 0-1 risk probability
	executive_summary: str  # Concise warning/assessment


class SolarAgent:
	"""Analyzes solar flare intensity and characteristics."""
	
	@staticmethod
	def analyze(state: SpaceWeatherState) -> dict[str, Any]:
		"""Analyze solar flare intensity from class and X-ray flux.
		
		Args:
			state: Shared space weather state
			
		Returns:
			dict with flare_severity, probability_score, explanation
		"""
		flare_class = state.get("solar_flare_class", "C1.0")
		xray_flux = state.get("xray_flux", 1e-6)
		
		# Parse flare class
		class_letter = flare_class[0].upper() if flare_class else "C"
		try:
			class_intensity = float(flare_class[1:]) if len(flare_class) > 1 else 1.0
		except (ValueError, IndexError):
			class_intensity = 1.0
		
		# Define severity thresholds
		severity_map = {
			"A": (0, 0.1),  # Low
			"B": (0.1, 0.3),  # Low-Moderate
			"C": (0.3, 0.5),  # Moderate
			"M": (0.5, 0.8),  # High
			"X": (0.8, 1.0),  # Critical
		}
		
		base_severity, max_severity = severity_map.get(class_letter, (0, 0.1))
		flare_severity = base_severity + (class_intensity / 10.0) * (max_severity - base_severity)
		flare_severity = min(1.0, max(0.0, flare_severity))
		
		# Calculate probability from X-ray flux
		flux_log = math.log10(max(xray_flux, 1e-9))
		probability = 1.0 / (1.0 + math.exp(-5 * (flux_log + 5)))
		
		return {
			"flare_severity": round(flare_severity, 3),
			"probability_score": round(probability, 3),
			"class_letter": class_letter,
			"class_intensity": class_intensity,
			"xray_flux": xray_flux,
			"explanation": f"{flare_class} flare with X-ray flux {xray_flux:.2e} indicates significant solar activity.",
		}


class CMEAgent:
	"""Analyzes Coronal Mass Ejection danger."""
	
	@staticmethod
	def analyze(state: SpaceWeatherState) -> dict[str, Any]:
		"""Analyze CME danger based on speed and direction.
		
		Args:
			state: Shared space weather state
			
		Returns:
			dict with cme_danger, arrival_probability, explanation
		"""
		cme_speed = state.get("cme_speed", 0)
		cme_direction = state.get("cme_direction", "no").lower()
		
		# Speed thresholds (km/s)
		if cme_speed < 500:
			speed_danger = 0.1
		elif cme_speed < 1000:
			speed_danger = 0.4
		elif cme_speed < 2000:
			speed_danger = 0.7
		else:
			speed_danger = 0.95
		
		# Direction factor
		direction_factor = 0.9 if cme_direction == "yes" else 0.3
		
		# Combined danger
		cme_danger = speed_danger * direction_factor
		arrival_probability = 0.8 if cme_direction == "yes" else 0.2
		
		status = "Earth-directed" if cme_direction == "yes" else "Not Earth-directed"
		
		return {
			"cme_danger": round(cme_danger, 3),
			"arrival_probability": round(arrival_probability, 3),
			"speed_km_s": cme_speed,
			"direction": status,
			"explanation": f"CME with speed {cme_speed} km/s, {status}. Danger level: {cme_danger:.1%}",
		}


class RiskAgent:
	"""Estimates satellite and infrastructure risk."""
	
	@staticmethod
	def analyze(state: SpaceWeatherState) -> dict[str, Any]:
		"""Estimate satellite and infrastructure risk.
		
		Args:
			state: Shared space weather state
			
		Returns:
			dict with satellite_risk, infrastructure_risk, explanation
		"""
		solar_analysis = state.get("solar_analysis", {})
		cme_analysis = state.get("cme_analysis", {})
		sunspot_count = state.get("sunspot_count", 0)
		
		solar_severity = solar_analysis.get("flare_severity", 0)
		cme_danger = cme_analysis.get("cme_danger", 0)
		
		# Satellite risk based on solar activity
		solar_risk = solar_severity * 0.6 + cme_danger * 0.4
		
		# Infrastructure risk influenced by sunspot count
		sunspot_factor = min(sunspot_count / 300.0, 1.0)
		infrastructure_risk = solar_risk * 0.7 + sunspot_factor * 0.3
		
		# Overall satellite risk
		satellite_risk = (solar_risk + infrastructure_risk) / 2.0
		
		return {
			"satellite_risk": round(satellite_risk, 3),
			"infrastructure_risk": round(infrastructure_risk, 3),
			"sunspot_count": sunspot_count,
			"affected_systems": _get_affected_systems(satellite_risk, infrastructure_risk),
			"explanation": f"Satellite risk {satellite_risk:.1%}, Infrastructure risk {infrastructure_risk:.1%}",
		}


class AlertAgent:
	"""Generates warning messages based on risk assessment."""
	
	@staticmethod
	def analyze(state: SpaceWeatherState) -> dict[str, Any]:
		"""Generate alert messages.
		
		Args:
			state: Shared space weather state
			
		Returns:
			dict with alert_level, message, recommendations
		"""
		solar_analysis = state.get("solar_analysis", {})
		cme_analysis = state.get("cme_analysis", {})
		risk_analysis = state.get("risk_analysis", {})
		
		solar_prob = solar_analysis.get("probability_score", 0)
		cme_danger = cme_analysis.get("cme_danger", 0)
		satellite_risk = risk_analysis.get("satellite_risk", 0)
		
		# Determine alert level
		combined_risk = (solar_prob * 0.4 + cme_danger * 0.35 + satellite_risk * 0.25)
		
		if combined_risk < 0.3:
			alert_level = "LOW"
			alert_color = "green"
			message = "Space weather conditions are normal. No significant threats."
		elif combined_risk < 0.6:
			alert_level = "MODERATE"
			alert_color = "yellow"
			message = "Moderate space weather activity detected. Increased monitoring recommended."
		elif combined_risk < 0.8:
			alert_level = "HIGH"
			alert_color = "orange"
			message = "High space weather activity. Satellite operators should take precautions."
		else:
			alert_level = "CRITICAL"
			alert_color = "red"
			message = "CRITICAL space weather event. Immediate action recommended."
		
		recommendations = _get_recommendations(alert_level, solar_analysis, cme_analysis)
		
		return {
			"alert_level": alert_level,
			"alert_color": alert_color,
			"combined_risk_score": round(combined_risk, 3),
			"message": message,
			"recommendations": recommendations,
		}


def _get_affected_systems(satellite_risk: float, infrastructure_risk: float) -> list[str]:
	"""Determine which systems are affected."""
	systems = []
	if satellite_risk > 0.5:
		systems.extend(["GPS", "Communications Satellites", "Weather Satellites"])
	if satellite_risk > 0.7:
		systems.extend(["Power Grids", "Transformers"])
	if infrastructure_risk > 0.6:
		systems.append("Radio Communications")
	return systems if systems else ["None significant"]


def _get_recommendations(alert_level: str, solar_analysis: dict, cme_analysis: dict) -> list[str]:
	"""Generate actionable recommendations."""
	recommendations = []
	
	if alert_level == "LOW":
		recommendations.append("Continue routine operations")
	elif alert_level == "MODERATE":
		recommendations.append("Increase monitoring frequency")
		recommendations.append("Notify satellite operators")
	elif alert_level == "HIGH":
		recommendations.append("Activate emergency protocols")
		recommendations.append("Brief executive team")
		recommendations.append("Prepare backup systems")
	elif alert_level == "CRITICAL":
		recommendations.append("EXECUTE EMERGENCY RESPONSE")
		recommendations.append("Activate all backup systems immediately")
		recommendations.append("Inform all critical infrastructure operators")
		recommendations.append("Prepare contingency plans")
	
	cme_danger = cme_analysis.get("cme_danger", 0)
	if cme_danger > 0.7:
		recommendations.append("Expect geomagnetic storm impact in 12-24 hours")
	
	return recommendations


def build_workflow() -> StateGraph:
	"""Build the LangGraph workflow.
	
	Returns:
		StateGraph: Configured multi-agent workflow
	"""
	workflow = StateGraph(SpaceWeatherState)
	
	# Add solar analysis node
	def solar_node(state: SpaceWeatherState) -> dict:
		state["solar_analysis"] = SolarAgent.analyze(state)
		return state
	
	# Add CME analysis node
	def cme_node(state: SpaceWeatherState) -> dict:
		state["cme_analysis"] = CMEAgent.analyze(state)
		return state
	
	# Add risk assessment node (depends on solar and CME)
	def risk_node(state: SpaceWeatherState) -> dict:
		state["risk_analysis"] = RiskAgent.analyze(state)
		return state
	
	# Add alert generation node (depends on all analysis)
	def alert_node(state: SpaceWeatherState) -> dict:
		alert = AlertAgent.analyze(state)
		state["alert_message"] = alert
		
		# Set final assessment
		state["final_risk_level"] = alert["alert_level"]
		state["final_probability"] = alert["combined_risk_score"]
		state["executive_summary"] = alert["message"]
		
		return state
	
	# Register nodes
	workflow.add_node("solar", solar_node)
	workflow.add_node("cme", cme_node)
	workflow.add_node("risk", risk_node)
	workflow.add_node("alert", alert_node)
	
	# Define edges
	workflow.add_edge(START, "solar")
	workflow.add_edge(START, "cme")
	workflow.add_edge("solar", "risk")
	workflow.add_edge("cme", "risk")
	workflow.add_edge("risk", "alert")
	workflow.add_edge("alert", END)
	
	return workflow


def run_workflow(input_data: dict[str, Any]) -> SpaceWeatherState:
	"""Run the space weather intelligence workflow.
	
	Args:
		input_data: Initial state with solar_flare_class, xray_flux, sunspot_count, etc.
		
	Returns:
		SpaceWeatherState: Final state with all agent outputs and assessment
	"""
	workflow = build_workflow()
	app = workflow.compile()
	
	# Initialize state
	initial_state: SpaceWeatherState = {
		"solar_flare_class": input_data.get("solar_flare_class", "C1.0"),
		"xray_flux": input_data.get("xray_flux", 1e-6),
		"sunspot_count": input_data.get("sunspot_count", 0),
		"cme_speed": input_data.get("cme_speed", 0),
		"cme_direction": input_data.get("cme_direction", "no"),
		"solar_analysis": {},
		"cme_analysis": {},
		"risk_analysis": {},
		"alert_message": {},
		"final_risk_level": "LOW",
		"final_probability": 0.0,
		"executive_summary": "",
	}
	
	# Execute workflow
	final_state = app.invoke(initial_state)
	
	return final_state
