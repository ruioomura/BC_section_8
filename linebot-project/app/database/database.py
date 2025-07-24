# TODO: チームに共有後コメントアウト削除
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from typing import Optional, List, Dict, TYPE_CHECKING
from datetime import datetime, timedelta
import json
# モデルインポート
from database.models import get_models
# または直接インポート（推奨）
from database.models import User, LineLog, SearchLog, Conversation, ConversationMessage

# 型チェック時のみインポート（実行時は循環インポートを回避）
if TYPE_CHECKING:
    from database.models import User, LineLog, SearchLog, Conversation, ConversationMessage

# 実行時のモデル取得
def get_models():
    """実行時にモデルクラスを動的にインポート"""
    from database.models import User, LineLog, SearchLog, Conversation, ConversationMessage
    return User, LineLog, SearchLog, Conversation, ConversationMessage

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
            User, _, _, _, _ = get_models()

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
            User, _, _, _, _ = get_models()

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
            User, _, _, _, _ = get_models()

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
    
    @staticmethod
    def get_chat_history_by_user_id(
        db: Session,
        user_id: int,
        limit: int = 50,
        offset: int = 0,
        message_type_filter:Optional[str] = None,
    ) -> List['LineLog']:
        """ユーザーのチャット履歴取得"""
        try:
            _, LineLog, _ = get_models()

            print(f"🔍 [LineBotService] チャット履歴取得開始: user_id={user_id}")

            if not hasattr(db, 'query'):
                print(f"❌ [LineBotService] クエリ実行不可能: {type(db)}")
                return []

            # NOTE: 基本query
            query = db.query(LineLog).filter(LineLog.user_id == user_id)

            # NOTE* メッセージタイプでのフィルター
            if message_type_filter:
                query = query.filter(LineLog.message_type == message_type_filter)

            # NOTE: 時系列順に取得（新しい順）
            result = query.order_by(LineLog.created_at.desc())\
                .offset(offset)\
                .limit(limit)\
                .all()
            
            print(f"✅ [LineBotService] チャット履歴取得成功: {len(result)}件")
            return result

        except Exception as e:
            print(f"❌ [LineBotService] チャット履歴取得エラー: {e}")
            return []

    @staticmethod
    def get_chat_history_by_line_id(
        db: Session,
        line_user_id: str,
        limit: int = 50,
        offset: int = 0,
        message_type_filter: Optional[str] = None,
    ) -> List['LineLog']:
        """LINE User IDでのチャット履歴取得"""
        try:
            
            print(f"🔍 [LineBotService] チャット履歴取得開始: {line_user_id}")

            if not hasattr(db, 'query'):
                print(f"❌ [LineBotService] クエリ実行不可能: {type(db)}")
                return []
            
            # NOTE: ユーザー取得
            user = db.query(User).filter(User.line_user_id == line_user_id).first()
            if not user:
                print(f"📭 [LineBotService] ユーザーが見つかりません: {line_user_id}")
                return []

            # NOTE: チャット履歴取得
            return LineBotService.get_chat_history_by_user_id(
                db=db,
                user_id=user.id,
                limit=limit,
                offset=offset,
                message_type_filter=message_type_filter
            )

        except Exception as e:
            print(f"❌ [LineBotService] チャット履歴取得エラー: {e}")
            return []

    @staticmethod
    def get_conversation_summary(
        db:Session,
        line_user_id: str,
        days: int = 7,
    ) -> dict:
        """会話統計情報を取得"""
        try:
            from datetime import datetime, timedelta
            
            if not hasattr(db, 'query'):
                return {"error": "Invalid database session"}

            user = db.query(User).filter(User.line_user_id == line_user_id).first()
            if not user:
                return{"error":"User not found"}

            # NOTE: 期間設定
            start_date = datetime.now() - timedelta(days=days)

            # NOTE: 統計取得
            total_messages = db.query(LineLog)\
                .filter(LineLog.user_id == user.id)\
                .filter(LineLog.created_at >= start_date)\
                .count()

            success_messages = db.query(LineLog)\
                .filter(LineLog.user_id == user.id)\
                .filter(LineLog.created_at >= start_date)\
                .filter(LineLog.response_status == "success")\
                .count()
            
            # NOTE: メッセージタイプ別統計
            from sqlalchemy import func
            message_types = db.query(LineLog.message_type, func.count(LineLog.log_id))\
                .filter(LineLog.user_id == user.id)\
                .filter(LineLog.created_at >= start_date)\
                .group_by(LineLog.message_type)\
                .all()

            return {
                "user_id": user.id,
                "user_name": user.display_name,
                "period_days": days,
                "total_messates": total_messages,
                "success_messages": success_messages,
                "success_rate": round((success_messages / total_messages) * 100, 2) if total_messages > 0 else 0,
                "message_types": {msg_type:count for msg_type, count in message_types}
            }

        except Exception as e:
                print(f"❌ [LineBotService] 会話統計情報取得エラー: {e}")
                return {"error": str(e)}

    @staticmethod
    def search_chat_messages(
        db:Session,
        line_user_id: str,
        keyword: str,
        limit: int = 20,
    ) ->List['LineLog']:
        """キーワードでチャット履歴を検索"""

        try:
            from sqlalchemy import or_
                    
            if not hasattr(db, 'query'):
                print(f"❌ [LineBotService] クエリ実行不可能: {type(db)}")
                return []

            user = db.query(User).filter(User.line_user_id == line_user_id).first()
            if not user:
                print(f"📭 [LineBotService] ユーザーが見つかりません: {line_user_id}")
                return []

            # NOTE: キーワード検索（送信・受信メッセージの両方を対象）
            result = db.query(LineLog)\
                  .filter(LineLog.user_id == user.id)\
                  .filter(
                      or_(
                          LineLog.send_message.contains(keyword),
                          LineLog.receive_message.contains(keyword)
                      )
                  )\
                  .order_by(LineLog.created_at.desc())\
                  .limit(limit)\
                  .all()
        
            print(f"🔍 [Service] キーワード検索完了: '{keyword}' -> {len(result)}件")
            return result
        
        except Exception as e:
            print(f"❌ [Service] チャット履歴検索エラー: {e}")
            return []

