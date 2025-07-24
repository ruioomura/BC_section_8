# TODO: チームに共有後コメントアウト削除
from sqlalchemy.orm import Session
from typing import Optional, List, TYPE_CHECKING
import json

# 型チェック時のみインポート（実行時は循環インポートを回避）
if TYPE_CHECKING:
    from database.models import User, LineLog, SearchLog

# 循環インポートを避けるため、関数内でインポート
def get_models():
    """モデルクラスを動的にインポート"""
    from database.models import User, LineLog, SearchLog
    return User, LineLog, SearchLog

class LineBotService:
    """LINE Bot用データベースサービス"""

    @staticmethod
    def create_user(
        db: Session,
        line_user_id: str,
        display_name: Optional[str] = None,
        prefecture: Optional[str] = None,
        city: Optional[str] = None,
    ) -> 'User':
        """ユーザー作成"""
        try:
            # 関数内でモデルをインポート
            User, _, _ = get_models()

            print(f"🔍 [LineBotService] ユーザー作成開始: {line_user_id}")
            print(f"🔗 [LineBotService] セッション型: {type(db)}")

            # セッション型の詳細チェック
            if hasattr(db, 'add') and hasattr(db, 'commit'):
                print("✅ [LineBotService] 正常なSessionオブジェクト")
            else:
                print(f"❌ [LineBotService] 不正なオブジェクト型: {type(db)}")
                raise Exception(f"Invalid database session type: {type(db)}")

            user = User(
                line_user_id=line_user_id,
                display_name=display_name,
                prefecture=prefecture,
                city=city
            )
            db.add(user)
            db.commit()
            db.refresh(user)

            print(f"✅ [LineBotService] ユーザー作成成功: {user.id}")
            return user
        except Exception as e:
            print(f"❌ [LineBotService] ユーザー作成エラー: {e}")
            # セッション型チェック
            if hasattr(db, 'rollback'):
                db.rollback()
                print("🔄 [LineBotService] ロールバック実行")
            else:
                print(f"⚠️ [LineBotService] ロールバック不可能: {type(db)}")
            raise e

    @staticmethod
    def get_user_by_line_id(db: Session, line_user_id: str):
        """LINE User IDでユーザー取得"""
        try:
            User, _, _ = get_models()

            print(f"🔍 [Service] ユーザー取得開始: {line_user_id}")
            print(f"🔗 [Service] セッション型: {type(db)}")

            # セッション型チェック
            if not hasattr(db, 'query'):
                print(f"❌ [LineBotService] クエリ実行不可能: {type(db)}")
                raise Exception(f"Invalid database session type: {type(db)}")
            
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
    def get_users(db: Session, skip: int = 0, limit: int = 100) -> List['User']:
        """ユーザー一覧取得"""
        try:
            User, _, _ = get_models()

            print(f"🔍 [LineBotService] ユーザー一覧取得開始: skip={skip}, limit={limit}")
            print(f"🔗 [LineBotService] セッション型: {type(db)}")

            # セッション型チェック
            if not hasattr(db, 'query'):
                print(f"❌ [LineBotService] クエリ実行不可能: {type(db)}")
                return []

            result = db.query(User).offset(skip).limit(limit).all()
            print(f"✅ [Service] ユーザー一覧取得成功: {len(result)}件")
            return result
        except Exception as e:
            print(f"❌ [Service] ユーザー一覧取得エラー: {e}")
            return []
    
    @staticmethod
    def update_user_location(
        db: Session, 
        user_id: int, 
        prefecture: str, 
        city: str
    ) -> Optional['User']:
        """ユーザー位置情報更新"""
        try:
            User, _, _ = get_models()

            print(f"🔍 [LineBotService] ユーザー更新開始: ID={user_id}")

            # セッション型チェック
            if not hasattr(db, 'query'):
                print(f"❌ [LineBotService] クエリ実行不可能: {type(db)}")
                raise Exception(f"Invalid database session type: {type(db)}")

            user = db.query(User).filter(User.id == user_id).first()
            if user:
                user.prefecture = prefecture
                user.city = city
                db.commit()
                db.refresh(user)
                print(f"✅ [LineBotService] ユーザー更新成功: ID={user.id}")
            else:
                print(f"📭 [LineBotService] ユーザー未発見: ID={user_id}")
            return user
        except Exception as e:
            print(f"❌ [LineBotService] データベース更新エラー: {e}")
            if hasattr(db, 'rollback'):
                db.rollback()
                print("🔄 [LineBotService] ロールバック実行")
            return None        

    @staticmethod
    def add_line_log(
        db: Session, 
        user_id: int, 
        message_type: str, 
        send_message: Optional[str] = None,
        receive_message: Optional[str] = None, 
        weather_data: Optional[dict] = None, 
        response_status: str = 'success', 
        error_message: Optional[str] = None,
        processing_time: Optional[float] = None
    ) -> 'LineLog':
        """LINE送信履歴追加"""
        try:
            _, LineLog, _ = get_models()

            print(f"🔍 [LineBotService] ログ追加開始: user_id={user_id}")

            # セッション型チェック
            if not hasattr(db, 'add'):
                print(f"❌ [LineBotService] セッション操作不可能: {type(db)}")
                raise Exception(f"Invalid database session type: {type(db)}")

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
            print(f"❌ [LineBotService] ログ追加エラー: {e}")
            db.rollback()
            print(f"❌ [Service] ログ追加エラー: {e}")
            raise e

    @staticmethod
    def get_user_line_logs(
        db: Session, 
        user_id: int, 
        skip: int = 0, 
        limit: int = 50
    ) -> List['LineLog']:
        """ユーザーのLINE送信履歴取得"""
        try:
            _, LineLog, _ = get_models()

            print(f"🔍 [LineBotService] ログ取得開始: user_id={user_id}")

            # セッション型チェック
            if not hasattr(db, 'query'):
                print(f"❌ [LineBotService] クエリ実行不可能: {type(db)}")
                return []

            result=db.query(LineLog)\
                       .filter(LineLog.user_id == user_id)\
                       .order_by(LineLog.created_at.desc())\
                       .offset(skip)\
                       .limit(limit)\
                       .all()
            print(f"✅ [LineBotService] ログ取得成功: {len(result)}件")
            return result
        except Exception as e:
            print(f"❌ [LineBotService] ログ取得エラー: {e}")
            return []

    @staticmethod
    def add_search_log(
        db: Session, 
        api_name: str, 
        search_query: str, 
        response_code: int,
        is_success: bool, 
        user_id: Optional[int] = None, 
        prefecture: Optional[str] = None,
        city: Optional[str] = None, 
        api_response: Optional[dict] = None, 
        response_time: Optional[float] = None,
        error_details: Optional[str] = None
    ) -> 'SearchLog':
        """検索履歴追加"""
        try:
            _, _, SearchLog = get_models()

            print(f"🔍 [LineBotService] 検索ログ追加開始: api={api_name}")

            # セッション型チェック
            if not hasattr(db, 'add'):
                print(f"❌ [LineBotService] セッション操作不可能: {type(db)}")
                raise Exception(f"Invalid database session type: {type(db)}")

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
            print(f"❌ [LineBotService] 検索ログ追加エラー: {e}")
            db.rollback()
            print("🔄 [LineBotService] ロールバック実行")
            raise e
    
    @staticmethod
    def get_user_search_logs(
        db: Session, 
        user_id: int, 
        skip: int = 0, 
        limit: int = 50
    ) -> List['SearchLog']:
        """ユーザーの検索履歴取得"""
        try:
            _, _, SearchLog = get_models()

            print(f"🔍 [LineBotService] 検索ログ取得開始: user_id={user_id}")
            
            # セッション型チェック
            if not hasattr(db, 'query'):
                print(f"❌ [LineBotService] クエリ実行不可能: {type(db)}")
                return []

            result = db.query(SearchLog)\
                       .filter(SearchLog.user_id == user_id)\
                       .order_by(SearchLog.created_at.desc())\
                       .offset(skip)\
                       .limit(limit)\
                       .all()
            
            print(f"✅ [LineBotService] 検索ログ取得成功: {len(result)}件")
            return result
        except Exception as e:
            print(f"❌ [LineBotService] 検索ログ取得エラー: {e}")
            return []
    
    @staticmethod
    def get_database_stats(db: Session) -> dict:
        """データベース統計情報取得"""
        try:
            User, LineLog, SearchLog = get_models()
            
            print("🔍 [LineBotService] 統計情報取得開始")
            
            # セッション型チェック
            if not hasattr(db, 'query'):
                print(f"❌ [LineBotService] クエリ実行不可能: {type(db)}")
                return {
                    "users": {"total": 0, "active": 0},
                    "line_logs": {"total": 0, "success": 0},
                    "search_logs": {"total": 0, "success": 0}
                }

            # 統計情報を個別に取得（エラー耐性のため）
            stats = {}
            
            try:
                user_total = db.query(User).count()
                user_active = db.query(User).filter(User.is_active == True).count()
                stats["users"] = {"total": user_total, "active": user_active}
                print(f"📊 [LineBotService] ユーザー統計: 総数={user_total}, アクティブ={user_active}")
            except Exception as e:
                print(f"⚠️ [LineBotService] ユーザー統計取得エラー: {e}")
                stats["users"] = {"total": 0, "active": 0}
            
            try:
                log_total = db.query(LineLog).count()
                log_success = db.query(LineLog).filter(LineLog.response_status == "success").count()
                stats["line_logs"] = {"total": log_total, "success": log_success}
                print(f"📊 [LineBotService] ログ統計: 総数={log_total}, 成功={log_success}")
            except Exception as e:
                print(f"⚠️ [LineBotService] ログ統計取得エラー: {e}")
                stats["line_logs"] = {"total": 0, "success": 0}
            
            try:
                search_total = db.query(SearchLog).count()
                search_success = db.query(SearchLog).filter(SearchLog.is_success == True).count()
                stats["search_logs"] = {"total": search_total, "success": search_success}
                print(f"📊 [LineBotService] 検索統計: 総数={search_total}, 成功={search_success}")
            except Exception as e:
                print(f"⚠️ [LineBotService] 検索統計取得エラー: {e}")
                stats["search_logs"] = {"total": 0, "success": 0}
            
            print("✅ [LineBotService] 統計情報取得完了")
            return stats
            
        except Exception as e:
            print(f"❌ [LineBotService] 統計情報取得エラー: {e}")
            return {
                "users": {"total": 0, "active": 0},
                "line_logs": {"total": 0, "success": 0},
                "search_logs": {"total": 0, "success": 0}
            }
    
    @staticmethod
    def health_check(db: Session) -> dict:
        """データベースヘルスチェック"""
        try:
            print("🔍 [LineBotService] ヘルスチェック開始")
            
            # セッション型チェック
            if not hasattr(db, 'execute'):
                return {
                    "status": "unhealthy",
                    "error": f"Invalid session type: {type(db)}",
                    "session_type": str(type(db))
                }
            
            # 基本的な接続テスト
            db.execute("SELECT 1")
            
            # テーブル存在確認
            User, LineLog, SearchLog = get_models()
            
            table_checks = {}
            try:
                user_count = db.query(User).count()
                table_checks["users"] = {"exists": True, "count": user_count}
            except Exception as e:
                table_checks["users"] = {"exists": False, "error": str(e)}
            
            try:
                log_count = db.query(LineLog).count()
                table_checks["line_logs"] = {"exists": True, "count": log_count}
            except Exception as e:
                table_checks["line_logs"] = {"exists": False, "error": str(e)}
            
            try:
                search_count = db.query(SearchLog).count()
                table_checks["search_logs"] = {"exists": True, "count": search_count}
            except Exception as e:
                table_checks["search_logs"] = {"exists": False, "error": str(e)}
            
            print("✅ [LineBotService] ヘルスチェック完了")
            return {
                "status": "healthy",
                "session_type": str(type(db)),
                "tables": table_checks
            }
            
        except Exception as e:
            print(f"❌ [LineBotService] ヘルスチェックエラー: {e}")
            return {
                "status": "unhealthy",
                "error": str(e),
                "session_type": str(type(db))
            }