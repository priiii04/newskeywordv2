import requests

BASE = "https://serpapi.com/search.json"

class SerpApiClient:
    def __init__(self, api_key):
        self.api_key = api_key

    def get(self, **params):
        params["api_key"] = self.api_key
        r = requests.get(BASE, params=params, timeout=45)
        r.raise_for_status()
        data = r.json()
        if data.get("error"):
            raise RuntimeError(data["error"])
        return data
