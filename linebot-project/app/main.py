# TODO: チームに共有後コメントアウト削除
# CHANGED: Depends,HTTPException挿入
from fastapi import FastAPI, Depends, HTTPException

# CHANGED: 挿入
from sqlalchemy.orm import Session
# CHANGED: 挿入, REVIEW: app/api/routes.py追加して動作確認

# CHANGED: 挿入
import sys
# CHANGED: 挿入
import os

from dotenv import load_dotenv


# パス設定
sys.path.append('/app')

# データベース関連のインポート
try:
    from database.models import database_manager, get_database
    print("✅ データベースモデルインポート成功")
except ImportError as e:
    print(f"❌ データベース・API関連のインポートエラー: {e}")
    database_manager = None

# API関連のインポート（遅延インポート）
api_router = None
try:
    from api.routes import router as api_router
    print("✅ API関連のインポート成功")
except ImportError as e:
    print(f"❌ API関連のインポートエラー: {e}")

# ルーター関連のインポート
health = None
webhook = None
try:
    from routers import health, webhook
    print("✅ ルーター関連のインポート成功")
except ImportError as e:
    print(f"❌ ルーター関連のインポートエラー: {e}")

# NOTE: (るい)学習用→まとめたら削除
# データベース初期化
if database_manager:
    try:
        database_manager.create_tables()
        print("✅ データベース初期化成功")
    except Exception as e:
        print(f"⚠️ データベース初期化エラー: {e}")

# FastAPIアプリケーション初期化
app = FastAPI(
    title="LINE Bot with OpenAI",
    version="1.0.0",
    description="侍として会話する LINE Bot",
)

# NOTE: (るい)学習用→まとめたら削除
# ルーター追加（エラーハンドリング付き）
if api_router:
    app.include_router(api_router, prefix="/api/v1")
    print("✅ ルーター追加成功")
else:
    print("⚠️ ルーター追加失敗")

if health:
    app.include_router(health.router, tags=["health"])
    print("✅ ヘルスチェックルーター追加成功")
else:
    print("⚠️ ヘルスチェックルーター追加失敗")

if webhook:
    app.include_router(webhook.router, tags=["webhook"])
    print("✅ ウェブフックルーター追加成功")
else:
    print("⚠️ ウェブフックルーター追加失敗")

# CHANGED: 挿入（るい）
@app.on_event("startup")
async def startup_event():
    """アプリ起動時に実行される処理"""
    print("🚀 Line Bot API が起動しました")
    
    # 開発環境でサンプルデータ投入
    if os.getenv("LOAD_SAMPLE_DATA", "false").lower() == "true":
        try:
            from database.sample_data import insert_sample_data
            insert_sample_data()
            print("📝 サンプルデータを投入しました")
        except Exception as e:
            print(f"⚠️ サンプルデータ投入エラー: {e}")

# CHANGED: def root("/")→async def root()（るい）
# ルートエンドポイント
@app.get("/")
async def root():
    """基本的なヘルスチェック"""
    return {
        "message": "LINE Bot with OpenAI Samurai is running!",
        "status": "healthy",
        "version": "1.0.0",
        "endpoints": {
            "docs": "/docs",
            "health": "/health",
            "webhook": "/webhook",
            "api": "/api/v1"
        }
    }

@app.get("/health")
async def health_check():
    """基本的なヘルスチェック"""
    if database_manager:
        try:
            # データベース接続テスト
            session_gen = database_manager.get_db()
            session = next(session_gen)
            session.execute("SELECT 1")
            session.close()
            return {"status": "healthy", "database": "connected"}
        except Exception as e:
            return {"status": "unhealthy", "database": "disconnected", "error": str(e)}
    else:
        return {"status": "unhealthy", "database": "not_initialized"}

# デバッグ用エンドポイント
@app.get("/debug")
async def debug_info():
    """デバッグ情報"""
    return {
        "python_path": sys.path,
        "current_dir": os.getcwd(),
        "modules_loaded": {
            "api_router": api_router is not None,
            "database_manager": database_manager is not None,
            "health_router": health is not None,
            "webhook_router": webhook is not None
        },
        "environment_vars": {
            "DATABASE_URL": os.getenv("DATABASE_URL"),
            "ENVIRONMENT": os.getenv("ENVIRONMENT"),
            "LOAD_SAMPLE_DATA": os.getenv("LOAD_SAMPLE_DATA")
        }
    }

