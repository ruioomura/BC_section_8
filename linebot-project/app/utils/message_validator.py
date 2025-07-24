import re

# NGワードリスト（簡易的）
NG_WORDS = ["ばか", "死ね", "消えろ", "クソ", "うざい", "アホ", "キモい"]

def is_valid_message(message: str) -> bool:
    # 空メッセージは無効
    if not message.strip():
        return False

    # 1000文字以上のメッセージは無効
    if len(message) > 1000:
        return False
    
    # 制御文字チェック
    if re.search(r"[\x00-\x08\x0B\x0C\x0E-\x1F]", message):
        return False
    
    # NGワードチェック
    if any(word in message for word in NG_WORDS):
        return False

    

    return True
