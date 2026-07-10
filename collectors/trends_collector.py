import pandas as pd
from collectors.serpapi_client import SerpApiClient
from utils.query_builder import time_to_trends, region_to_geo

def _timeline_values(item):
    values = item.get("values", [])
    if not values:
        return {}
    out = {}
    for v in values:
        q = v.get("query")
        val = v.get("value")
        if q is not None:
            out[q] = val
    return out

def collect_interest(api_key, keywords, region, duration):
    if not keywords:
        return pd.DataFrame()
    client = SerpApiClient(api_key)
    frames = []
    # Google Trends comparisons are most useful in small batches.
    for start in range(0, len(keywords), 5):
        batch = keywords[start:start+5]
        data = client.get(
            engine="google_trends",
            q=",".join(batch),
            data_type="TIMESERIES",
            geo=region_to_geo(region),
            date=time_to_trends(duration),
        )
        rows = []
        for point in data.get("interest_over_time", {}).get("timeline_data", []):
            row = {"date": point.get("date", "")}
            row.update(_timeline_values(point))
            rows.append(row)
        if rows:
            frames.append(pd.DataFrame(rows))
    if not frames:
        return pd.DataFrame()
    result = frames[0]
    for f in frames[1:]:
        result = result.merge(f, on="date", how="outer")
    return result

def related_queries(api_key, keyword, region, duration):
    client = SerpApiClient(api_key)
    data = client.get(
        engine="google_trends",
        q=keyword,
        data_type="RELATED_QUERIES",
        geo=region_to_geo(region),
        date=time_to_trends(duration),
    )
    return data.get("related_queries", {})

def keyword_growth(df, keyword):
    if df.empty or keyword not in df.columns:
        return None
    s = pd.to_numeric(df[keyword], errors="coerce").dropna()
    if len(s) < 4:
        return None
    split = len(s)//2
    previous, current = s.iloc[:split].mean(), s.iloc[split:].mean()
    if previous == 0:
        return 100.0 if current > 0 else 0.0
    return ((current - previous) / previous) * 100
