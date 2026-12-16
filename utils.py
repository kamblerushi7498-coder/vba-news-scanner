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


IST = timezone(timedelta(hours=5, minutes=30))


def parse_datetime(date_input: str | int | float | datetime | None) -> datetime | None:
    """Parse a Unix timestamp, RFC2822/ISO string, or datetime into a UTC-aware datetime."""
    if not date_input:
        return None
    if isinstance(date_input, datetime):
        dt = date_input
    elif isinstance(date_input, (int, float)):
        ts = date_input / 1000.0 if date_input > 1e11 else float(date_input)
        dt = datetime.fromtimestamp(ts, tz=timezone.utc)
    else:
        text = str(date_input).strip()
        try:
            dt = parsedate_to_datetime(text)
        except (TypeError, ValueError):
            try:
                dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
            except ValueError:
                return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def format_ist_datetime(date_input: str | datetime | None) -> str:
    """Format a date string or datetime into readable IST date & time."""
    dt = parse_datetime(date_input)
    if dt is None:
        return "वेळ उपलब्ध नाही"
    return dt.astimezone(IST).strftime("%d %b %Y, %I:%M %p IST")


def is_today_ist(date_input: str | datetime | None) -> bool:
    """Return True if date_input falls on today's date in IST (or if no date is provided)."""
    dt = parse_datetime(date_input)
    if dt is None:
        return True
    return dt.astimezone(IST).date() == datetime.now(IST).date()


def is_recent(published_str: str | None, hours: int = 24) -> bool:
    """Check if an RFC2822/ISO date string is within the last `hours`."""
    dt = parse_datetime(published_str)
    if dt is None:
        return True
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
