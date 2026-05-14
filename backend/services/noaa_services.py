import requests

def get_geomagnetic_data():

    url = "https://services.swpc.noaa.gov/json/planetary_k_index_1m.json"

    response = requests.get(url)

    return response.json()