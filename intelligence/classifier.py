TAGS = {
    "Campaign": ["campaign", "marketing", "promo", "promotion", "advertising", "brand film"],
    "Content Launch": ["release", "premiere", "trailer", "teaser", "launch", "streaming from", "debut"],
    "Partnership": ["partner", "partnership", "collaboration", "collab", "tie-up", "alliance"],
    "Pricing": ["price", "pricing", "plan", "discount", "offer", "bundle"],
    "Subscription": ["subscriber", "subscription", "membership", "paid users"],
    "Product Feature": ["feature", "app update", "interface", "ui", "ux", "watch party"],
    "Technology": ["ai", "technology", "tech", "cloud", "recommendation engine"],
    "Leadership": ["ceo", "chief", "appoint", "leadership", "executive", "president"],
    "Regional Expansion": ["regional", "tamil", "telugu", "malayalam", "kannada", "marathi", "bengali"],
    "Sports": ["sports", "cricket", "football", "ipl", "match", "tournament"],
    "Advertising": ["ad revenue", "advertiser", "advertising", "ad-supported", "avod"],
    "Financial": ["revenue", "profit", "loss", "earnings", "valuation", "financial"],
    "Awards": ["award", "wins", "winner", "nominated", "nomination"],
}

def classify(text):
    t = (text or "").lower()
    scores = {tag: sum(1 for k in keys if k in t) for tag, keys in TAGS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] else "Other"
