"""FastAPI routes for satellite safety decision engine."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Dict, Any
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from satellite_safety.decision_engine import SatelliteSafetyEngine

router = APIRouter(prefix="/satellite-safety", tags=["satellite_safety"])


class SatelliteSafetyInput(BaseModel):
    """Input model for satellite safety analysis."""

    flare_intensity: float = Field(
        ..., ge=0, le=1, description="Solar flare intensity (0-1 scale)"
    )
    radiation_risk: float = Field(
        ..., ge=0, le=1, description="Radiation risk level (0-1 scale)"
    )
    geomagnetic_probability: float = Field(
        ..., ge=0, le=1, description="Geomagnetic storm probability (0-1 scale)"
    )


class SatelliteSafetyResponse(BaseModel):
    """Response model for satellite safety analysis."""

    overall_threat_level: float
    emergency_level: str
    emergency_color: str
    summary: list
    inputs: dict
    activity_reduction: dict
    communication_rerouting: dict
    backup_system_activation: dict
    safe_operating_windows: dict


@router.post("/analyze", response_model=SatelliteSafetyResponse)
async def analyze_satellite_safety(request: SatelliteSafetyInput) -> Dict[str, Any]:
    """
    Generate comprehensive satellite safety decisions based on space weather threats.

    Takes solar flare intensity, radiation risk, and geomagnetic probability
    to autonomously recommend activity reduction, communication rerouting,
    backup system activation, and safe operating windows.
    """
    try:
        result = SatelliteSafetyEngine.analyze_and_decide(
            flare_intensity=request.flare_intensity,
            radiation_risk=request.radiation_risk,
            geomagnetic_probability=request.geomagnetic_probability,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.post("/activity-reduction")
async def get_activity_reduction(request: SatelliteSafetyInput) -> Dict[str, Any]:
    """
    Get satellite activity reduction recommendations.
    """
    try:
        from satellite_safety.decision_engine import ActivityReduction

        result = ActivityReduction.generate(
            flare_intensity=request.flare_intensity,
            radiation_risk=request.radiation_risk,
            geomagnetic_probability=request.geomagnetic_probability,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.post("/communication-rerouting")
async def get_communication_rerouting(request: SatelliteSafetyInput) -> Dict[str, Any]:
    """
    Get communication rerouting recommendations.
    """
    try:
        from satellite_safety.decision_engine import CommunicationRerouting

        result = CommunicationRerouting.generate(
            flare_intensity=request.flare_intensity,
            radiation_risk=request.radiation_risk,
            geomagnetic_probability=request.geomagnetic_probability,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.post("/backup-activation")
async def get_backup_activation(request: SatelliteSafetyInput) -> Dict[str, Any]:
    """
    Get backup system activation recommendations.
    """
    try:
        from satellite_safety.decision_engine import BackupSystemActivation

        result = BackupSystemActivation.generate(
            flare_intensity=request.flare_intensity,
            radiation_risk=request.radiation_risk,
            geomagnetic_probability=request.geomagnetic_probability,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.post("/safe-windows")
async def get_safe_operating_windows(request: SatelliteSafetyInput) -> Dict[str, Any]:
    """
    Get safe operating windows and activity schedule.
    """
    try:
        from satellite_safety.decision_engine import SafeOperatingWindows

        result = SafeOperatingWindows.generate(
            flare_intensity=request.flare_intensity,
            radiation_risk=request.radiation_risk,
            geomagnetic_probability=request.geomagnetic_probability,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.get("/status")
async def get_status() -> Dict[str, Any]:
    """
    Get satellite safety decision engine status and capabilities.
    """
    return {
        "status": "operational",
        "module": "Autonomous Satellite Safety Decision Engine",
        "capabilities": [
            "Activity Reduction Strategy",
            "Communication Rerouting",
            "Backup System Activation",
            "Safe Operating Windows",
            "Comprehensive Threat Assessment",
        ],
        "inputs": ["flare_intensity (0-1)", "radiation_risk (0-1)", "geomagnetic_probability (0-1)"],
        "threat_levels": ["NORMAL", "CAUTION", "WARNING", "ALERT", "CRITICAL"],
    }
