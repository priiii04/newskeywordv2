BRAND_ALIASES = {
    "ZEE5": ["ZEE5", '"ZEE5" OTT', '"ZEE5" series', '"ZEE5" movie', '"ZEE5" streaming',
             '"ZEE5" release', '"ZEE5" subscription', '"ZEE5" campaign', '"ZEE5" partnership',
             '"ZEE5" original'],
    "Netflix": ["Netflix", '"Netflix India"', '"Netflix" series', '"Netflix" movie',
                '"Netflix" streaming', '"Netflix" release', '"Netflix" campaign',
                '"Netflix" partnership', '"Netflix" original'],
    "Prime Video": ['"Prime Video"', '"Amazon Prime Video" India', '"Prime Video" series',
                    '"Prime Video" movie', '"Prime Video" release', '"Prime Video" campaign',
                    '"Prime Video" partnership', '"Prime Video" original'],
    "JioHotstar": ["JioHotstar", '"JioHotstar" OTT', '"JioHotstar" series', '"JioHotstar" movie',
                   '"JioHotstar" streaming', '"JioHotstar" release', '"JioHotstar" campaign',
                   '"JioHotstar" partnership', '"JioHotstar" original'],
}

def brand_queries(brand):
    return BRAND_ALIASES.get(brand, [brand, f'"{brand}" OTT', f'"{brand}" streaming',
                                     f'"{brand}" release', f'"{brand}" campaign'])

def time_to_news_period(label):
    return {
        "Past 24 hours": "1d",
        "Past 7 days": "7d",
        "Past 30 days": "30d",
        "Past 90 days": "90d",
        "Past 12 months": "1y",
    }.get(label, "7d")

def time_to_trends(label):
    return {
        "Past 24 hours": "now 1-d",
        "Past 7 days": "now 7-d",
        "Past 30 days": "today 1-m",
        "Past 90 days": "today 3-m",
        "Past 12 months": "today 12-m",
    }.get(label, "now 7-d")

def region_to_geo(label):
    return {
        "India": "IN",
        "Tamil Nadu": "IN-TN",
        "Worldwide": "",
        "United States": "US",
        "United Kingdom": "GB",
        "UAE": "AE",
        "Singapore": "SG",
    }.get(label, "")
