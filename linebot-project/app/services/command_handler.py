from typing import Optional
from app.services import conversation_manager  # 実装済なら import、未実装ならあとで作る

def handle_command(message: str, user_id: str) -> Optional[str]:
    """
    ユーザーのメッセージがコマンドかどうかを判定し、
    ヘルプやリセットなどの処理を行う。
    """
    text = message.strip().lower()

    if "ヘルプ" in text:
        return (
            "   拙者、いつでもお助け申す！\n"
            "- 「ヘルプ」と申せば、知恵をお伝えしようぞ。\n"
            "- 「リセット」と申せば、これまでの話をそっと手放し、新たな一歩を踏み出すのじゃ。\n"
        )

    elif "リセット" in text:
        # 会話履歴削除（仮：conversation_manager に応じて修正）
        conversation_manager.clear_conversation(user_id)
        return "語らいは今、そっと幕を下ろした。さあ、新しき語りを始めようぞ。拙者、ここに控えておるぞ。"

    return None
