# TODO: チームに共有後コメントアウト削除
# CHANGED: Depends,HTTPException挿入
from fastapi import FastAPI, Depends, HTTPException

# CHANGED: 挿入
from sqlalchemy.orm import Session

# CHANGED: 挿入
import sys
import os
from dotenv import load_dotenv

# パス設定
sys.path.append('/app')
sys.path.append('/app/app') 

# データベース関連のインポート
try:
    from database.models import database_manager, get_database
    print("✅ データベースモデルインポート成功")
except ImportError as e:
    print(f"❌ データベース・API関連のインポートエラー: {e}")
    database_manager = None

# API関連のインポート（遅延インポート）
api_router = None
chat_router = None  # ← 追加！
try:
    from api.routes import router as api_router, chat_router  # ← 修正！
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

# ルーター追加（エラーハンドリング付き）
if api_router:
    app.include_router(api_router, prefix="/api/v1")
    if chat_router:
        app.include_router(chat_router, prefix="/api/v1/chat", tags=["Chat"])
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

# アプリ起動時の処理
@app.on_event("startup")
async def startup_event():
    """アプリ起動時に実行される処理"""
    print("🚀 Line Bot API が起動しました")

    if os.getenv("LOAD_SAMPLE_DATA", "false").lower() == "true":
        try:
            from database.sample_data import insert_sample_data
            insert_sample_data()
            print("📝 サンプルデータを投入しました")
        except Exception as e:
            print(f"⚠️ サンプルデータ投入エラー: {e}")

# ルートエンドポイント
@app.get("/")
async def root():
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

# ヘルスチェックエンドポイント
@app.get("/health")
async def health_check():
    if database_manager:
        try:
            session_gen = database_manager.get_db()
            session = next(session_gen)
            session.execute("SELECT 1")
            session.close()
            return {"status": "healthy", "database": "connected"}
        except Exception as e:
            return {"status": "unhealthy", "database": "disconnected", "error": str(e)}
    else:
        return {"status": "unhealthy", "database": "not_initialized"}

# デバッグ用
@app.get("/debug")
async def debug_info():
    return {
        "python_path": sys.path,
        "current_dir": os.getcwd(),
        "modules_loaded": {
            "api_router": api_router is not None,
            "chat_router": chat_router is not None,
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