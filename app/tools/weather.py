# Weather Tool with openweather api
import requests
import os

def get_weather(location):
    try:
        api_key = os.getenv("OPENWEATHER_API_KEY")

        if not api_key:
            return "Weather API key not found."

        url = "https://api.openweathermap.org/data/2.5/weather"

        params = {
            "q": location,
            "appid": api_key,
            "units": "imperial"  
        }

        response = requests.get(url, params=params)
        data = response.json()

        if response.status_code != 200:
            return f"Weather error: {data.get('message', 'unknown error')}"

        temp = data["main"]["temp"]
        description = data["weather"][0]["description"]

        return f"The current weather in {location.title()} is {temp}°F, {description}."

    except Exception as e:
        return f"Weather tool error: {str(e)}"