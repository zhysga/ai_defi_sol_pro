import requests
import os

proxies = {
    "http": "http://127.0.0.1:7890",
    "https": "http://127.0.0.1:7890",
}

print(f"Testing proxy: {proxies}")

try:
    print("Attempting to connect to Google...")
    resp = requests.get("https://www.google.com", proxies=proxies, timeout=5)
    print(f"Google Response Code: {resp.status_code}")
except Exception as e:
    print(f"Google Connection Failed: {e}")

try:
    print("Attempting to connect to Solana Devnet...")
    resp = requests.get("https://api.devnet.solana.com", proxies=proxies, timeout=5)
    print(f"Solana Response Code: {resp.status_code}")
except Exception as e:
    print(f"Solana Connection Failed: {e}")
