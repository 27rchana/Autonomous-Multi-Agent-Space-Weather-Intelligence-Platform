"""AI reasoning system for space weather events with detailed explanations."""

from typing import Dict, Any
import math


class DangerAssessment:
	"""Detailed assessment of why an event is dangerous."""
	
	@staticmethod
	def generate(flare_intensity: float, geomagnetic_risk: float, cme_probability: float) -> Dict[str, Any]:
		"""Generate danger assessment.
		
		Args:
			flare_intensity: Solar flare severity (0-1)
			geomagnetic_risk: Geomagnetic storm risk (0-1)
			cme_probability: CME impact probability (0-1)
			
		Returns:
			dict with danger_level, danger_reasons, severity_breakdown
		"""
		combined_danger = (flare_intensity * 0.4 + geomagnetic_risk * 0.35 + cme_probability * 0.25)
		
		danger_reasons = []
		
		if flare_intensity > 0.7:
			danger_reasons.append(
				f"High-intensity solar flare ({flare_intensity:.1%}) emitting powerful X-rays and energetic particles that can damage satellites and disrupt communications."
			)
		elif flare_intensity > 0.4:
			danger_reasons.append(
				f"Moderate solar flare activity ({flare_intensity:.1%}) with potential for localized disruptions to power and communications systems."
			)
		
		if geomagnetic_risk > 0.7:
			danger_reasons.append(
				f"Severe geomagnetic storm risk ({geomagnetic_risk:.1%}) can induce currents in power grids and damage transformer equipment."
			)
		elif geomagnetic_risk > 0.4:
			danger_reasons.append(
				f"Elevated geomagnetic activity ({geomagnetic_risk:.1%}) may cause voltage irregularities in power transmission systems."
			)
		
		if cme_probability > 0.7:
			danger_reasons.append(
				f"High probability of CME impact ({cme_probability:.1%}) bringing energetic particles and magnetic field disturbances toward Earth."
			)
		elif cme_probability > 0.4:
			danger_reasons.append(
				f"Moderate CME probability ({cme_probability:.1%}) could deliver particle radiation and geomagnetic disturbances."
			)
		
		if not danger_reasons:
			danger_reasons.append("Space weather conditions are relatively benign with minimal immediate threats.")
		
		return {
			"combined_danger_score": round(combined_danger, 3),
			"danger_level": _get_danger_level(combined_danger),
			"danger_reasons": danger_reasons,
			"severity_breakdown": {
				"flare_contribution": round(flare_intensity * 0.4, 3),
				"geomagnetic_contribution": round(geomagnetic_risk * 0.35, 3),
				"cme_contribution": round(cme_probability * 0.25, 3),
			}
		}


class SatelliteImpactAssessment:
	"""Detailed assessment of satellite impacts."""
	
	@staticmethod
	def generate(flare_intensity: float, cme_probability: float, geomagnetic_risk: float) -> Dict[str, Any]:
		"""Generate satellite impact assessment.
		
		Args:
			flare_intensity: Solar flare severity
			cme_probability: CME probability
			geomagnetic_risk: Geomagnetic risk
			
		Returns:
			dict with affected_satellites, impact_mechanisms, vulnerable_systems
		"""
		satellite_risk = (flare_intensity * 0.5 + cme_probability * 0.3 + geomagnetic_risk * 0.2)
		
		impacts = []
		affected_satellite_types = []
		
		# Solar radiation pressure
		if flare_intensity > 0.5:
			impacts.append(
				"Solar X-ray and particle radiation can cause surface charging and damage to semiconductor circuits in satellites."
			)
			affected_satellite_types.extend(["Low Earth Orbit (LEO) satellites", "Medium Earth Orbit (MEO) satellites"])
		
		# Atmospheric drag
		if geomagnetic_risk > 0.6:
			impacts.append(
				"Geomagnetic storms heat the upper atmosphere, causing atmospheric drag that can lower satellite orbits and accelerate decay."
			)
			affected_satellite_types.append("LEO satellites (especially below 400 km altitude)")
		
		# CME particle storm
		if cme_probability > 0.6:
			impacts.append(
				"CME-driven particle storm can penetrate satellite shielding and cause single-event upsets (SEUs) in microelectronics."
			)
			affected_satellite_types.extend(["GPS satellites", "Communications satellites", "Earth observation satellites"])
		
		# Radiation belt enhancement
		if flare_intensity > 0.4 and cme_probability > 0.5:
			impacts.append(
				"Combined flare and CME activity can intensify radiation belts, increasing long-term damage risk to satellite electronics."
			)
		
		# Determine vulnerable systems
		vulnerable = {
			"direct_hits": [],
			"indirect_effects": [],
			"degraded_performance": [],
		}
		
		if satellite_risk > 0.7:
			vulnerable["direct_hits"] = ["Solar panels", "Optical sensors", "RF receivers"]
			vulnerable["indirect_effects"] = ["Onboard computers", "Data memory", "Power systems"]
			vulnerable["degraded_performance"] = ["Attitude control", "Thermal management", "Communications"]
		elif satellite_risk > 0.4:
			vulnerable["direct_hits"] = ["Solar panels", "Thermal radiators"]
			vulnerable["indirect_effects"] = ["RF receivers", "Power regulation"]
			vulnerable["degraded_performance"] = ["Communications", "Thermal management"]
		else:
			vulnerable["degraded_performance"] = ["Signal quality", "Data transmission rates"]
		
		return {
			"satellite_risk_score": round(satellite_risk, 3),
			"total_satellites_at_risk": _estimate_satellites_at_risk(satellite_risk),
			"impact_mechanisms": impacts if impacts else ["Minimal direct satellite impact expected"],
			"affected_satellite_types": list(set(affected_satellite_types)) if affected_satellite_types else ["Some degradation possible"],
			"vulnerable_systems": vulnerable,
		}


