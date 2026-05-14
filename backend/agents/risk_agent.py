# agents/risk_agent.py

from datetime import datetime


def analyze_risk(kp_index):
    """
    Analyze geomagnetic storm risk using NOAA Kp index.

    Parameters:
        kp_index (float): Current planetary K-index value

    Returns:
        dict: Risk analysis result
    """

    risk_level = "LOW"
    description = "Space weather conditions are stable."
    satellite_impact = "No major satellite impact expected."
    gps_impact = "GPS systems operating normally."
    radio_impact = "Radio communications stable."
    recommendation = "No action required."

    # Risk classification
    if kp_index >= 8:
        risk_level = "EXTREME"

        description = (
            "Severe geomagnetic storm detected."
        )

        satellite_impact = (
            "High probability of satellite communication disruptions."
        )

        gps_impact = (
            "Major GPS inaccuracies possible."
        )

        radio_impact = (
            "HF radio blackout likely."
        )

        recommendation = (
            "Activate emergency satellite protection protocols."
        )

    elif kp_index >= 6:
        risk_level = "HIGH"

        description = (
            "Strong geomagnetic storm activity detected."
        )

        satellite_impact = (
            "Moderate satellite communication disruptions possible."
        )

        gps_impact = (
            "GPS signal degradation possible."
        )

        radio_impact = (
            "Temporary radio communication disturbances expected."
        )

        recommendation = (
            "Monitor satellite systems closely."
        )

    elif kp_index >= 4:
        risk_level = "MEDIUM"

        description = (
            "Elevated geomagnetic activity detected."
        )

        satellite_impact = (
            "Minor satellite disturbances possible."
        )

        gps_impact = (
            "Small GPS fluctuations may occur."
        )

        radio_impact = (
            "Minor radio interference possible."
        )

        recommendation = (
            "Continue monitoring conditions."
        )

    result = {
        "timestamp": datetime.utcnow().isoformat(),

        "kp_index": kp_index,

        "risk_level": risk_level,

        "description": description,

        "satellite_impact": satellite_impact,

        "gps_impact": gps_impact,

        "radio_impact": radio_impact,

        "recommendation": recommendation
    }

    return result