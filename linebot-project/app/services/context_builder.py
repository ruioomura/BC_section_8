from app.services.external_api_manager import fetch_all_info
from app.services.response_generator import generate_response_from_results


def get_augmented_context(query: str, city: str = "Tokyo") -> str:
    """
    外部情報（検索＋天気）を取得し、ChatGPT用のプロンプト文に整形する
    """
    # 外部APIから統合情報を取得
    data = fetch_all_info(query, city)

    # 個別の情報に分解
    weather = data["weather"]
    results = data["search_results"]

    # 検索結果を整形（番号付きリスト形式）
    result_text = generate_response_from_results(results)

    # 最終プロンプト文を構築して返す
    return f"{result_text}\n🌤 天気情報:\n{weather}"
