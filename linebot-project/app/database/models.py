# TODO: チームに共有後コメントアウト削除
import os
from datetime import datetime, timezone
from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Text,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    func,
    CheckConstraint
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
from dotenv import load_dotenv
import traceback

# 環境変数読み込み
load_dotenv()
Base = declarative_base()

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    line_user_id = Column(String(255), nullable=False, unique=True)
    display_name = Column(String(255))
    prefecture = Column(String(100))
    city = Column(String(100))
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, nullable=False, default=datetime.now)
    updated_at = Column(DateTime, nullable=False, default=func.now(), onupdate=func.now())
    last_accessed_at = Column(DateTime)

    #NOTE: ✅正しいリレーションシップ
    line_logs = relationship(
        "LineLog", 
        back_populates="user", 
        cascade="all, delete-orphan"
    )
    search_logs = relationship(
        "SearchLog", 
        back_populates="user"
    )
    conversations = relationship(
        "Conversation", 
        back_populates="user", 
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        """FastAPI レスポンス用辞書変換"""
        return {
            "id": self.id,
            "line_user_id": self.line_user_id,
            "display_name": self.display_name,
            "prefecture": self.prefecture,
            "city": self.city,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "last_accessed_at": self.last_accessed_at.isoformat() if self.last_accessed_at else None,
        }
    
class LineLog(Base):
    __tablename__ = 'line_logs'

    log_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    message_type = Column(String(50))
    send_message = Column(Text)
    receive_message = Column(Text)
    weather_data = Column(Text)
    response_status = Column(String(20))
    error_message = Column(Text)
    processing_time = Column(Float)
    created_at = Column(DateTime, nullable=False, default=datetime.now(timezone.utc))
    
    # NOTE: LineLog固有のリレーションシップ
    user = relationship("User", back_populates="line_logs")

    def to_dict(self):
        """API レスポンス用辞書変換"""
        return {
            "user_id": self.user_id,
            "title": self.title,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "ended_at": self.ended_at.isoformat() if self.ended_at else None,
            "last_activity_at": self.last_activity_at.isoformat() if self.last_activity_at else None,
            "is_active": self.is_active,
            "message_count": self.message_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class SearchLog(Base):
    __tablename__ = "search_logs"

    search_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"))
    api_name = Column(String(100))
    search_query = Column(String(500))
    prefecture = Column(String(100))
    city = Column(String(100))
    api_response = Column(Text)  # JSON形式
    response_code = Column(Integer)
    response_time = Column(Float)
    is_success = Column(Boolean, nullable=False, default=False)
    error_details = Column(Text)
    created_at = Column(DateTime, nullable=False, default=func.now())

    # NOTE: リレーションシップ
    user = relationship("User", back_populates="search_logs")

class Conversation(Base):
    """会話セッション管理テーブル（新規）"""
    __tablename__ = "conversations"

    # === 主キー ===
    conversation_id = Column(Integer, primary_key=True, autoincrement=True)
   
    # === 外部キー ===
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="ユーザーテーブルへの外部キー")

    # === 会話メタデータ ===
    title = Column(
        String(255),
        comment="会話のタイトル（自動生成または手動設定）"
    )

    # === 時刻管理 ===
    started_at = Column(
        DateTime, 
        nullable=False, 
        default=datetime.now,
        comment="会話開始日時"
    )
    ended_at = Column(
        DateTime,
        comment="会話終了日時（NULLの場合はアクティブ）"
    )
    last_activity_at = Column(
        DateTime, 
        default=func.now(),
        onupdate=func.now(),
        comment="最後の活動日時（メッセージ送信時に更新）"
    )

    # === ステータス管理 ===
    is_active = Column(
        Boolean, 
        nullable=False, 
        default=True,
        comment="会話がアクティブかどうか"
    )

    # === 統計情報 ===
    message_count = Column(
        Integer, 
        default=0,
        comment="この会話に含まれるメッセージ数"
    )

    # === システム管理 ===
    created_at = Column(
        DateTime, 
        nullable=False, 
        default=datetime.now,
        comment="レコード作成日時"
    )
    updated_at = Column(
        DateTime, 
        nullable=False, 
        default=func.now(), 
        onupdate=func.now(),
        comment="レコード更新日時"
    )    
    
    # === リレーションシップ ===
    user = relationship("User", back_populates="conversations")
    messages = relationship(
        "ConversationMessage", 
        back_populates="conversation", 
        cascade="all, delete-orphan",
        order_by="ConversationMessage.sequence_number"
    )

    def to_dict(self):
        """API レスポンス用辞書変換"""
        return {
            "conversation_id": self.conversation_id,
            "user_id": self.user_id,
            "title": self.title,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "ended_at": self.ended_at.isoformat() if self.ended_at else None,
            "last_activity_at": self.last_activity_at.isoformat() if self.last_activity_at else None,
            "is_active": self.is_active,
            "message_count": self.message_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def get_summary(self):
        """会話概要取得"""
        return {
            "conversation_id": self.conversation_id,
            "title": self.title or f"会話 #{self.conversation_id}",
            "message_count": self.message_count,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "last_activity": self.last_activity_at.isoformat() if self.last_activity_at else None,
            "is_active": self.is_active
        }

class ConversationMessage(Base):
    """会話メッセージ管理テーブル（新規）"""
    __tablename__ = "conversation_messages"
    
    # 主キー
    message_id = Column(Integer, primary_key=True, autoincrement=True)

    # 外部キー
    conversation_id = Column(
        Integer, 
        ForeignKey("conversations.conversation_id", ondelete="CASCADE"), 
        nullable=False
    )

    # NOTE: 追加: 欠けていた重要フィールド
    sequence_number = Column(Integer, nullable=False)
    role = Column(String(20), nullable=False)
    content = Column(Text, nullable=False)
    message_metadata = Column(Text, comment="JSON形式のメタデータ")
    processing_time = Column(Float)
    created_at = Column(DateTime, nullable=False, default=datetime.now)

    # 制約
    __table_args__ = (
        CheckConstraint("role IN ('user', 'assistant', 'system')", name='ck_conversation_message_role'),
    )
    
    # NOTE: リレーションシップ
    conversation = relationship("Conversation", back_populates="messages")

    def to_dict(self):
        """API レスポンス用辞書変換"""
        import json
        
        metadata_dict = None
        if self.message_metadata:
            try:
                metadata_dict = json.loads(self.metadata)
            except json.JSONDecodeError:
                metadata_dict = {"raw": self.metadata}

        return {
            "message_id": self.message_id,
            "conversation_id": self.conversation_id,
            "sequence_number": self.sequence_number,
            "role": self.role,
            "content": self.content,
            "metadata": metadata_dict,
            "processing_time": self.processing_time,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

# データベースエンジンとセッション管理

class DatabaseManager:
    def __init__(self):
        self.database_url = os.getenv('DATABASE_URL', 'sqlite:///data/linebot.db')
        
        # データディレクトリの作成
        if self.database_url.startswith('sqlite:///'):
            db_path = self.database_url.replace('sqlite:///', '')
            db_dir = os.path.dirname(db_path)
            if db_dir and not os.path.exists(db_dir):
                os.makedirs(db_dir, exist_ok=True)
                print(f"✅ データディレクトリ作成: {db_dir}")

        # エンジン作成
        try:
            self.engine = create_engine(
                self.database_url,
                echo=os.getenv('SQL_ECHO', 'False').lower() == 'true',
                pool_pre_ping=True
            )
            print(f"✅ データベースエンジン作成成功: {self.database_url}")
        except Exception as e:
            print(f"❌ データベースエンジン作成エラー: {e}")
            raise

        # セッションファクトリー
        self.SessionLocal = sessionmaker(
            autocommit=False, autoflush=False, bind=self.engine
        )

        # SQLite用設定
        if self.database_url.startswith("sqlite"):
            from sqlalchemy import event

            @event.listens_for(self.engine, "connect")
            def set_sqlite_pragma(dbapi_connection, connection_record):
                cursor = dbapi_connection.cursor()
                cursor.execute("PRAGMA foreign_keys=ON")
                cursor.execute("PRAGMA journal_mode=WAL")
                cursor.close()
    
    def create_tables(self):
        """テーブル作成"""
        try:
            Base.metadata.create_all(bind=self.engine)
            print("✅ データベーステーブルが作成されました")
            return True
        except Exception as e:
            print(f"❌ テーブル作成エラー: {e}")
            return False
    
    def get_db(self):
        """FastAPI依存性注入用のデータベースセッション"""
        db = self.SessionLocal()
        try:
            yield db
        finally:
            db.close()

    def get_session(self):
        """直接セッション取得（サービス層用）"""
        return self.SessionLocal()

# グローバルインスタンス
database_manager = None

try:
        database_manager = DatabaseManager()
        print("✅ DatabaseManager初期化成功")

        # データベーステーブル作成
        if database_manager.create_tables():
            print("✅ データベーステーブル作成成功")
        else:
            print("⚠️ データベーステーブル作成で問題が発生")

except Exception as e:
        print(f"❌ DatabaseManager初期化失敗: {e}")
        database_manager = None
        print(f"📋 詳細エラー: {traceback.format_exc()}")

    # FastAPI用の依存性注入関数
def get_database():
    """データベースセッション取得"""
    if not database_manager:
        raise Exception("DatabaseManager is not initialized")

    db = database_manager.SessionLocal()
    try:
        yield db
    finally:
        db.close() 

    # モデル取得用ヘルパー関数
def get_models():
    """モデルクラスを返す（循環インポート回避）"""
    return User, LineLog, SearchLog, Conversation, ConversationMessage

    # メイン実行時の初期化
if __name__ == "__main__":
        print("🚀 データベースを初期化中...")

        if database_manager and database_manager.create_tables():
                print("✅ データベース初期化完了")
        else:
                print("❌ データベース初期化失敗")
                exit(1)
