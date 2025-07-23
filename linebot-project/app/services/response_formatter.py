from typing import List, Dict

def format_search_results(results: List[Dict]) -> List[Dict[str, str]]:
    """Web検索結果のリストからタイトルとリンクだけを抽出して整形する。"""
    formatted = []

    for item in results:
        title = item.get("title")
        link = item.get("link")

        if title and link:
            formatted.append({
                "title": title,
                "link": link
            })

    return formatted
