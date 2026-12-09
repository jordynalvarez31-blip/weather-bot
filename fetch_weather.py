import requests
import json
from datetime import datetime, timezone

# National Weather Service Active Alerts API (Free, no API key needed)
# Filter for severe weather events (Tornado, Severe Thunderstorm, Flash Flood)
URL = "https://api.weather.gov/alerts/active?status=actual&message_type=alert&event=Tornado%20Warning,Severe%20Thunderstorm%20Warning,Flash%20Flood%20Warning,Tornado%20Watch"

# NWS requires a custom User-Agent header
HEADERS = {
    "User-Agent": "(MyWeatherBotApp, contact@example.com)",
    "Accept": "application/geo+json"
}

def fetch_alerts():
    try:
        response = requests.get(URL, headers=HEADERS, timeout=15)
        response.raise_for_status()
        data = response.json()
        
        alerts = []
        for feature in data.get("features", []):
            props = feature.get("properties", {})
            alerts.append({
                "id": props.get("id"),
                "event": props.get("event"),
                "area": props.get("areaDesc"),
                "headline": props.get("headline"),
                "severity": props.get("severity"),
                "sent": props.get("sent"),
                "expires": props.get("expires")
            })
            
        output = {
            "last_updated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
            "count": len(alerts),
            "alerts": alerts[:25] # Keep the 25 most recent alerts
        }
        
        with open("alerts.json", "w") as f:
            json.dump(output, f, indent=2)
            
        print(f"Successfully saved {len(alerts)} alerts.")
        
    except Exception as e:
        print(f"Error fetching weather data: {e}")

if __name__ == "__main__":
    fetch_alerts()
  