class CommunicationRiskAssessment:
	"""Detailed assessment of communication risks."""
	
	@staticmethod
	def generate(flare_intensity: float, geomagnetic_risk: float, cme_probability: float) -> Dict[str, Any]:
		"""Generate communication risk assessment.
		
		Args:
			flare_intensity: Solar flare severity
			geomagnetic_risk: Geomagnetic risk
			cme_probability: CME probability
			
		Returns:
			dict with communication_risks, affected_frequencies, outage_probability
		"""
		comm_risk = (flare_intensity * 0.4 + geomagnetic_risk * 0.4 + cme_probability * 0.2)
		
		risks = []
		affected_systems = []
		outage_probability = 0
		
		# HF radio
		if geomagnetic_risk > 0.5:
			risks.append(
				"HF radio communications disrupted or severely degraded due to ionospheric absorption and increased noise."
			)
			affected_systems.append("HF radio")
			outage_probability = max(outage_probability, geomagnetic_risk * 0.9)
		
		# Satellite communications
		if flare_intensity > 0.4 or cme_probability > 0.5:
			risks.append(
				"Satellite communication links may experience signal fading, bit errors, or complete outages due to ionospheric scintillation."
			)
			affected_systems.append("Satellite uplinks/downlinks")
			outage_probability = max(outage_probability, (flare_intensity * 0.5 + cme_probability * 0.5))
		
		# GPS/GNSS
		if flare_intensity > 0.3 or geomagnetic_risk > 0.6:
			risks.append(
				"GPS and GNSS positioning accuracy degraded or signals lost due to ionospheric refraction and signal blockage."
			)
			affected_systems.append("GPS/GNSS positioning")
		
		# Terrestrial microwave
		if geomagnetic_risk > 0.7:
			risks.append(
				"Terrestrial microwave links may experience increased path loss and atmospheric absorption."
			)
			affected_systems.append("Microwave relay systems")
		
		# Duration estimation
		if geomagnetic_risk > 0.6:
			duration_hours = 4 + (geomagnetic_risk - 0.6) * 20
		else:
			duration_hours = 1 + (flare_intensity * 3)
		
		return {
			"communication_risk_score": round(comm_risk, 3),
			"primary_risks": risks if risks else ["Minimal communication impact expected"],
			"affected_communication_systems": affected_systems if affected_systems else ["Minor signal degradation possible"],
			"estimated_outage_duration_hours": round(duration_hours, 1),
			"outage_probability": round(min(outage_probability, 0.95), 2),
			"recovery_time_hours": round(duration_hours * 1.5, 1),
		}


