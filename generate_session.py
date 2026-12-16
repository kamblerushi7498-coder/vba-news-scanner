"""
Run this script ONCE locally to generate TG_SESSION_STRING for GitHub Secrets.
Requirements: pip install telethon
"""
from telethon.sync import TelegramClient
from telethon.sessions import StringSession

api_id = int(input("Enter your TG_API_ID (from my.telegram.org): ").strip())
api_hash = input("Enter your TG_API_HASH (from my.telegram.org): ").strip()

with TelegramClient(StringSession(), api_id, api_hash) as client:
    print("\nCopy this TG_SESSION_STRING and paste it into GitHub Secrets:\n")
    print(client.session.save())
