from fastapi import APIRouter
from ..services.noaa_services import get_geomagnetic_data
from ..agents.risk_agent import analyze_risk

router = APIRouter()

@router.get("/space-analysis")
def space_analysis():

    data = get_geomagnetic_data()

    latest = float(data[-1]["kp_index"])

    risk = analyze_risk(latest)

    return {
        "kp_index": latest,
        "risk_level": risk
    }