class ActionRecommendations:
	"""Generate actionable recommendations."""
	
	@staticmethod
	def generate(flare_intensity: float, geomagnetic_risk: float, cme_probability: float, 
	             satellite_risk: float = None, comm_risk: float = None) -> Dict[str, Any]:
		"""Generate action recommendations.
		
		Args:
			flare_intensity: Solar flare severity
			geomagnetic_risk: Geomagnetic risk
			cme_probability: CME probability
			satellite_risk: Estimated satellite risk (optional)
			comm_risk: Estimated communication risk (optional)
			
		Returns:
			dict with immediate_actions, contingency_plans, monitoring_suggestions, timeline
		"""
		overall_risk = (flare_intensity * 0.4 + geomagnetic_risk * 0.35 + cme_probability * 0.25)
		
		immediate_actions = []
		contingency_plans = []
		monitoring_suggestions = []
		
		if overall_risk > 0.8:
			immediate_actions.extend([
				"ACTIVATE EMERGENCY RESPONSE: Notify all critical infrastructure operators immediately.",
				"Transition to backup power systems and activate redundant communication channels.",
				"Increase satellite orbit monitoring frequency to every 15 minutes.",
				"Brief all personnel on space weather emergency procedures.",
				"Position backup crews for 24/7 operations.",
			])
			
			contingency_plans.extend([
				"Pre-stage repair crews and spare satellite components for rapid deployment.",
				"Prepare alternative communication routes and networks.",
				"Establish dedicated line to space weather prediction center.",
				"Alert all critical mission operators to expect possible outages.",
			])
			
			monitoring_suggestions.extend([
				"Monitor NOAA space weather alerts every 15 minutes.",
				"Track satellite telemetry for anomalies in real-time.",
				"Monitor power grid voltage and frequency continuously.",
			])
			
		elif overall_risk > 0.5:
			immediate_actions.extend([
				"Increase monitoring of critical systems to every 30 minutes.",
				"Review and prepare contingency communication plans.",
				"Brief senior management on potential impacts.",
				"Position additional support staff on standby.",
				"Verify backup systems are functional and ready.",
			])
			
			contingency_plans.extend([
				"Have backup communication systems ready for activation.",
				"Prepare for possible power system adjustments.",
				"Identify alternative data routes and backup providers.",
			])
			
			monitoring_suggestions.extend([
				"Monitor NOAA space weather alerts hourly.",
				"Check satellite anomaly reports regularly.",
				"Monitor power grid stability indicators.",
			])
			
		elif overall_risk > 0.2:
			immediate_actions.extend([
				"Review space weather status and outlook.",
				"Verify routine monitoring systems are operational.",
				"Ensure staff is aware of event.",
			])
			
			contingency_plans.append("Maintain awareness of developing conditions for escalation if needed.")
			
			monitoring_suggestions.extend([
				"Monitor NOAA space weather alerts daily.",
				"Review space weather forecasts regularly.",
			])
			
		else:
			immediate_actions.append("Continue routine operations with normal monitoring.")
			monitoring_suggestions.append("Monitor NOAA space weather space weather page for updates.")
		
		# Add communication-specific recommendations
		if comm_risk and comm_risk > 0.6:
			immediate_actions.append("Notify all communication operators about potential HF/satellite service degradation.")
			contingency_plans.append("Activate backup communication networks and terrestrial systems.")
		
		# Add satellite-specific recommendations
		if satellite_risk and satellite_risk > 0.7:
			immediate_actions.append("Alert satellite operators to reduce non-essential power usage and prepare for possible SEU events.")
			contingency_plans.append("Prepare for possible satellite anomalies and have technical teams on standby.")
		
		timeline = {
			"t_minus_1_hour": "Final preparations and system checks",
			"t_0": "Event peak - maximum impact expected",
			"t_plus_2_hours": "Peak effects begin to subside",
			"t_plus_6_hours": "Most effects diminish, but elevated risk remains",
			"t_plus_24_hours": "Full recovery expected",
		}
		
		return {
			"overall_risk_score": round(overall_risk, 3),
			"risk_category": _get_danger_level(overall_risk),
			"immediate_actions": immediate_actions,
			"contingency_plans": contingency_plans,
			"monitoring_suggestions": monitoring_suggestions,
			"event_timeline": timeline,
			"estimated_resolution_hours": round(24 * (1 - math.exp(-overall_risk * 2)), 1),
		}


class ReasoningEngine:
	"""Main reasoning engine orchestrating all assessments."""
	
	@staticmethod
	def analyze_event(flare_intensity: float, geomagnetic_risk: float, cme_probability: float) -> Dict[str, Any]:
		"""Generate comprehensive reasoning analysis for a space weather event.
		
		Args:
			flare_intensity: Solar flare severity (0-1)
			geomagnetic_risk: Geomagnetic storm risk (0-1)
			cme_probability: CME impact probability (0-1)
			
		Returns:
			dict with all reasoning components
		"""
		danger = DangerAssessment.generate(flare_intensity, geomagnetic_risk, cme_probability)
		satellites = SatelliteImpactAssessment.generate(flare_intensity, cme_probability, geomagnetic_risk)
		communications = CommunicationRiskAssessment.generate(flare_intensity, geomagnetic_risk, cme_probability)
		actions = ActionRecommendations.generate(
			flare_intensity, geomagnetic_risk, cme_probability,
			satellite_risk=satellites["satellite_risk_score"],
			comm_risk=communications["communication_risk_score"]
		)
		
		return {
			"event_analysis": {
				"flare_intensity": round(flare_intensity, 3),
				"geomagnetic_risk": round(geomagnetic_risk, 3),
				"cme_probability": round(cme_probability, 3),
			},
			"danger_assessment": danger,
			"satellite_impact": satellites,
			"communication_risk": communications,
			"recommended_actions": actions,
		}


def _get_danger_level(score: float) -> str:
	"""Classify danger level based on score."""
	if score < 0.2:
		return "LOW"
	elif score < 0.4:
		return "MODERATE"
	elif score < 0.7:
		return "HIGH"
	else:
		return "CRITICAL"


def _estimate_satellites_at_risk(risk_score: float) -> int:
	"""Estimate number of satellites at risk."""
	# Approximate: ~5000 active satellites in orbit
	base = 5000
	if risk_score < 0.3:
		return int(base * 0.05)
	elif risk_score < 0.5:
		return int(base * 0.15)
	elif risk_score < 0.7:
		return int(base * 0.35)
	else:
		return int(base * 0.65)
