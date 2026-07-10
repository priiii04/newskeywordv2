from collectors.serpapi_client import SerpApiClient
from utils.query_builder import region_to_geo

def collect_trending(api_key, region):
    client = SerpApiClient(api_key)
    geo = region_to_geo(region) or "IN"
    # Trending Now API uses country code; state-level filtering is not always available.
    country = geo.split("-")[0]
    data = client.get(engine="google_trends_trending_now", geo=country, hl="en")
    rows = []
    for item in data.get("trending_searches", []):
        query = item.get("query") or item.get("title") or ""
        volume = item.get("search_volume") or item.get("formatted_traffic") or ""
        increase = item.get("increase_percentage")
        rows.append({"keyword": query, "search_volume": volume, "growth_pct": increase})
    return rows
