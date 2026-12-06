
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

    # Step 1: Get city coordinates
    url = (
        f"https://geocoding-api.open-meteo.com/v1/search"
        f"?name={city}&count=1"
    )

    location = requests.get(url).json()

    if "results" not in location:
        return "City not found"

    latitude = location["results"][0]["latitude"]
    longitude = location["results"][0]["longitude"]

    # Step 2: Get current temperature
    url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={latitude}&longitude={longitude}"
        f"&current=temperature_2m"
    )

    weather = requests.get(url).json()

    temperature = weather["current"]["temperature_2m"]

    return f"Current temperature in {city}: {temperature}°C"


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
