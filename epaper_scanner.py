import asyncio
import io
import os
import tempfile
import time
from datetime import datetime, timedelta, timezone

import fitz  # PyMuPDF
import pytesseract
from PIL import Image
from telethon import TelegramClient
from telethon.sessions import StringSession

from config import LOOKBACK_HOURS_EPAPER, TG_SOURCE_CHANNELS
from utils import (
    format_ist_datetime,
    is_today_ist,
    load_seen,
    matches_keywords,
    save_seen,
    send_telegram_message,
    send_telegram_photo,
)

TG_API_ID = os.getenv("TG_API_ID", "").strip()
TG_API_HASH = os.getenv("TG_API_HASH", "").strip()
TG_SESSION_STRING = os.getenv("TG_SESSION_STRING", "").strip()


def scan_pdf_bytes(
    pdf_path: str,
    file_name: str,
    channel: str,
    msg_id: int,
    posted_time: str,
    seen_items: dict,
) -> int:
    """Scan each page of a PDF using text extraction, falling back to Marathi OCR."""
    sent_count = 0
    now_ts = int(time.time())

    try:
        doc = fitz.open(pdf_path)
    except Exception as exc:
        print(f"[WARN] Could not open PDF {file_name}: {exc}")
        return 0

    with doc:
        for page_index in range(len(doc)):
            page_num = page_index + 1
            dedupe_key = f"epaper:{channel}:{msg_id}:p{page_num}"
            if dedupe_key in seen_items:
                continue

            page = doc[page_index]
            text = page.get_text("text").strip()

            # Fallback to Marathi + English OCR if page is scanned image or non-Unicode
            if len(text) < 40:
                pix = page.get_pixmap(dpi=150)
                img = Image.open(io.BytesIO(pix.tobytes("png")))
                text = pytesseract.image_to_string(img, lang="mar+eng")

            matched = matches_keywords(text)
            if not matched:
                continue

            # Render matched page as PNG and send to Telegram group
            pix = page.get_pixmap(dpi=150)
            img_bytes = pix.tobytes("png")
            caption = (
                f"📰 e-Paper Match (@{channel})\n"
                f"📄 {file_name} | पान क्र. {page_num}\n"
                f"🕒 वेळ: {posted_time}\n"
                f"🏷️ {', '.join(dict.fromkeys(matched[:3]))}"
            )
            if send_telegram_photo(img_bytes, caption):
                seen_items[dedupe_key] = now_ts
                sent_count += 1

    return sent_count


async def run_epaper_scan() -> None:
    if not TG_API_ID or not TG_API_HASH or not TG_SESSION_STRING:
        print("[SKIP] Telegram User API secrets (TG_API_ID, TG_API_HASH, TG_SESSION_STRING) not set.")
        return

    if not TG_SOURCE_CHANNELS:
        print("[SKIP] No TG_SOURCE_CHANNELS configured.")
        return

    seen_data = load_seen()
    seen_items = seen_data["items"]
    cutoff = datetime.now(timezone.utc) - timedelta(hours=LOOKBACK_HOURS_EPAPER)
    total_sent = 0
    now_ts = int(time.time())

    client = TelegramClient(StringSession(TG_SESSION_STRING), int(TG_API_ID), TG_API_HASH)
    await client.start()

    try:
        for channel in TG_SOURCE_CHANNELS:
            print(f"[INFO] Scanning Telegram channel: @{channel}")
            try:
                async for message in client.iter_messages(channel, limit=30):
                    if message.date < cutoff or not is_today_ist(message.date):
                        break

                    posted_time = format_ist_datetime(message.date)

                    # 1. Check text message in channel
                    if message.text:
                        msg_key = f"tg:{channel}:{message.id}"
                        if msg_key not in seen_items:
                            matched = matches_keywords(message.text)
                            if matched:
                                preview = message.text.strip()[:300]
                                link = f"https://t.me/{channel}/{message.id}"
                                out = (
                                    f"📣 Telegram Channel (@{channel})\n"
                                    f"📌 {preview}\n"
                                    f"🕒 वेळ: {posted_time}\n"
                                    f"🏷️ {', '.join(dict.fromkeys(matched[:3]))}\n"
                                    f"🔗 {link}"
                                )
                                if send_telegram_message(out):
                                    seen_items[msg_key] = now_ts
                                    total_sent += 1

                    # 2. Check PDF e-Paper attachment
                    if message.document and message.file and message.file.name:
                        fname = message.file.name
                        if fname.lower().endswith(".pdf"):
                            # Skip very large files (> 80 MB) to stay fast on runner
                            if message.file.size and message.file.size > 80 * 1024 * 1024:
                                print(f"[SKIP] PDF too large: {fname}")
                                continue
                            with tempfile.TemporaryDirectory() as tmpdir:
                                pdf_path = os.path.join(tmpdir, fname)
                                await message.download_media(file=pdf_path)
                                total_sent += scan_pdf_bytes(
                                    pdf_path, fname, channel, message.id, posted_time, seen_items
                                )
            except Exception as exc:
                print(f"[WARN] Error scanning @{channel}: {exc}")
    finally:
        await client.disconnect()

    save_seen(seen_data)
    print(f"[DONE] e-Paper & Telegram scan complete. Sent {total_sent} updates.")


if __name__ == "__main__":
    asyncio.run(run_epaper_scan())
