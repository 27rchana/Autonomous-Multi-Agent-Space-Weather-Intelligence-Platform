"""Test the autonomous satellite safety decision engine."""

import httpx
import json

client = httpx.Client(base_url='http://localhost:8000', timeout=10.0)

# Test scenarios with different threat levels
test_scenarios = [
    {
        'name': 'Low Threat - Normal Operations',
        'flare_intensity': 0.15,
        'radiation_risk': 0.10,
        'geomagnetic_probability': 0.10,
    },
    {
        'name': 'Moderate Threat - Caution Level',
        'flare_intensity': 0.35,
        'radiation_risk': 0.40,
        'geomagnetic_probability': 0.30,
    },
    {
        'name': 'High Threat - Warning Level',
        'flare_intensity': 0.60,
        'radiation_risk': 0.65,
        'geomagnetic_probability': 0.55,
    },
    {
        'name': 'Critical Threat - Emergency Mode',
        'flare_intensity': 0.85,
        'radiation_risk': 0.90,
        'geomagnetic_probability': 0.80,
    },
]

for scenario in test_scenarios:
    test_data = {
        'flare_intensity': scenario['flare_intensity'],
        'radiation_risk': scenario['radiation_risk'],
        'geomagnetic_probability': scenario['geomagnetic_probability'],
    }
    
    print('=' * 90)
    print(f"SCENARIO: {scenario['name']}")
    print('=' * 90)
    
    try:
        response = client.post('/satellite-safety/analyze', json=test_data)
        if response.status_code == 200:
            result = response.json()
            
            # Overall Status
            print(f"\nOVERALL THREAT ASSESSMENT")
            print('-' * 90)
            print(f"  Threat Level: {result['overall_threat_level']*100:.1f}%")
            print(f"  Emergency Level: {result['emergency_level']}")
            print(f"  Status: {result['summary'][0]}")
            
            # Activity Reduction
            activity = result['activity_reduction']
            print(f"\nACTIVITY REDUCTION STRATEGY")
            print('-' * 90)
            print(f"  Reduction Level: {activity['reduction_level']}")
            print(f"  Reduction Percentage: {activity['reduction_percentage']}%")
            print(f"  Duration: {activity['estimated_duration_hours']} hours")
            if activity['reduction_strategies']:
                print(f"  Strategies ({len(activity['reduction_strategies'])} total):")
                for i, strat in enumerate(activity['reduction_strategies'][:2], 1):
                    print(f"    {i}. {strat}")
            
            # Communication Rerouting
            comm = result['communication_rerouting']
            print(f"\nCOMMUNICATION REROUTING")
            print('-' * 90)
            print(f"  Reroute Level: {comm['reroute_level']}")
            print(f"  Communication Risk: {comm['communication_risk']*100:.1f}%")
            if comm['affected_frequency_bands']:
                print(f"  Affected Bands: {', '.join(comm['affected_frequency_bands'][:2])}")
            if comm['rerouting_strategies']:
                print(f"  Strategies ({len(comm['rerouting_strategies'])} total):")
                for i, strat in enumerate(comm['rerouting_strategies'][:2], 1):
                    print(f"    {i}. {strat}")
            
            # Backup Activation
            backup = result['backup_system_activation']
            print(f"\nBACKUP SYSTEM ACTIVATION")
            print('-' * 90)
            print(f"  Activation Level: {backup['activation_level']}")
            print(f"  Status: {backup['activation_time']}")
            print(f"  Total Activation Time: {backup['total_activation_time_sec']} seconds")
            if backup['systems_to_activate']:
                print(f"  Systems to Activate: {', '.join(backup['systems_to_activate'][:3])}")
            
            # Safe Operating Windows
            windows = result['safe_operating_windows']
            print(f"\nSAFE OPERATING WINDOWS")
            print('-' * 90)
            print(f"  Threat Duration: {windows['estimated_threat_duration_hours']} hours")
            print(f"  Recovery Time: {windows['estimated_recovery_time_hours']} hours")
            print(f"  Total Impact: {windows['total_impact_window_hours']} hours")
            print(f"  Activity Schedule ({len(windows['activity_schedule'])} periods):")
            for period in windows['activity_schedule'][:2]:
                print(f"    • {period['period']}: {period['threat_level']} threat, {period['allowed_data_rate']} data rate")
        else:
            print(f"Error: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f'Error: {str(e)}')
    
    print()

# Test individual endpoints
print("=" * 90)
print("TESTING INDIVIDUAL ENDPOINTS")
print("=" * 90)

test_data = {
    'flare_intensity': 0.6,
    'radiation_risk': 0.65,
    'geomagnetic_probability': 0.55,
}

endpoints = [
    ('/satellite-safety/activity-reduction', 'Activity Reduction'),
    ('/satellite-safety/communication-rerouting', 'Communication Rerouting'),
    ('/satellite-safety/backup-activation', 'Backup Activation'),
    ('/satellite-safety/safe-windows', 'Safe Operating Windows'),
]

for endpoint, name in endpoints:
    try:
        response = client.post(endpoint, json=test_data)
        if response.status_code == 200:
            print(f"✓ {name}: SUCCESS")
        else:
            print(f"✗ {name}: FAILED ({response.status_code})")
    except Exception as e:
        print(f"✗ {name}: ERROR - {str(e)}")

# Test status endpoint
try:
    response = client.get('/satellite-safety/status')
    if response.status_code == 200:
        status = response.json()
        print(f"\n✓ Status Endpoint: {status['status']}")
        print(f"  Capabilities: {len(status['capabilities'])} available")
except Exception as e:
    print(f"✗ Status Endpoint: ERROR - {str(e)}")

print("\n" + "=" * 90)
print("TEST COMPLETE")
print("=" * 90)
