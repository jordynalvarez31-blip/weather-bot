import requests
import json
from datetime import datetime, timezone

HEADERS = {
    "User-Agent": "(YallStyleWeatherBot/3.0, contact@example.com)",
    "Accept": "application/geo+json"
}

# Major US regional hubs for automated 24/7 forecast briefings
CITIES = [
    {"name": "Dallas, Texas", "lat": 32.7767, "lon": -96.7970},
    {"name": "Oklahoma City, Oklahoma", "lat": 35.4676, "lon": -97.5164},
    {"name": "Kansas City, Missouri", "lat": 39.0997, "lon": -94.5786},
    {"name": "Chicago, Illinois", "lat": 41.8781, "lon": -87.6298},
    {"name": "Nashville, Tennessee", "lat": 36.1627, "lon": -86.7816},
    {"name": "Atlanta, Georgia", "lat": 33.7490, "lon": -84.3880},
    {"name": "Denver, Colorado", "lat": 39.7392, "lon": -104.9903},
    {"name": "Miami, Florida", "lat": 25.7617, "lon": -80.1918}
]

def get_city_forecasts():
    forecasts = []
    for city in CITIES:
        try:
            # Step 1: Get forecast grid URL for coordinates
            point_res = requests.get(
                f"https://api.weather.gov/points/{city['lat']},{city['lon']}",
                headers=HEADERS, timeout=10
            ).json()
            forecast_url = point_res["properties"]["forecast"]
            
            # Step 2: Get the current period forecast
            fc_res = requests.get(forecast_url, headers=HEADERS, timeout=10).json()
            current_period = fc_res["properties"]["periods"][0]
            
            forecasts.append({
                "city": city["name"],
                "period": current_period["name"],
                "temp": f"{current_period['temperature']}°{current_period['temperatureUnit']}",
                "short": current_period["shortForecast"],
                "detail": current_period["detailedForecast"]
            })
        except Exception as e:
            print(f"Skipping {city['name']}: {e}")
    return forecasts

def get_spc_outlook():
    # Official NOAA/SPC Day 1 Categorical Convective Outlook GeoJSON
    url = "https://www.spc.noaa.gov/products/outlook/day1otlk_cat.nolyr.geojson"
    try:
        res = requests.get(url, timeout=12)
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print(f"SPC Outlook error: {e}")
    return {"type": "FeatureCollection", "features": []}

def main():
    output = {
        "last_updated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "forecasts": get_city_forecasts(),
        "spc_outlook": get_spc_outlook()
    }
    with open("broadcast_data.json", "w") as f:
        json.dump(output, f)
    print("Successfully built broadcast_data.json")

if __name__ == "__main__":
    main()
    
