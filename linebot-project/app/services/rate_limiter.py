import time

# 各ユーザーの最終アクセス時刻を記録する辞書（メモリ上に保存）
user_access_log: dict[str, float] = {}

def check_rate_limit(user_id: str) -> tuple[bool, str]:
    """
    ユーザーごとのアクセス制限を行う。
    10秒以内に同じユーザーからリクエストがあれば拒否する。

    Args:
        user_id (str): ユーザーの一意な識別子

    Returns:
        tuple[bool, str]: (許可されたかどうか, メッセージ)
    """
    now = time.time()  # 現在の時刻を取得
    last_access = user_access_log.get(user_id)  # 最終アクセス時刻を取得

    if last_access and now - last_access < 10:
        return False, "まだ応答すること出来ぬ…10秒待たれよ"

    # 許可された場合、最新の時刻を記録
    user_access_log[user_id] = now
    return True, ""

