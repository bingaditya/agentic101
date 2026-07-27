#!/usr/bin/env python3
"""
Setup: Configure Groq API Key
Interactive setup for getting started quickly
"""
import os
from pathlib import Path

def setup_api_key():
    """Interactive API key setup"""
    print("=" * 70)
    print("GROQ API KEY SETUP")
    print("=" * 70)

    print("\n1. Get your Groq API key:")
    print("   - Visit: https://console.groq.com")
    print("   - Sign up or login")
    print("   - Create API key (format: gsk_...)")
    print("   - Copy the full key")

    print("\n2. Enter your API key below:")
    api_key = input("   XAI_API_KEY=").strip()

    if not api_key:
        print("\n[ERROR] No API key provided")
        return False

    if not api_key.startswith("gsk_"):
        print("\n[WARNING] API key should start with 'gsk_'")
        print("          Double-check you copied it correctly")
        confirm = input("   Continue anyway? (y/n): ").strip().lower()
        if confirm != "y":
            return False

    # Write to .env file
    env_file = Path(".env")
    try:
        with open(env_file, "w", encoding="utf-8") as f:
            f.write(f"XAI_API_KEY={api_key}\n")

        print("\n[OK] API key saved to .env")
        print("=" * 70)
        print("SETUP COMPLETE!")
        print("=" * 70)
        print("\nNext steps:")
        print("1. Run: python quick_start.py")
        print("2. Watch legal analysis happen in real-time!")
        print("\nOr try interactive mode:")
        print("   python -c \"from groq import Groq; import os; from dotenv import load_dotenv; load_dotenv(encoding='utf-8-sig'); c=Groq(api_key=os.getenv('XAI_API_KEY')); print(c.chat.completions.create(model='llama-3.3-70b-versatile', messages=[{'role':'user','content':'What is legal indemnification?'}], max_tokens=200).choices[0].message.content)\"")
        print("\n")
        return True

    except Exception as e:
        print(f"\n[ERROR] Failed to write .env: {e}")
        return False

if __name__ == "__main__":
    success = setup_api_key()
    exit(0 if success else 1)
