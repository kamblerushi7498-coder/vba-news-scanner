import json
import os
import time
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
import requests
from config import KEYWORDS, NEGATIVE_KEYWORDS

SEEN_FILE = "seen.json"
MAX_SEEN_ITEMS = 5000

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")


def load_seen() -> dict:
    """Load previously seen item IDs/links from seen.json."""
    if not os.path.exists(SEEN_FILE):
        return {"items": {}}
    try:
        with open(SEEN_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, dict) and "items" in data:
                return data
    except (json.JSONDecodeError, OSError):
        pass
    return {"items": {}}


def save_seen(data: dict) -> None:
    """Save seen items, pruning oldest entries if exceeding MAX_SEEN_ITEMS."""
    items = data.get("items", {})
    if len(items) > MAX_SEEN_ITEMS:
        sorted_keys = sorted(items.keys(), key=lambda k: items[k])
        for k in sorted_keys[: len(items) - MAX_SEEN_ITEMS]:
            del items[k]
    with open(SEEN_FILE, "w", encoding="utf-8") as f:
        json.dump({"items": items}, f, ensure_ascii=False, indent=2)


def matches_keywords(text: str) -> list[str]:
    """Return list of matched keywords in text, respecting negative keywords."""
    if not text:
        return []
    lower_text = text.lower()
    for neg in NEGATIVE_KEYWORDS:
        if neg.lower() in lower_text:
            return []
    matched = []
    for kw in KEYWORDS:
        if kw.lower() in lower_text:
            matched.append(kw)
    return matched


def is_recent(published_str: str | None, hours: int = 24) -> bool:
    """Check if an RFC2822/ISO date string is within the last `hours`."""
    if not published_str:
        return True
    try:
        dt = parsedate_to_datetime(published_str)
    except (TypeError, ValueError):
        try:
            dt = datetime.fromisoformat(published_str.replace("Z", "+00:00"))
        except ValueError:
            return True
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
    return dt >= cutoff


def send_telegram_message(text: str) -> bool:
    """Send a text message to the configured Telegram group."""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("[SKIP] TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID not set.")
        return False

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text[:4096],
        "disable_web_page_preview": False,
    }
    resp = requests.post(url, json=payload, timeout=20)
    if resp.status_code == 429:
        retry_after = resp.json().get("parameters", {}).get("retry_after", 5)
        time.sleep(retry_after + 1)
        resp = requests.post(url, json=payload, timeout=20)
    if not resp.ok:
        print(f"[ERROR] Telegram sendMessage failed: {resp.text}")
        return False
    time.sleep(0.5)
    return True


def send_telegram_photo(image_bytes: bytes, caption: str) -> bool:
    """Send an image (e.g. e-Paper page) to the configured Telegram group."""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("[SKIP] TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID not set.")
        return False

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto"
    files = {"photo": ("epaper_page.png", image_bytes, "image/png")}
    data = {"chat_id": TELEGRAM_CHAT_ID, "caption": caption[:1024]}
    resp = requests.post(url, data=data, files=files, timeout=30)
    if resp.status_code == 429:
        retry_after = resp.json().get("parameters", {}).get("retry_after", 5)
        time.sleep(retry_after + 1)
        resp = requests.post(url, data=data, files=files, timeout=30)
    if not resp.ok:
        print(f"[ERROR] Telegram sendPhoto failed: {resp.text}")
        return False
    time.sleep(0.8)
    return True
