"""Test script for LangGraph multi-agent workflow."""

from langgraph_workflow import run_workflow
import json


def test_workflow():
	"""Test the workflow with various scenarios."""
	
	# Test case 1: Moderate solar event
	print("=" * 60)
	print("TEST 1: Moderate Solar Event with Earth-directed CME")
	print("=" * 60)
	
	input_data = {
		"solar_flare_class": "M5.6",
		"xray_flux": 1.2e-5,
		"sunspot_count": 150,
		"cme_speed": 1500,
		"cme_direction": "yes",
	}
	
	result = run_workflow(input_data)
	
	print("\nSolar Analysis:")
	print(json.dumps(result["solar_analysis"], indent=2))
	print("\nCME Analysis:")
	print(json.dumps(result["cme_analysis"], indent=2))
	print("\nRisk Analysis:")
	print(json.dumps(result["risk_analysis"], indent=2))
	print("\n" + "=" * 60)
	print("FINAL ASSESSMENT:")
	print("=" * 60)
	print(f"Risk Level: {result['final_risk_level']}")
	print(f"Probability: {result['final_probability']:.1%}")
	print(f"Summary: {result['executive_summary']}")
	print(f"Recommendations: {result['alert_message']['recommendations']}")
	
	# Test case 2: Critical solar event
	print("\n" + "=" * 60)
	print("TEST 2: Critical Solar Event (X-class)")
	print("=" * 60)
	
	input_data = {
		"solar_flare_class": "X2.4",
		"xray_flux": 2.4e-4,
		"sunspot_count": 280,
		"cme_speed": 3200,
		"cme_direction": "yes",
	}
	
	result = run_workflow(input_data)
	
	print("\nSolar Analysis:")
	print(json.dumps(result["solar_analysis"], indent=2))
	print("\nCME Analysis:")
	print(json.dumps(result["cme_analysis"], indent=2))
	print("\nRisk Analysis:")
	print(json.dumps(result["risk_analysis"], indent=2))
	print("\n" + "=" * 60)
	print("FINAL ASSESSMENT:")
	print("=" * 60)
	print(f"Risk Level: {result['final_risk_level']}")
	print(f"Probability: {result['final_probability']:.1%}")
	print(f"Summary: {result['executive_summary']}")
	print(f"Recommendations: {result['alert_message']['recommendations']}")
	
	# Test case 3: Low activity
	print("\n" + "=" * 60)
	print("TEST 3: Low Solar Activity")
	print("=" * 60)
	
	input_data = {
		"solar_flare_class": "A1.0",
		"xray_flux": 1e-8,
		"sunspot_count": 20,
		"cme_speed": 100,
		"cme_direction": "no",
	}
	
	result = run_workflow(input_data)
	
	print("\n" + "=" * 60)
	print("FINAL ASSESSMENT:")
	print("=" * 60)
	print(f"Risk Level: {result['final_risk_level']}")
	print(f"Probability: {result['final_probability']:.1%}")
	print(f"Summary: {result['executive_summary']}")


if __name__ == "__main__":
	test_workflow()