class ConversationService:
    """会話セッション管理サービス"""

    @staticmethod
    def start_conversation(
        db: Session,
        user_id: int,
        title: Optional[str] = None
    ) -> 'Conversation':
        """新しい会話セッションを開始"""
        try:
            User, _, _, Conversation, _ = get_models()
            
            print(f"🚀 [ConversationService] 新しい会話開始: user_id={user_id}")
            
            if not hasattr(db, 'add'):
                raise Exception(f"Invalid database session type: {type(db)}")
            
            # ユーザー存在確認
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                raise Exception(f"User not found: {user_id}")
            
            # アクティブな会話があれば終了
            active_conversation = db.query(Conversation)\
                                   .filter(Conversation.user_id == user_id)\
                                   .filter(Conversation.is_active == True)\
                                   .first()
            
            if active_conversation:
                print(f"ℹ️  既存のアクティブ会話を終了: {active_conversation.conversation_id}")
                active_conversation.is_active = False
                active_conversation.ended_at = datetime.now()
            
            # 新しい会話作成
            conversation = Conversation(
                user_id=user_id,
                title=title or f"会話 {datetime.now().strftime('%Y-%m-%d %H:%M')}",
                is_active=True
            )
            
            db.add(conversation)
            db.commit()
            db.refresh(conversation)
            
            print(f"✅ [ConversationService] 会話開始完了: conversation_id={conversation.conversation_id}")
            return conversation
            
        except Exception as e:
            print(f"❌ [ConversationService] 会話開始エラー: {e}")
            if hasattr(db, 'rollback'):
                db.rollback()
            raise e

    @staticmethod
    def add_message(
        db: Session,
        conversation_id: int,
        role: str,
        content: str,
        metadata: Optional[dict] = None,
        processing_time: Optional[float] = None
    ) -> 'ConversationMessage':
        """会話にメッセージを追加"""
        try:
            import json
            _, _, _, Conversation, ConversationMessage = get_models()
            
            print(f"📝 [ConversationService] メッセージ追加: conversation_id={conversation_id}, role={role}")
            
            if not hasattr(db, 'add'):
                raise Exception(f"Invalid database session type: {type(db)}")
            
            # 会話存在確認
            conversation = db.query(Conversation)\
                           .filter(Conversation.conversation_id == conversation_id)\
                           .first()
            
            if not conversation:
                raise Exception(f"Conversation not found: {conversation_id}")
            
            # 次のシーケンス番号取得
            last_sequence = db.query(ConversationMessage.sequence_number)\
                             .filter(ConversationMessage.conversation_id == conversation_id)\
                             .order_by(ConversationMessage.sequence_number.desc())\
                             .first()
            
            next_sequence = (last_sequence[0] + 1) if last_sequence else 1
            
            # メッセージ作成
            message = ConversationMessage(
                conversation_id=conversation_id,
                sequence_number=next_sequence,
                role=role,
                content=content,
                message_metadata=json.dumps(metadata) if metadata else None,
                processing_time=processing_time
            )
            
            db.add(message)
            
            # 会話情報更新
            conversation.message_count = db.query(ConversationMessage)\
                                          .filter(ConversationMessage.conversation_id == conversation_id)\
                                          .count() + 1
            conversation.last_activity_at = datetime.now()
            conversation.updated_at = datetime.now()
            
            db.commit()
            db.refresh(message)
            
            print(f"✅ [ConversationService] メッセージ追加完了: message_id={message.message_id}")
            return message
            
        except Exception as e:
            print(f"❌ [ConversationService] メッセージ追加エラー: {e}")
            if hasattr(db, 'rollback'):
                db.rollback()
            raise e

    @staticmethod
    def get_conversation_history(
        db: Session,
        conversation_id: int,
        limit: Optional[int] = None
    ) -> List['ConversationMessage']:
        """会話履歴取得（文脈保持）"""
        try:
            _, _, _, _, ConversationMessage = get_models()
            
            print(f"🔍 [ConversationService] 会話履歴取得: conversation_id={conversation_id}")
            
            if not hasattr(db, 'query'):
                raise Exception(f"Invalid database session type: {type(db)}")
            
            query = db.query(ConversationMessage)\
                     .filter(ConversationMessage.conversation_id == conversation_id)\
                     .order_by(ConversationMessage.sequence_number)
            
            if limit:
                query = query.limit(limit)
            
            messages = query.all()
            
            print(f"✅ [ConversationService] 会話履歴取得完了: {len(messages)}件")
            return messages
            
        except Exception as e:
            print(f"❌ [ConversationService] 会話履歴取得エラー: {e}")
            return []

    @staticmethod
    def get_user_conversations(
        db: Session,
        user_id: int,
        limit: int = 10,
        offset: int = 0,
        include_inactive: bool = False
    ) -> List['Conversation']:
        """ユーザーの会話一覧取得"""
        try:
            _, _, _, Conversation, _ = get_models()
            
            print(f"🔍 [ConversationService] ユーザー会話一覧取得: user_id={user_id}")
            
            if not hasattr(db, 'query'):
                raise Exception(f"Invalid database session type: {type(db)}")
            
            query = db.query(Conversation).filter(Conversation.user_id == user_id)
            
            if not include_inactive:
                query = query.filter(Conversation.is_active == True)
            
            conversations = query.order_by(Conversation.last_activity_at.desc())\
                                .offset(offset)\
                                .limit(limit)\
                                .all()
            
            print(f"✅ [ConversationService] ユーザー会話一覧取得完了: {len(conversations)}件")
            return conversations
            
        except Exception as e:
            print(f"❌ [ConversationService] ユーザー会話一覧取得エラー: {e}")
            return []

    @staticmethod
    def end_conversation(
        db: Session,
        conversation_id: int
    ) -> bool:
        """会話セッション終了"""
        try:
            _, _, _, Conversation, _ = get_models()
            
            print(f"🔚 [ConversationService] 会話終了: conversation_id={conversation_id}")
            
            if not hasattr(db, 'query'):
                raise Exception(f"Invalid database session type: {type(db)}")
            
            conversation = db.query(Conversation)\
                           .filter(Conversation.conversation_id == conversation_id)\
                           .first()
            
            if not conversation:
                print(f"⚠️  会話が見つかりません: {conversation_id}")
                return False
            
            conversation.is_active = False
            conversation.ended_at = datetime.now()
            conversation.updated_at = datetime.now()
            
            db.commit()
            
            print(f"✅ [ConversationService] 会話終了完了: conversation_id={conversation_id}")
            return True
            
        except Exception as e:
            print(f"❌ [ConversationService] 会話終了エラー: {e}")
            if hasattr(db, 'rollback'):
                db.rollback()
            return False

    @staticmethod
    def get_conversation_context(
        db: Session,
        conversation_id: int,
        context_length: int = 10
    ) -> List[Dict[str, str]]:  # より具体的な型ヒント
        """AI用の会話文脈取得"""
        try:
            messages = ConversationService.get_conversation_history(
                db=db,
                conversation_id=conversation_id,
                limit=context_length
            )
            
            # OpenAI Chat Completions API形式に変換
            context = []
            for msg in messages:
                context.append({
                    "role": msg.role,
                    "content": msg.content
                })
            
            print(f"🧠 [ConversationService] 文脈取得完了: {len(context)}件のメッセージ")
            return context
            
        except Exception as e:
            print(f"❌ [ConversationService] 文脈取得エラー: {e}")
            return []
