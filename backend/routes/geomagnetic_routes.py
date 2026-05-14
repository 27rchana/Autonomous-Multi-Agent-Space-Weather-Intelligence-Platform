from fastapi import APIRouter
from ..services.noaa_services import get_geomagnetic_data

router = APIRouter()

@router.get("/geomagnetic-storms")
def geomagnetic_storms():

    return get_geomagnetic_data()