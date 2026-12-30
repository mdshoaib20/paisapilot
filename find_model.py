"""Finds a Gemini model that works with your key right now.

Put this file in the same folder as gemini_key.txt and run it.
It never prints your key.
"""
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

BASE = "https://generativelanguage.googleapis.com/v1beta"
KEY = (Path(__file__).parent / "gemini_key.txt").read_text(encoding="utf-8-sig").strip()

# Tried in this order, if your key lists them
PREFERRED = [
    "gemini-3.1-flash-lite",
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash",
    "gemini-3.6-flash",
    "gemini-4-hydrogen",
    "gemini-helium",
]


def call(url, body=None):
    data = json.dumps(body).encode() if body else None
    headers = {"x-goog-api-key": KEY, "Content-Type": "application/json"}
    request = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def list_models():
    reply = call(f"{BASE}/models?pageSize=1000")
    return [
        m["name"].removeprefix("models/")
        for m in reply.get("models", [])
        if "generateContent" in m.get("supportedGenerationMethods", [])
    ]


def main():
    try:
        available = list_models()
    except urllib.error.HTTPError as error:
        print("Could not list models. Error code:", error.code)
        print(error.read().decode(errors="replace")[:500])
        return
    except OSError as error:
        print("Could not connect:", error)
        return

    print("Models your key can see:")
    for name in available:
        print("  ", name)

    to_try = [name for name in PREFERRED if name in available]
    to_try += [name for name in available if name.startswith("gemma")][:2]
    question = {"contents": [{"parts": [{"text": "Reply with the word OK"}]}]}

    for round_number, wait in enumerate([0, 30], start=1):
        if wait:
            print(f"\nWaiting {wait} seconds before trying again...")
            time.sleep(wait)
        print(f"\nRound {round_number}")
        for name in to_try:
            try:
                call(f"{BASE}/models/{name}:generateContent", question)
            except urllib.error.HTTPError as error:
                print(f"   {name}: failed with error {error.code}")
            except OSError as error:
                print(f"   {name}: connection problem ({error})")
            else:
                print(f"   {name}: WORKS")
                print(f"\nUse this model name in your app: {name}")
                return

    print("\nNo model worked. Copy everything above and send it to me.")


if __name__ == "__main__":
    main()
