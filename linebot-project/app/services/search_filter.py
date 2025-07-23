# app/services/search_filter.py

from typing import List, Dict


def filter_search_results(results: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """タイトルとリンクが存在するデータのみ抽出"""
    filtered = []
    for r in results:
        title = r.get("title")
        link = r.get("link")
        if title and link and "..." not in title:
            filtered.append({"title": title, "link": link})
    return filtered
