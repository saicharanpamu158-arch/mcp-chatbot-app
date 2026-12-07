
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Weather Server")


@mcp.tool()
def get_weather(city: str) -> str:
    """Get sample weather information for a city."""
    weather_data = {
        "hyderabad": "Sunny, 28°C",
        "bangalore": "Cloudy, 24°C",
        "chennai": "Hot, 32°C",
        "delhi": "Rainy, 22°C",
        "pune": "Hot, 30°C",
    }

    return weather_data.get(
        city.lower(),
        "Weather information not available"
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
