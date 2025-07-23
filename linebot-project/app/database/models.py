# TODO: チームに共有後コメントアウト削除
import os
import sys
from sqlalchemy.orm import declarative_base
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
)

from sqlalchemy.orm import relationship, sessionmaker
from datetime import datetime, timezone
from dotenv import load_dotenv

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

    # リレーションシップ
    line_logs = relationship(
        "LineLog", back_populates="user", cascade="all, delete-orphan"
    )
    search_logs = relationship("SearchLog", back_populates="user")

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
            "last_accessed_at": self.last_accessed_at.isoformat()
            if self.last_accessed_at
            else None,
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

    # リレーションシップ
    user = relationship("User", back_populates="line_logs")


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

    # リレーションシップ
    user = relationship("User", back_populates="search_logs")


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
        # TODO: （るい）学習用→まとめたら削除
        # NOTE: データベースとの接続を管理するSQLAlchemyのコアコンポーネント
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
try:
    database_manager = DatabaseManager()
    print("✅ DatabaseManager初期化成功")
except Exception as e:
    print(f"❌ DatabaseManager初期化失敗: {e}")
    database_manager = None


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


if __name__ == "__main__":
    # データベース初期化
    print("🚀 データベースを初期化中...")

    if database_manager and database_manager.create_tables():
        print("✅ データベース初期化完了")
    else:
        print("❌ データベース初期化失敗")
        exit(1)
