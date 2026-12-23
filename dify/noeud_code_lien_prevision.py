# Dify "Code" node "lien prévision" (forecast link): between the two requests to api.weather.gov (US weather service).
# The first request (/points/<lat>,<lon>) returns the address of the 7-day forecast for the airport's area;
# this node reads it so that the second request fetches it.
# Input: points (body of the answer from https://api.weather.gov/points/<lat>,<lon>).
# Output: url (address of the 7-day forecast, or an empty address if the answer is unreadable).
import json

PREFIXE = "https://api.weather.gov/"


def main(points: str) -> dict:
    try:
        url = json.loads(points)["properties"]["forecast"]
    except (TypeError, ValueError, KeyError):
        return {"url": ""}
    # we only follow addresses of the weather service itself
    return {"url": url if isinstance(url, str) and url.startswith(PREFIXE) else ""}
