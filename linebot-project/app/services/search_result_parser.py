from typing import List, Dict


def parse_search_results(items: List[Dict]) -> List[Dict]:
    """
    Google Custom Search APIなどの結果から、必要な情報を抽出・整形する。

    :param items: APIからの生の検索結果（itemのリスト）
    :return: 整形された検索結果のリスト（title, link, snippetなど）
    """
    parsed = []

    for item in items:
        title = item.get("title")
        link = item.get("link")
        snippet = item.get("snippet")

        # フィルタリング条件（例: タイトル・リンクが欠けていないか）
        if not title or not link:
            continue

        parsed.append({
            "title": title,
            "link": link,
            "snippet": snippet
        })

    return parsed
