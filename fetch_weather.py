import requests
import json
from datetime import datetime, timezone

HEADERS = {
    "User-Agent": "(AllInOneWeatherBot/5.0, contact@example.com)",
    "Accept": "application/geo+json"
}

# 20 major US regional hubs across every weather corridor
CITIES = [
    {"name": "Dallas, Texas", "lat": 32.7767, "lon": -96.7970, "region": "Southern Plains"},
    {"name": "Oklahoma City, Oklahoma", "lat": 35.4676, "lon": -97.5164, "region": "Tornado Alley"},
    {"name": "Kansas City, Missouri", "lat": 39.0997, "lon": -94.5786, "region": "Central Plains"},
    {"name": "Omaha, Nebraska", "lat": 41.2565, "lon": -95.9345, "region": "Northern Plains"},
    {"name": "Chicago, Illinois", "lat": 41.8781, "lon": -87.6298, "region": "Midwest"},
    {"name": "Indianapolis, Indiana", "lat": 39.7684, "lon": -86.1581, "region": "Ohio Valley"},
    {"name": "Columbus, Ohio", "lat": 39.9612, "lon": -82.9988, "region": "Ohio Valley"},
    {"name": "Nashville, Tennessee", "lat": 36.1627, "lon": -86.7816, "region": "Tennessee Valley"},
    {"name": "Memphis, Tennessee", "lat": 35.1495, "lon": -90.0490, "region": "Mid-South"},
    {"name": "Birmingham, Alabama", "lat": 33.5186, "lon": -86.8104, "region": "Dixie Alley"},
    {"name": "Atlanta, Georgia", "lat": 33.7490, "lon": -84.3880, "region": "Southeast"},
    {"name": "Charlotte, North Carolina", "lat": 35.2271, "lon": -80.8431, "region": "Carolinas"},
    {"name": "Miami, Florida", "lat": 25.7617, "lon": -80.1918, "region": "Florida Peninsula"},
    {"name": "New Orleans, Louisiana", "lat": 29.9511, "lon": -90.0715, "region": "Gulf Coast"},
    {"name": "Houston, Texas", "lat": 29.7604, "lon": -95.3698, "region": "Texas Coast"},
    {"name": "Denver, Colorado", "lat": 39.7392, "lon": -104.9903, "region": "Front Range"},
    {"name": "Minneapolis, Minnesota", "lat": 44.9778, "lon": -93.2650, "region": "Upper Midwest"},
    {"name": "New York, New York", "lat": 40.7128, "lon": -74.0060, "region": "Northeast"},
    {"name": "Phoenix, Arizona", "lat": 33.4484, "lon": -112.0740, "region": "Southwest"},
    {"name": "Seattle, Washington", "lat": 47.6062, "lon": -122.3321, "region": "Pacific Northwest"}
]

def get_city_forecasts():
    forecasts = []
    for city in CITIES:
        try:
            point_res = requests.get(
                f"https://api.weather.gov/points/{city['lat']},{city['lon']}",
                headers=HEADERS, timeout=10
            ).json()
            props = point_res.get("properties", {})
            forecast_url = props.get("forecast")
            if not forecast_url:
                continue

            fc_res = requests.get(forecast_url, headers=HEADERS, timeout=10).json()
            periods = fc_res.get("properties", {}).get("periods", [])
            if not periods:
                continue

            current = periods[0]
            next_period = periods[1] if len(periods) > 1 else current

            forecasts.append({
                "city": city["name"],
                "region": city["region"],
                "lat": city["lat"],
                "lon": city["lon"],
                "period": current.get("name", "Today"),
                "temp": f"{current.get('temperature', '--')}°{current.get('temperatureUnit', 'F')}",
                "wind": f"{current.get('windSpeed', '')} {current.get('windDirection', '')}".strip(),
                "short": current.get("shortForecast", ""),
                "detail": current.get("detailedForecast", ""),
                "next_period": next_period.get("name", "Tonight"),
                "next_temp": f"{next_period.get('temperature', '--')}°{next_period.get('temperatureUnit', 'F')}",
                "next_short": next_period.get("shortForecast", "")
            })
        except Exception as e:
            print(f"Skipping {city['name']}: {e}")
    return forecasts

def get_geojson(url):
    try:
        res = requests.get(url, timeout=12)
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        print(f"GeoJSON fetch error ({url}): {e}")
    return {"type": "FeatureCollection", "features": []}

def main():
    output = {
        "last_updated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "forecasts": get_city_forecasts(),
        "spc_day1_cat": get_geojson("https://www.spc.noaa.gov/products/outlook/day1otlk_cat.nolyr.geojson"),
        "spc_day1_torn": get_geojson("https://www.spc.noaa.gov/products/outlook/day1otlk_torn.nolyr.geojson"),
        "spc_day1_hail": get_geojson("https://www.spc.noaa.gov/products/outlook/day1otlk_hail.nolyr.geojson"),
        "spc_day1_wind": get_geojson("https://www.spc.noaa.gov/products/outlook/day1otlk_wind.nolyr.geojson"),
        "spc_day2_cat": get_geojson("https://www.spc.noaa.gov/products/outlook/day2otlk_cat.nolyr.geojson")
    }
    with open("broadcast_data.json", "w", encoding="utf-8") as f:
        json.dump(output, f)
    print(f"Saved broadcast_data.json with {len(output['forecasts'])} city forecasts.")

if __name__ == "__main__":
    main()