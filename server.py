
import requests
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Weather Server")


# OLD IMPLEMENTATION - HARDCODED WEATHER
# Keeping this code as comments for reference

# @mcp.tool()
# def get_weather(city: str) -> str:
#     weather_data = {
#         "hyderabad": "Sunny, 28°C",
#         "bangalore": "Cloudy, 24°C",
#         "chennai": "Hot, 32°C",
#     }
#     return weather_data.get(city.lower(), "Weather information not available")


# NEW IMPLEMENTATION - LIVE TEMPERATURE

@mcp.tool()
def get_weather(city: str) -> str:
    """Get current temperature for any city."""

    try:
        # Step 1: Get city coordinates
        location_url = "https://geocoding-api.open-meteo.com/v1/search"

        location_response = requests.get(
            location_url,
            params={"name": city, "count": 1},
            timeout=20
        )

        location_response.raise_for_status()
        location = location_response.json()

        if not location.get("results"):
            return f"City not found: {city}"

        latitude = location["results"][0]["latitude"]
        longitude = location["results"][0]["longitude"]

        # Step 2: Get current temperature
        weather_url = "https://api.open-meteo.com/v1/forecast"

        weather_response = requests.get(
            weather_url,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": "temperature_2m"
            },
            timeout=20
        )

        weather_response.raise_for_status()
        weather = weather_response.json()

        # Step 3: Validate API response
        if "current" not in weather:
            return f"Weather API response error: {weather}"

        temperature = weather["current"].get("temperature_2m")

        if temperature is None:
            return "Current temperature is unavailable."

        return f"Current temperature in {city}: {temperature}°C"

    except requests.RequestException as error:
        return f"Weather API connection error: {error}"

    except (ValueError, KeyError, TypeError) as error:
        return f"Weather data processing error: {error}"


# EXISTING TOOL - CAPITAL INFORMATION
# No changes to this function

@mcp.tool()
def get_capital(country: str) -> str:
    """Get the capital of a country."""

    capitals = {
        "india": "New Delhi",
        "usa": "Washington DC",
        "uk": "London",
    }

    return capitals.get(country.lower(), "Capital not found")


# START MCP SERVER
# Required for FastAPI to connect using stdio

if __name__ == "__main__":
    mcp.run(transport="stdio")
