"""Test the AI reasoning system."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from reasoning.reasoning_engine import ReasoningEngine
import json


def test_reasoning_system():
	"""Test reasoning engine with different event scenarios."""
	
	test_cases = [
		{
			"name": "Minor Flare",
			"flare_intensity": 0.2,
			"geomagnetic_risk": 0.15,
			"cme_probability": 0.1,
		},
		{
			"name": "Moderate Event",
			"flare_intensity": 0.5,
			"geomagnetic_risk": 0.6,
			"cme_probability": 0.4,
		},
		{
			"name": "Severe Event",
			"flare_intensity": 0.8,
			"geomagnetic_risk": 0.85,
			"cme_probability": 0.9,
		},
	]
	
	for test_case in test_cases:
		print("=" * 80)
		print(f"TEST: {test_case['name']}")
		print("=" * 80)
		
		analysis = ReasoningEngine.analyze_event(
			flare_intensity=test_case["flare_intensity"],
			geomagnetic_risk=test_case["geomagnetic_risk"],
			cme_probability=test_case["cme_probability"],
		)
		
		print("\nDANGER ASSESSMENT")
		print("-" * 80)
		danger = analysis["danger_assessment"]
		print(f"  Risk Level: {danger['danger_level']}")
		print(f"  Combined Score: {danger['combined_danger_score']:.1%}")
		print("  Why It's Dangerous:")
		for reason in danger["danger_reasons"]:
			print(f"    • {reason}")
		
		print("\nSATELLITE IMPACT")
		print("-" * 80)
		satellites = analysis["satellite_impact"]
		print(f"  Risk Score: {satellites['satellite_risk_score']:.1%}")
		print(f"  Satellites at Risk: ~{satellites['total_satellites_at_risk']:,}")
		print("  Impact Mechanisms:")
		for mechanism in satellites["impact_mechanisms"]:
			print(f"    • {mechanism}")
		print("  Affected Satellite Types:")
		for sat_type in satellites["affected_satellite_types"]:
			print(f"    • {sat_type}")
		print("  Vulnerable Systems:")
		vuln = satellites["vulnerable_systems"]
		if vuln.get("direct_hits"):
			print(f"    Direct Hits: {', '.join(vuln['direct_hits'])}")
		if vuln.get("indirect_effects"):
			print(f"    Indirect Effects: {', '.join(vuln['indirect_effects'])}")
		if vuln.get("degraded_performance"):
			print(f"    Degraded Performance: {', '.join(vuln['degraded_performance'])}")
		
		print("\nCOMMUNICATION RISK")
		print("-" * 80)
		comms = analysis["communication_risk"]
		print(f"  Risk Score: {comms['communication_risk_score']:.1%}")
		print(f"  Outage Probability: {comms['outage_probability']:.0%}")
		print(f"  Estimated Outage Duration: {comms['estimated_outage_duration_hours']:.1f} hours")
		print(f"  Recovery Time: {comms['recovery_time_hours']:.1f} hours")
		print("  Primary Risks:")
		for risk in comms["primary_risks"]:
			print(f"    • {risk}")
		print("  Affected Systems:")
		for system in comms["affected_communication_systems"]:
			print(f"    • {system}")
		
		print("\nRECOMMENDED ACTIONS")
		print("-" * 80)
		actions = analysis["recommended_actions"]
		print(f"  Category: {actions['risk_category']}")
		print(f"  Estimated Resolution: {actions['estimated_resolution_hours']:.1f} hours")
		print("  Immediate Actions:")
		for action in actions["immediate_actions"]:
			print(f"    • {action}")
		if actions["contingency_plans"]:
			print("  Contingency Plans:")
			for plan in actions["contingency_plans"]:
				print(f"    • {plan}")
		print("  Monitoring Suggestions:")
		for suggestion in actions["monitoring_suggestions"]:
			print(f"    • {suggestion}")
		
		print()


if __name__ == "__main__":
	test_reasoning_system()
