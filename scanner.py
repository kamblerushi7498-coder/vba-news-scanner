import os
import time
from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse
import feedparser
import requests

from config import (
    EXTRA_RSS_FEEDS,
    GOOGLE_NEWS_RSS,
    LOOKBACK_HOURS_RSS,
    YOUTUBE_CHANNELS,
)
from utils import (
    IST,
    format_ist_datetime,
    is_today_ist,
    load_seen,
    matches_keywords,
    save_seen,
    send_telegram_message,
)


def extract_source_name(entry: dict, link: str, default_label: str) -> str:
    """Extract publisher/platform name from RSS entry or link domain."""
    source_obj = entry.get("source")
    if isinstance(source_obj, dict) and source_obj.get("title"):
        return f"{default_label} — {source_obj['title']}"
    domain = urlparse(link).netloc.lower().removeprefix("www.")
    if domain and "news.google.com" not in domain and "youtube.com" not in domain:
        return f"{default_label} — {domain}"
    return default_label


def process_rss_feed(
    feed_url: str,
    source_label: str,
    seen_items: dict,
    require_keyword_match: bool = True,
) -> int:
    """Fetch an RSS feed and send matching new items to Telegram."""
    sent_count = 0
    try:
        feed = feedparser.parse(feed_url)
    except Exception as exc:
        print(f"[WARN] Failed to parse {source_label}: {exc}")
        return 0

    now_ts = int(time.time())
    for entry in feed.entries[:25]:
        link = entry.get("link", "").strip()
        title = entry.get("title", "").strip()
        summary = entry.get("summary", "") or entry.get("description", "")
        published = entry.get("published") or entry.get("updated")

        if not link or link in seen_items:
            continue
        if not is_today_ist(published):
            continue

        combined_text = f"{title} {summary}"
        matched = matches_keywords(combined_text)
        if require_keyword_match and not matched:
            continue

        source_display = extract_source_name(entry, link, source_label)
        posted_time = format_ist_datetime(published)
        tag_line = ", ".join(dict.fromkeys(matched[:3])) if matched else "VBA / News"
        msg = (
            f"{source_display}\n"
            f"📌 {title}\n"
            f"🕒 वेळ: {posted_time}\n"
            f"🏷️ {tag_line}\n"
            f"🔗 {link}"
        )
        if send_telegram_message(msg):
            seen_items[link] = now_ts
            sent_count += 1

    return sent_count


def scan_youtube_api(seen_items: dict) -> int:
    """Optional: Search YouTube via YouTube Data API v3 if YOUTUBE_API_KEY is set."""
    api_key = os.getenv("YOUTUBE_API_KEY", "").strip()
    if not api_key:
        return 0

    queries = [
        "Prakash Ambedkar OR Vanchit Bahujan Aghadi",
        "Sujat Ambedkar OR Anjali Ambedkar",
        "प्रकाश आंबेडकर OR वंचित बहुजन आघाडी",
    ]
    today_ist_start = datetime.now(IST).replace(hour=0, minute=0, second=0, microsecond=0)
    published_after = today_ist_start.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    sent_count = 0
    now_ts = int(time.time())

    for q in queries:
        try:
            resp = requests.get(
                "https://www.googleapis.com/youtube/v3/search",
                params={
                    "part": "snippet",
                    "q": q,
                    "type": "video",
                    "order": "date",
                    "publishedAfter": published_after,
                    "maxResults": 10,
                    "key": api_key,
                },
                timeout=20,
            )
            if not resp.ok:
                print(f"[WARN] YouTube API error: {resp.text[:200]}")
                continue

            for item in resp.json().get("items", []):
                vid = item.get("id", {}).get("videoId")
                if not vid:
                    continue
                link = f"https://www.youtube.com/watch?v={vid}"
                if link in seen_items:
                    continue
                snippet = item.get("snippet", {})
                title = snippet.get("title", "")
                channel = snippet.get("channelTitle", "")
                raw_pub = snippet.get("publishedAt")
                if not is_today_ist(raw_pub):
                    continue
                posted_time = format_ist_datetime(raw_pub)
                matched = matches_keywords(f"{title} {snippet.get('description', '')}")
                if not matched:
                    continue

                msg = (
                    f"📺 YouTube ({channel})\n"
                    f"📌 {title}\n"
                    f"🕒 वेळ: {posted_time}\n"
                    f"🏷️ {', '.join(dict.fromkeys(matched[:3]))}\n"
                    f"🔗 {link}"
                )
                if send_telegram_message(msg):
                    seen_items[link] = now_ts
                    sent_count += 1
        except Exception as exc:
            print(f"[WARN] YouTube API exception: {exc}")

    return sent_count


