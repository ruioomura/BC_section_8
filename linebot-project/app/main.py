# TODO: チームに共有後コメントアウト削除
# CHANGED: Depends,HTTPException挿入
from fastapi import FastAPI, Depends, HTTPException

# CHANGED: 挿入
from sqlalchemy.orm import Session

# CHANGED: 挿入
from database.models import database_manager, get_database
from database.database import WeatherBotService

# CHANGED: 挿入, REVIEW: app/api/routes.py追加して動作確認
from api.routes import router

# CHANGED: 挿入
import sys
# CHANGED: 挿入
import os

from dotenv import load_dotenv
from routers import health, webhook  # ルーターをインポート

# パス設定
sys.path.append('/app')

try:
    from database.models import database_manager, get_database
    from database.database import WeatherBotService
    from api.routes import router
except ImportError as e:
    print(f"❌ インポートエラー: {e}")
    # インポートエラーでも起動を続行
    router = None

# NOTE: (るい)学習用→まとめたら削除
# データベース初期化
try:
    database_manager.create_tables()
    print("✅ データベース初期化成功")
except Exception as e:
    print(f"⚠️ データベース初期化エラー: {e}")

load_dotenv()

app = FastAPI(
    title="LINE Bot with OpenAI",
    version="1.0.0",
    description="侍として会話する LINE Bot",
    # REVIEW: version="1.0.0" を挿入するか   
)

# NOTE: (るい)学習用→まとめたら削除
# ルーター追加（エラーハンドリング付き）
if router:
    app.include_router(router, prefix="/api/v1")
    print("✅ ルーター追加成功")
else:
    print("⚠️ ルーター追加失敗")
app.include_router(health.router, tags=["health"])
app.include_router(webhook.router, tags=["webhook"])

# CHANGED: 挿入（るい）
@app.on_event("startup")
async def startup_event():
    """アプリ起動時に実行される処理"""
    print("🚀 Weather Bot APIが起動しました")
    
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
        "endpoints": {"health": "/health", "webhook": "/webhook", "docs": "/docs"},
        # TODO: "version": "1.0.0"を追加
    }

@app.get("/health")
async def health_check(db: Session = Depends(get_database)):
    """データベース接続確認付きヘルスチェック"""
    try:
        db.execute("SELECT 1")  # 簡単なクエリでDB接続確認
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database connection failed: {str(e)}")

