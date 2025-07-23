import os
import requests
from dotenv import load_dotenv

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GOOGLE_CSE_ID = os.getenv("GOOGLE_CSE_ID")

def search_google(query: str):
    url = "https://www.googleapis.com/customsearch/v1"
    params = {
        "key": GOOGLE_API_KEY,
        "cx": GOOGLE_CSE_ID,
        "q": query,
    }

    response = requests.get(url, params=params)
    response.raise_for_status()
    results = response.json()

    search_results = []
    for item in results.get("items", []):
        search_results.append({
            "title": item["title"],
            "link": item["link"],
            "snippet": item.get("snippet", "")
        })

    return search_results
