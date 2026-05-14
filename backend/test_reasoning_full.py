"""Comprehensive test of reasoning system."""

import httpx
import json

client = httpx.Client(base_url='http://localhost:8000', timeout=10.0)

test_scenarios = [
    ('Low Activity', 0.2, 0.15, 0.1),
    ('High Activity', 0.8, 0.85, 0.9),
]

for name, flare, geo, cme in test_scenarios:
	test_data = {
		'flare_intensity': flare,
		'geomagnetic_risk': geo,
		'cme_probability': cme,
	}
	
	print('=' * 80)
	print('SCENARIO:', name)
	print('=' * 80)
	
	try:
		response = client.post('/reasoning/analyze', json=test_data)
		if response.status_code == 200:
			result = response.json()
			
			# Danger Assessment
			danger = result['danger_assessment']
			print('\nDANGER ASSESSMENT')
			print('-' * 80)
			print(f"  Risk Level: {danger['danger_level']}")
			print(f"  Score: {danger['combined_danger_score']*100:.1f}%")
			print('  Reasons:')
			for reason in danger['danger_reasons'][:2]:
				print(f'    • {reason[:75]}...')
			
			# Satellite Impact
			satellites = result['satellite_impact']
			print('\nSATELLITE IMPACT')
			print('-' * 80)
			print(f"  Risk Score: {satellites['satellite_risk_score']*100:.1f}%")
			print(f"  Satellites at Risk: {satellites['total_satellites_at_risk']}")
			if satellites['vulnerable_systems'].get('direct_hits'):
				systems = ', '.join(satellites['vulnerable_systems']['direct_hits'][:2])
				print(f'  Vulnerable: {systems}')
			
			# Communication Risk
			comms = result['communication_risk']
			print('\nCOMMUNICATION RISK')
			print('-' * 80)
			print(f"  Risk Score: {comms['communication_risk_score']*100:.1f}%")
			print(f"  Outage Duration: {comms['estimated_outage_duration_hours']:.1f} hours")
			print(f"  Outage Probability: {comms['outage_probability']*100:.0f}%")
			
			# Actions
			actions = result['recommended_actions']
			print('\nRECOMMENDED ACTIONS')
			print('-' * 80)
			print(f"  Category: {actions['risk_category']}")
			print(f"  Immediate Actions: {len(actions['immediate_actions'])}")
			if actions['immediate_actions']:
				print(f'  First: {actions["immediate_actions"][0][:60]}...')
		else:
			print('Error:', response.status_code)
	except Exception as e:
		print('Error:', str(e))
	
	print()
