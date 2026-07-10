from pathlib import Path
import sys
ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import json
import pandas as pd
import plotly.express as px
import streamlit as st

from collectors.news_collector import collect_news
from collectors.trends_collector import collect_interest, related_queries, keyword_growth
from collectors.keyword_collector import collect_trending
from database.db import save_snapshot, latest_snapshot

st.set_page_config(page_title="OTT Intelligence Monitor V9", page_icon="◉", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 1.4rem; max-width: 1500px;}
[data-testid="stMetric"] {background:#171C26;border:1px solid #272E3A;padding:14px;border-radius:14px;}
div[data-testid="stDataFrame"] {border:1px solid #272E3A;border-radius:14px;}
.hero {padding:18px 22px;border:1px solid #272E3A;border-radius:18px;background:#121721;margin-bottom:16px}
.small {opacity:.68;font-size:.86rem}
.insight {padding:16px;border-left:4px solid #7C5CFC;background:#171C26;border-radius:8px;margin-top:8px}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="hero"><h1>OTT Intelligence Monitor <span style="opacity:.5">V9</span></h1>'
            '<div class="small">News coverage, search visibility and keyword intelligence — refreshed only when you request it.</div></div>',
            unsafe_allow_html=True)

try:
    API_KEY = st.secrets["SERPAPI_KEY"]
except Exception:
    API_KEY = ""

with st.sidebar:
    st.header("Intelligence Controls")
    region = st.selectbox("Region", ["India","Tamil Nadu","Worldwide","United States","United Kingdom","UAE","Singapore"])
    duration = st.selectbox("Duration", ["Past 24 hours","Past 7 days","Past 30 days","Past 90 days","Past 12 months"], index=1)
    defaults = ["ZEE5","Netflix","Prime Video","JioHotstar"]
    brands_text = st.text_area("Brands / competitors", "\\n".join(defaults), height=140)
    brands = [x.strip() for x in brands_text.splitlines() if x.strip()]
    deep_fetch = st.toggle("Deep news fetch", value=True, help="Uses more API searches to collect more coverage.")
    update = st.button("↻ Update Intelligence", type="primary", use_container_width=True)
    st.caption("API calls happen only on Update Intelligence or a custom keyword search.")

cache_key = json.dumps({"region":region,"duration":duration,"brands":brands}, sort_keys=True)
snapshot, snapshot_time = latest_snapshot(cache_key)

if update:
    if not API_KEY:
        st.error("Add SERPAPI_KEY to Streamlit Secrets before updating.")
        st.stop()
    progress = st.progress(0, text="Collecting Google News coverage…")
    try:
        news = collect_news(API_KEY, brands, region, duration,
                            pages_per_query=2 if deep_fetch else 1,
                            max_queries_per_brand=8 if deep_fetch else 4)
        progress.progress(45, text="Collecting Google search visibility…")
        trends = collect_interest(API_KEY, brands, region, duration)
        progress.progress(75, text="Collecting trending searches…")
        trending = collect_trending(API_KEY, region)
        payload = {"news":news, "trends":trends.to_dict("records"), "trending":trending}
        save_snapshot(cache_key, payload)
        snapshot = payload
        progress.progress(100, text="Intelligence updated.")
        st.success(f"Updated. Collected {len(news)} unique news results.")
    except Exception as e:
        st.error(f"Update failed: {e}")
        st.stop()

if not snapshot:
    st.info("No saved snapshot for these filters yet. Add your SerpApi key and press **Update Intelligence**.")
    st.code('SERPAPI_KEY = "your_key_here"', language="toml")
    st.stop()

news_df = pd.DataFrame(snapshot.get("news", []))
trends_df = pd.DataFrame(snapshot.get("trends", []))
trending_df = pd.DataFrame(snapshot.get("trending", []))

m1,m2,m3,m4 = st.columns(4)
m1.metric("Unique news results", len(news_df))
m2.metric("Brands monitored", len(brands))
m3.metric("Sources found", news_df["source"].nunique() if not news_df.empty and "source" in news_df else 0)
top_brand = news_df["competitor"].value_counts().index[0] if not news_df.empty else "—"
m4.metric("Highest news visibility", top_brand)

st.subheader("Search Visibility Trend")
if not trends_df.empty and "date" in trends_df:
    value_cols = [c for c in trends_df.columns if c != "date"]
    long = trends_df.melt(id_vars="date", value_vars=value_cols, var_name="Brand", value_name="Interest")
    long["Interest"] = pd.to_numeric(long["Interest"], errors="coerce")
    fig = px.line(long, x="date", y="Interest", color="Brand", markers=True)
    fig.update_layout(height=430, xaxis_title="", yaxis_title="Google Trends interest (0–100)", legend_title="")
    st.plotly_chart(fig, use_container_width=True)
    averages = long.groupby("Brand")["Interest"].mean().sort_values(ascending=False)
    if len(averages):
        leader = averages.index[0]
        st.markdown(f'<div class="insight"><b>Visibility insight</b><br>{leader} has the highest average search interest in the selected period. This graph uses Google Trends interest values, not article counts.</div>', unsafe_allow_html=True)
else:
    st.warning("No trend timeline was returned for this selection.")

left, right = st.columns([1.05, 1.7], gap="large")

with left:
    st.subheader("Keyword Intelligence")
    if not trending_df.empty:
        show = trending_df.copy()
        if "growth_pct" in show:
            show["Growth"] = show["growth_pct"].apply(lambda x: f"{x:+.0f}%" if isinstance(x,(int,float)) else (x or "—"))
        cols = [c for c in ["keyword","search_volume","Growth"] if c in show]
        st.dataframe(show[cols].head(50), use_container_width=True, hide_index=True,
                     column_config={"keyword":"Trending keyword","search_volume":"Search volume"})
    else:
        st.caption("No Trending Now rows returned.")

    st.markdown("---")
    st.subheader("Search Any Keyword")
    keyword = st.text_input("Keyword", placeholder="Parimala & Co")
    search_keyword = st.button("Search keyword", use_container_width=True)
    if search_keyword and keyword:
        if not API_KEY:
            st.error("SERPAPI_KEY is missing.")
        else:
            try:
                kdf = collect_interest(API_KEY, [keyword], region, duration)
                rel = related_queries(API_KEY, keyword, region, duration)
                growth = keyword_growth(kdf, keyword)
                if growth is not None:
                    st.metric("Period growth", f"{growth:+.1f}%", help="Second half average vs first half average of the selected Trends timeline.")
                if not kdf.empty and keyword in kdf:
                    kfig = px.line(kdf, x="date", y=keyword, markers=True)
                    kfig.update_layout(height=280, xaxis_title="", yaxis_title="Interest")
                    st.plotly_chart(kfig, use_container_width=True)
                rising = rel.get("rising", []) if isinstance(rel, dict) else []
                top = rel.get("top", []) if isinstance(rel, dict) else []
                rq = rising or top
                if rq:
                    st.write("**Related rising queries**")
                    st.dataframe(pd.DataFrame(rq).head(20), use_container_width=True, hide_index=True)
                st.write("**Related news**")
                kn = collect_news(API_KEY, [keyword], region, duration, pages_per_query=2, max_queries_per_brand=1)
                if kn:
                    kndf = pd.DataFrame(kn)
                    st.dataframe(kndf[["title","source","published","topic","link"]], use_container_width=True,
                                 hide_index=True, column_config={"link":st.column_config.LinkColumn("Open")})
                else:
                    st.caption("No related news returned.")
            except Exception as e:
                st.error(f"Keyword search failed: {e}")

with right:
    st.subheader("News Intelligence")
    if news_df.empty:
        st.warning("No news rows were returned.")
    else:
        f1,f2,f3 = st.columns(3)
        competitor_filter = f1.multiselect("Competitor", sorted(news_df["competitor"].dropna().unique()), default=[])
        topic_filter = f2.multiselect("Intelligence tag", sorted(news_df["topic"].dropna().unique()), default=[])
        source_search = f3.text_input("Source / headline contains")
        filtered = news_df.copy()
        if competitor_filter:
            filtered = filtered[filtered["competitor"].isin(competitor_filter)]
        if topic_filter:
            filtered = filtered[filtered["topic"].isin(topic_filter)]
        if source_search:
            mask = (filtered["source"].fillna("").str.contains(source_search, case=False) |
                    filtered["title"].fillna("").str.contains(source_search, case=False))
            filtered = filtered[mask]
        st.caption(f"Showing {len(filtered)} of {len(news_df)} unique collected articles")
        display_cols = ["competitor","title","source","published","topic","link"]
        st.dataframe(filtered[display_cols], use_container_width=True, hide_index=True, height=620,
                     column_config={
                         "competitor":"Competitor","title":"Headline","source":"Source",
                         "published":"Published","topic":"Intelligence tag",
                         "link":st.column_config.LinkColumn("Article", display_text="Open")
                     })
        csv = filtered.to_csv(index=False).encode("utf-8")
        st.download_button("Download filtered news CSV", csv, "ott_news_v9.csv", "text/csv")

st.caption("V9 · On-demand collection · SerpApi-backed Google News and Google Trends intelligence")
