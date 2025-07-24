from app.services.weather_service import get_weather
from app.services.web_search_service import search_google
from app.services.response_formatter import format_search_results
from app.services.search_filter import filter_search_results


def fetch_all_info(query: str, city: str = "Tokyo") -> dict:
    """
    検索クエリに応じて、検索結果と天気情報をまとめて取得し、整形して返す
    """
    # 1. 検索APIから記事を取得
    raw_results = search_google(query)

    # 2. タイトル・リンクだけ抽出
    formatted_results = format_search_results(raw_results)

    # 3. 空のデータを除外
    filtered_results = filter_search_results(formatted_results)

    # 4. 天気情報取得
    weather_info = get_weather(city)

    # 5. 統合して返す
    return {
        "weather": weather_info,
        "search_results": filtered_results
    }