def scan_apify_tasks(seen_items: dict) -> int:
    """Optional: Fetch latest items from Apify tasks (X, Facebook, Instagram)."""
    token = os.getenv("APIFY_TOKEN", "").strip()
    task_ids = [t.strip() for t in os.getenv("APIFY_TASK_IDS", "").split(",") if t.strip()]
    if not token or not task_ids:
        return 0

    sent_count = 0
    now_ts = int(time.time())

    for task_id in task_ids:
        try:
            url = f"https://api.apify.com/v2/actor-tasks/{task_id}/runs/last/dataset/items"
            resp = requests.get(url, params={"token": token, "limit": 25}, timeout=25)
            if not resp.ok:
                print(f"[WARN] Apify task {task_id} fetch failed: {resp.status_code}")
                continue
            for item in resp.json():
                link = item.get("url") or item.get("postUrl") or item.get("link")
                text = item.get("text") or item.get("caption") or item.get("fullText") or ""
                if not link or link in seen_items:
                    continue
                raw_date = (
                    item.get("timestamp")
                    or item.get("createdAt")
                    or item.get("publishedAt")
                    or item.get("time")
                )
                if not is_today_ist(raw_date):
                    continue
                matched = matches_keywords(text)
                if not matched:
                    continue

                preview = text.strip().replace("\n", " ")[:180]
                domain = urlparse(link).netloc.lower().removeprefix("www.")
                posted_time = format_ist_datetime(raw_date)
                msg = (
                    f"📱 Social Media — {domain or 'Post'}\n"
                    f"📌 {preview}...\n"
                    f"🕒 वेळ: {posted_time}\n"
                    f"🏷️ {', '.join(dict.fromkeys(matched[:3]))}\n"
                    f"🔗 {link}"
                )
                if send_telegram_message(msg):
                    seen_items[link] = now_ts
                    sent_count += 1
        except Exception as exc:
            print(f"[WARN] Apify exception for {task_id}: {exc}")

    return sent_count


def main() -> None:
    seen_data = load_seen()
    seen_items = seen_data["items"]
    total_sent = 0

    # 1. Google News RSS
    for feed_url in GOOGLE_NEWS_RSS:
        total_sent += process_rss_feed(
            feed_url, "📰 News Article", seen_items, require_keyword_match=False
        )

    # 2. Extra RSS (Google Alerts + RSS.app for X/FB/Insta)
    for feed_url in EXTRA_RSS_FEEDS:
        total_sent += process_rss_feed(
            feed_url, "🌐 Web / Social Update", seen_items, require_keyword_match=True
        )

    # 3. YouTube Channel RSS Feeds
    for channel_name, channel_id in YOUTUBE_CHANNELS:
        yt_rss = f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
        total_sent += process_rss_feed(
            yt_rss, f"📺 YouTube ({channel_name})", seen_items, require_keyword_match=True
        )

    # 4. Optional YouTube API Search
    total_sent += scan_youtube_api(seen_items)

    # 5. Optional Apify Social Scraper Tasks
    total_sent += scan_apify_tasks(seen_items)

    save_seen(seen_data)
    print(f"[DONE] Sent {total_sent} new updates.")


if __name__ == "__main__":
    main()
