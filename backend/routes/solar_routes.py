from fastapi import APIRouter
from ..services.nasa_services import get_solar_flares

router = APIRouter()

@router.get("/solar-flares")
def solar_flares():

    return get_solar_flares()