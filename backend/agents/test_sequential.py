"""Simplified workflow test without parallel nodes."""

from backend.agents.langgraph_workflow import SolarAgent, CMEAgent, RiskAgent, AlertAgent
import json


def sequential_workflow(input_data):
	"""Run agents sequentially instead of in parallel."""
	
	# Initialize state
	state = {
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
	
	# Run agents sequentially
	state["solar_analysis"] = SolarAgent.analyze(state)
	state["cme_analysis"] = CMEAgent.analyze(state)
	state["risk_analysis"] = RiskAgent.analyze(state)
	alert = AlertAgent.analyze(state)
	
	state["alert_message"] = alert
	state["final_risk_level"] = alert["alert_level"]
	state["final_probability"] = alert["combined_risk_score"]
	state["executive_summary"] = alert["message"]
	
	return state


def test_scenarios():
	"""Test with multiple scenarios."""
	
	scenarios = [
		{
			"name": "Low Activity",
			"data": {
				"solar_flare_class": "A1.0",
				"xray_flux": 1e-8,
				"sunspot_count": 20,
				"cme_speed": 100,
				"cme_direction": "no",
			},
		},
		{
			"name": "Moderate Activity",
			"data": {
				"solar_flare_class": "M5.6",
				"xray_flux": 1.2e-5,
				"sunspot_count": 150,
				"cme_speed": 1500,
				"cme_direction": "yes",
			},
		},
		{
			"name": "Critical Event",
			"data": {
				"solar_flare_class": "X2.4",
				"xray_flux": 2.4e-4,
				"sunspot_count": 280,
				"cme_speed": 3200,
				"cme_direction": "yes",
			},
		},
	]
	
	for scenario in scenarios:
		print("=" * 70)
		print(f"SCENARIO: {scenario['name']}")
		print("=" * 70)
		
		result = sequential_workflow(scenario["data"])
		
		print()
		print("SOLAR ANALYSIS:")
		print(json.dumps(result["solar_analysis"], indent=2))
		print()
		print("CME ANALYSIS:")
		print(json.dumps(result["cme_analysis"], indent=2))
		print()
		print("RISK ANALYSIS:")
		risk = result["risk_analysis"]
		print(f"  Satellite Risk: {risk['satellite_risk']:.1%}")
		print(f"  Infrastructure Risk: {risk['infrastructure_risk']:.1%}")
		print(f"  Affected Systems: {', '.join(risk['affected_systems'])}")
		print()
		print("FINAL ASSESSMENT:")
		print(f"  Risk Level: {result['final_risk_level']}")
		print(f"  Probability: {result['final_probability']:.1%}")
		print(f"  Summary: {result['executive_summary']}")
		print()
		print("RECOMMENDATIONS:")
		for rec in result["alert_message"]["recommendations"]:
			print(f"  • {rec}")
		print()


if __name__ == "__main__":
	test_scenarios()
