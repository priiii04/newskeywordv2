from collectors.serpapi_client import SerpApiClient
from intelligence.classifier import classify
from intelligence.deduplicator import deduplicate
from utils.query_builder import brand_queries, time_to_news_period

def collect_news(api_key, brands, region, duration, pages_per_query=2, max_queries_per_brand=6):
    client = SerpApiClient(api_key)
    rows = []
    period = time_to_news_period(duration)
    gl = {"India":"in","Tamil Nadu":"in","United States":"us","United Kingdom":"uk",
          "UAE":"ae","Singapore":"sg"}.get(region, "in")
    hl = "en"

    for brand in brands:
        for query in brand_queries(brand)[:max_queries_per_brand]:
            token = None
            for _ in range(pages_per_query):
                params = dict(engine="google_news", q=query, gl=gl, hl=hl)
                if period:
                    params["q"] = f"{query} when:{period}"
                if token:
                    params["next_page_token"] = token
                data = client.get(**params)
                for item in data.get("news_results", []):
                    title = item.get("title", "")
                    snippet = item.get("snippet", "")
                    source = item.get("source", {})
                    if isinstance(source, dict):
                        source = source.get("name", "")
                    rows.append({
                        "competitor": brand,
                        "title": title,
                        "source": source or "",
                        "published": item.get("date", ""),
                        "snippet": snippet,
                        "topic": classify(title + " " + snippet),
                        "link": item.get("link", ""),
                    })
                token = data.get("serpapi_pagination", {}).get("next_page_token")
                if not token:
                    break
    return deduplicate(rows)
