import os

# ==========================================
# 1. KEYWORDS TO TRACK (मराठी + English)
# ==========================================
KEYWORDS = [
    "वंचित बहुजन आघाडी",
    "वंचित",
    "vanchit bahujan aghadi",
    "vba",
    "प्रकाश आंबेडकर",
    "बाळासाहेब आंबेडकर",
    "prakash ambedkar",
    "balasaheb ambedkar",
    "सुजात आंबेडकर",
    "sujat ambedkar",
    "अंजली आंबेडकर",
    "anjali ambedkar",
]

# Optional: Words to ignore (if any unrelated news matches)
NEGATIVE_KEYWORDS = [
    # Example: "unrelated word"
]

# ==========================================
# 2. GOOGLE NEWS RSS (Marathi & English)
# ==========================================
GOOGLE_NEWS_RSS = [
    # Marathi News
    "https://news.google.com/rss/search?q=%22%E0%A4%B5%E0%A4%82%E0%A4%9A%E0%A4%BF%E0%A4%A4+%E0%A4%AC%E0%A4%B9%E0%A5%81%E0%A4%9C%E0%A4%A8+%E0%A4%86%E0%A4%98%E0%A4%BE%E0%A4%A1%E0%A5%80%22+OR+%22%E0%A4%AA%E0%A5%8D%E0%A4%B0%E0%A4%95%E0%A4%BE%E0%A4%B6+%E0%A4%86%E0%A4%82%E0%A4%AC%E0%A5%87%E0%A4%A1%E0%A4%95%E0%A4%B0%22&hl=mr&gl=IN&ceid=IN:mr",
    "https://news.google.com/rss/search?q=%22%E0%A4%B8%E0%A5%81%E0%A4%9C%E0%A4%BE%E0%A4%A4+%E0%A4%86%E0%A4%82%E0%A4%AC%E0%A5%87%E0%A4%A1%E0%A4%95%E0%A4%B0%22+OR+%22%E0%A4%85%E0%A4%82%E0%A4%9C%E0%A4%B2%E0%A5%80+%E0%A4%86%E0%A4%82%E0%A4%AC%E0%A5%87%E0%A4%A1%E0%A4%95%E0%A4%B0%22&hl=mr&gl=IN&ceid=IN:mr",
    # English News (India)
    "https://news.google.com/rss/search?q=%22Vanchit+Bahujan+Aghadi%22+OR+%22Prakash+Ambedkar%22&hl=en-IN&gl=IN&ceid=IN:en",
    "https://news.google.com/rss/search?q=%22Sujat+Ambedkar%22+OR+%22Anjali+Ambedkar%22&hl=en-IN&gl=IN&ceid=IN:en",
]

# ==========================================
# 3. GOOGLE ALERTS RSS & SOCIAL RSS FEEDS
# ==========================================
# You can add your Google Alerts RSS URLs or RSS.app URLs (X, Facebook, Instagram)
# directly here, OR pass comma-separated URLs via GitHub Secret: EXTRA_RSS_FEEDS
EXTRA_RSS_FEEDS = [
    url.strip()
    for url in os.getenv("EXTRA_RSS_FEEDS", "").split(",")
    if url.strip()
]

# ==========================================
# 4. YOUTUBE NEWS CHANNELS (RSS - Free & Fast)
# ==========================================
# Format: ("Channel Name", "Channel ID")
# To find any channel's ID: open channel page -> View Page Source -> search "channelId"
YOUTUBE_CHANNELS = [
    ("ABP Majha", "UCH7nv1A9xIrAifZJNvt7cgA"),
    ("TV9 Marathi", "UCdOSeEq9Cs2Pco7OCn2_i5w"),
    ("Saam TV", "UC6cxTsUnfSZrj96KNHhR-XQ"),
    ("Zee 24 Taas", "UCVbsFo8aCgvIRIO9RYwsQMA"),
    ("Lokshahi Marathi", "UC2ut_DrUZvO0BzUxZ_g9fXQ"),
    ("BBC News Marathi", "UCiF0w9lX2s9x2Z5jR6m8Q2A"),
]

# ==========================================
# 5. TELEGRAM CHANNELS FOR NEWS & E-PAPERS
# ==========================================
# Public Telegram channel usernames (without @) to scan for news & e-Paper PDFs.
# Example: ["marathiepapers", "lokmat_epaper_daily"]
# You can also set comma-separated values via GitHub Secret: TG_SOURCE_CHANNELS
TG_SOURCE_CHANNELS = [
    ch.strip().lstrip("@")
    for ch in os.getenv("TG_SOURCE_CHANNELS", "").split(",")
    if ch.strip()
]

# How many hours back to look when scanning Telegram channels / RSS
LOOKBACK_HOURS_RSS = int(os.getenv("LOOKBACK_HOURS_RSS", "24"))
LOOKBACK_HOURS_EPAPER = int(os.getenv("LOOKBACK_HOURS_EPAPER", "6"))
