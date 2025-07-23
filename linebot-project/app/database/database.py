# TODO: チームに共有後コメントアウト削除
from sqlalchemy.orm import Session
from typing import Optional, List
import json

# 循環インポートを避けるため、関数内でインポート
def get_models():
    """モデルクラスを動的にインポート"""
    from database.models import User, LineLog, SearchLog
    return User, LineLog, SearchLog

def get_database_manager():
    """データベースマネージャーを動的にインポート"""
    from database.models import database_manager
    return database_manager

class LineBotService:
    """LINE Bot用データベースサービス"""

    @staticmethod
    def create_user(
        db: Session,
        line_user_id: str,
        display_name: str = None,
        prefecture: str = None,
        city: str = None,
    ):
        """ユーザー作成"""
        try:
            # 関数内でモデルをインポート
            User, _, _ = get_models()

            print(f"🔍 [LineBotService] ユーザー作成開始: {line_user_id}")
            print(f"🔗 [LineBotService] セッション型: {type(db)}")

            user = User(
                line_user_id=line_user_id,
                display_name=display_name,
                prefecture=prefecture,
                city=city
            )
            db.add(user)
            db.commit()
            db.refresh(user)

            print(f"✅ [Service] ユーザー作成成功: {user.id}")
            return user
        except Exception as e:
            print(f"❌ [Service] ユーザー作成エラー: {e}")
            db.rollback()
            raise e

    @staticmethod
    def get_user_by_line_id(db: Session, line_user_id: str):
        """LINE User IDでユーザー取得"""
        try:
            User, _, _ = get_models()

            print(f"🔍 [Service] ユーザー取得開始: {line_user_id}")
            print(f"🔗 [Service] セッション型: {type(db)}")

            result = db.query(User).filter(User.line_user_id == line_user_id).first()

            if result:
                print(f"✅ [Service] ユーザー発見: ID={result.id}")
            else:
                print(f"📭 [Service] ユーザー未発見: {line_user_id}")

            return result
        except Exception as e:
            print(f"Database query error: {e}")
            return None

    @staticmethod
    def get_users(db: Session, skip: int = 0, limit: int = 100):
        """ユーザー一覧取得"""
        try:
            User, _, _ = get_models()

            print(f"🔍 [Service] ユーザー一覧取得開始: skip={skip}, limit={limit}")
            result = db.query(User).offset(skip).limit(limit).all()
            print(f"✅ [Service] ユーザー一覧取得成功: {len(result)}件")
            return result
        except Exception as e:
            print(f"❌ [Service] ユーザー一覧取得エラー: {e}")
            return []
    
    @staticmethod
    def update_user_location(db: Session, user_id: int, prefecture: str, city: str):
        """ユーザー位置情報更新"""
        try:
            User, _, _ = get_models()

            user = db.query(User).filter(User.id == user_id).first()
            if user:
                user.prefecture = prefecture
                user.city = city
                db.commit()
                db.refresh(user)
                print(f"✅ [Service] ユーザー更新成功: ID={user.id}")
            return user
        except Exception as e:
            db.rollback()
            print(f"Database update error: {e}")
            return None    

    @staticmethod
    def add_line_log(db: Session, user_id: int, message_type: str, send_message: str = None,
                    receive_message: str = None, weather_data: dict = None, 
                    response_status: str = 'success', error_message: str = None,
                    processing_time: float = None):
        """LINE送信履歴追加"""
        try:
            _, LineLog, _ = get_models()

            log = LineLog(
                user_id=user_id,
                message_type=message_type,
                send_message=send_message,
                receive_message=receive_message,
                weather_data=json.dumps(weather_data) if weather_data else None,
                response_status=response_status,
                error_message=error_message,
                processing_time=processing_time
            )
            db.add(log)
            db.commit()
            db.refresh(log)
            print(f"✅ [Service] ログ追加成功: ID={log.log_id}")
            return log
        except Exception as e:
            db.rollback()
            print(f"❌ [Service] ログ追加エラー: {e}")
            raise e

    @staticmethod
    def get_user_line_logs(db: Session, user_id: int, skip: int = 0, limit: int = 50):
        """ユーザーのLINE送信履歴取得"""
        try:
            _, LineLog, _ = get_models()

            return db.query(LineLog)\
                     .filter(LineLog.user_id == user_id)\
                     .order_by(LineLog.created_at.desc())\
                     .offset(skip)\
                     .limit(limit)\
                     .all()
        except Exception as e:
            print(f"Database query error: {e}")
            return []

    @staticmethod
    def add_search_log(db: Session, api_name: str, search_query: str, response_code: int,
                      is_success: bool, user_id: int = None, prefecture: str = None,
                      city: str = None, api_response: dict = None, response_time: float = None,
                      error_details: str = None):
        """検索履歴追加"""
        try:
            _, _, SearchLog = get_models()

            log = SearchLog(
                user_id=user_id,
                api_name=api_name,
                search_query=search_query,
                prefecture=prefecture,
                city=city,
                api_response=json.dumps(api_response) if api_response else None,
                response_code=response_code,
                response_time=response_time,
                is_success=is_success,
                error_details=error_details
            )
            db.add(log)
            db.commit()
            db.refresh(log)
            print(f"✅ [Service] 検索履歴追加成功: ID={log.search_id}")
            return log
        except Exception as e:
            db.rollback()
            
            raise e