# app/services/context_builder.py

from services.weather_service import get_weather_info
from services.search_service import fetch_search_results


def get_augmented_context(location: str, query: str) -> str:
    """
    天気と検索結果を組み合わせて、Chat用の文脈を生成する。

    Args:
        location (str): ユーザーの位置情報
        query (str): ユーザーの質問・発言

    Returns:
        str: ChatGPTに渡すための拡張文脈
    """
    weather_info = get_weather_info(location)
    search_results = fetch_search_results(query)

    context_parts = []

    if weather_info:
        context_parts.append(f"現在の天気情報: {weather_info}")
    if search_results:
        context_parts.append("🔎 検索結果:")
        for i, result in enumerate(search_results, start=1):
            context_parts.append(f"{i}. {result['title']}\n{result['link']}")

    return "\n\n".join(context_parts)
