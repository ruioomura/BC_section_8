# app/services/response_generator.py

from typing import List, Dict

def generate_response_from_results(results: List[Dict[str, str]]) -> str:
    """検索結果から応答メッセージを生成する"""
    if not results:
        return "申し訳ありません、関連する情報が見つかりませんでした。"

    response_lines = ["🔎 検索結果をお知らせします：\n"]
    for i, item in enumerate(results, 1):
        line = f"{i}. {item['title']}\n{item['link']}\n"
        response_lines.append(line)

    return "\n".join(response_lines)
