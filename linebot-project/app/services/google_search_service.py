# app/services/google_search_service.py

import os
import requests
from dotenv import load_dotenv

from app.services.search_result_parser import parse_search_results

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GOOGLE_CSE_ID = os.getenv("GOOGLE_CSE_ID")

def search_google(query: str):
    """
    Google Custom Search APIを使って検索クエリを実行する。
    """
    url = "https://www.googleapis.com/customsearch/v1"
    params = {
        "key": GOOGLE_API_KEY,
        "cx": GOOGLE_CSE_ID,
        "q": query,
        "num": 5,
        "hl": "ja"
    }

    try:
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()
        raw_items = data.get("items", [])

        return parse_search_results(raw_items)

    except requests.exceptions.RequestException as e:
        print("検索APIエラー:", e)
        return []
