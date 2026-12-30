import time

from ai import ask_gemini

key = open("gemini_key.txt", encoding="utf-8-sig").read().strip()
start = time.time()
try:
    print(ask_gemini("Sunscreen for college students, avoid makeup, 10 lakh", key))
except RuntimeError as error:
    print("Failed:", error)
print("seconds:", round(time.time() - start))
