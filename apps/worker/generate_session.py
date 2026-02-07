"""
Generate Telegram Session String for Pyrogram Worker

Run this script to generate a session string that can be used
to authenticate the worker with your Telegram account.

Usage:
    python generate_session.py
"""

import asyncio
from pyrogram import Client

# Your Telegram API credentials
API_ID = 31351634
API_HASH = "8443f886890bc5d713cf82274fdfd2aa"


async def main():
    print("=" * 50)
    print("Telegram Session String Generator")
    print("=" * 50)
    print()
    print("You will be prompted to enter your phone number")
    print("and the verification code sent to your Telegram.")
    print()
    
    async with Client(
        name="moviestream_session",
        api_id=API_ID,
        api_hash=API_HASH,
        in_memory=True  # Generate session string without creating file
    ) as app:
        # Export session string
        session_string = await app.export_session_string()
        
        print()
        print("=" * 50)
        print("SESSION STRING GENERATED SUCCESSFULLY!")
        print("=" * 50)
        print()
        print("Copy this session string and add it to your .env file:")
        print()
        print("-" * 50)
        print(session_string)
        print("-" * 50)
        print()
        print("Add this to apps/worker/.env as:")
        print(f'SESSION_STRING="{session_string}"')
        print()


if __name__ == "__main__":
    asyncio.run(main())
