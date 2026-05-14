"""Test the workflow endpoint."""

import httpx
import json
import sys

# Test the workflow endpoint
try:
	client = httpx.Client(base_url='http://localhost:8000', timeout=5.0)
	
	test_cases = [
		{
			'name': 'Low Activity',
			'data': {
				'solar_flare_class': 'A1.0',
				'xray_flux': 1e-8,
				'sunspot_count': 20,
				'cme_speed': 100,
				'cme_direction': 'no',
			}
		},
		{
			'name': 'Moderate Activity',
			'data': {
				'solar_flare_class': 'M5.6',
				'xray_flux': 1.2e-5,
				'sunspot_count': 150,
				'cme_speed': 1500,
				'cme_direction': 'yes',
			}
		},
		{
			'name': 'Critical Event',
			'data': {
				'solar_flare_class': 'X2.4',
				'xray_flux': 2.4e-4,
				'sunspot_count': 280,
				'cme_speed': 3200,
				'cme_direction': 'yes',
			}
		},
	]
	
	print("Testing /workflow/space-weather endpoint")
	print("=" * 70)
	
	for test_case in test_cases:
		print()
		print(f"Test: {test_case['name']}")
		print("-" * 70)
		
		try:
			response = client.post('/workflow/space-weather', json=test_case['data'])
			if response.status_code == 200:
				result = response.json()
				print(f"✓ Risk Level: {result['final_risk_level']}")
				print(f"  Probability: {result['final_probability']:.1%}")
				print(f"  Summary: {result['executive_summary']}")
			else:
				print(f"✗ Error {response.status_code}: {response.text[:100]}")
		except Exception as e:
			print(f"✗ Request failed: {str(e)[:100]}")
	
	print()
	print("=" * 70)
	print("Endpoint test complete")
	
except Exception as e:
	print(f"Failed to connect to backend at localhost:8000")
	print(f"Error: {str(e)}")
	sys.exit(1)
