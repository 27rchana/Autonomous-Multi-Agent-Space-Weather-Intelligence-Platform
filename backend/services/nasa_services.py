import requests

NASA_API = "eboynQfnBksVvhazyLYWiWjIR1LCflh0tQ3USeD4"

def get_solar_flares():

    url = "https://api.nasa.gov/DONKI/FLR"

    params = {
        "startDate": "2025-05-01",
        "api_key": NASA_API
    }

    response = requests.get(url, params=params)

    return response.json()