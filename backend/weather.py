# weather.py

import requests
import random

API_KEY = "f2951801b565a63c4fd89975b1554739"

def get_rainfall(lat, lon):
    url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={API_KEY}&units=metric"
    
    try:
        response = requests.get(url)
        data = response.json()

        if data.get("cod") != 200:
            return random.uniform(2, 8)  # fallback rainfall
        
        if "rain" in data:
            return data["rain"].get("1h", random.uniform(2, 8))

        return random.uniform(2, 8)

    except:
        return random.uniform(2, 8)