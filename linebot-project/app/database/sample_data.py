# TODO: チームに共有後コメントアウト削除
import json
import os
import sys
from datetime import datetime, timedelta

# パス設定
sys.path.append("/app")

from database.models import DatabaseManager, User, LineLog, SearchLog

def insert_sample_data():
    """サンプルデータ投入"""

    print("🚀 サンプルデータの投入を開始します...")

    # データベースマネージャー初期化
    db_manager = DatabaseManager()
    # 直接セッションを取得
    session = db_manager.get_session()

    try:
        # 既存データの確認と削除（開発環境のみ）
        if os.getenv('ENVIRONMENT') == 'development':
            existing_users = session.query(User).filter(
                User.line_user_id.in_(['U_dev_user_001', 'U_dev_user_002'])
            ).all()
            
            if existing_users:
                print(f"🗑️ 既存のサンプルユーザー {len(existing_users)}件を削除します")
                for user in existing_users:
                    session.delete(user)
                session.commit()
        # チーム開発用サンプルユーザー
        team_users = [
            {
                "line_user_id": "U_dev_user_001",
                "display_name": "開発太郎",
                "prefecture": "東京都",
                "city": "新宿区",
                "is_active": True,
            },
            {
                "line_user_id": "U_dev_user_002",
                "display_name": "テスト花子",
                "prefecture": "大阪府",
                "city": "大阪市",
                "is_active": True,
            },
        ]

        # ユーザー作成
        created_users = []
        for user_data in team_users:
            # 重複チェック
            existing = session.query(User).filter(User.line_user_id == user_data['line_user_id']).first()
            if not existing:
                user = User(**user_data)
                session.add(user)
                created_users.append(user)
            else:
                created_users.append(existing)
                print(f"❌ ユーザー {user_data['line_user_id']} は既に存在します")

        session.flush()  # IDを取得するためflush
        print(f"✅ {len(created_users)}人のユーザーを作成しました")

        # LINE送信履歴サンプル
        if created_users:
            session.query(LineLog).filter(LineLog.user_id.in_([u.id for u in created_users])).delete()

        line_logs_data = [
            {
                "user_id": created_users[0].id,
                "message_type": "text",
                "send_message": "今日の天気を教えて",
                "receive_message": "東京都新宿区の今日の天気は晴れです。",
                "weather_data": json.dumps(
                    {"location": "東京都新宿区", "weather": "晴れ", "temperature": 25}
                ),
                "response_status": "success",
                "processing_time": 1.2,
            }
        ]

        for log_data in line_logs_data:
            line_log = LineLog(**log_data)
            session.add(line_log)

        # 検索履歴サンプル
        if created_users:
            session.query(SearchLog).filter(SearchLog.user_id.in_([u.id for u in created_users])).delete()
        search_logs_data = [
            {
                "user_id": created_users[0].id,
                "api_name": "openweathermap",
                "search_query": "東京都新宿区 current weather",
                "prefecture": "東京都",
                "city": "新宿区",
                "response_code": 200,
                "response_time": 0.45,
                "is_success": True,
            }
        ]

        for search_data in search_logs_data:
            search_log = SearchLog(**search_data)
            session.add(search_log)

        session.commit()
        print("🎉 サンプルデータの投入が完了しました！")
        return True

    except Exception as e:
        session.rollback()
        print(f"❌ エラーが発生しました: {e}")
        return False
    finally:
        session.close()

if __name__ == "__main__":
    success = insert_sample_data()
    if not success:
        sys.exit(1)
