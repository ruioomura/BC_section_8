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
import os

from dotenv import load_dotenv
from routers import health, webhook  # ルーターをインポート

# データベース初期化
database_manager.create_tables()

load_dotenv()

app = FastAPI(
    title="LINE Bot with OpenAI",
    version="1.0.0",
    description="侍として会話する LINE Bot",
    #REVIEW: version="1.0.0"を挿入するか
)

# ルーターを登録
app.include_router(health.router, tags=["health"])
app.include_router(webhook.router, tags=["webhook"])


# ルートエンドポイント
@app.get("/")
def root():
    return {
        "message": "LINE Bot with OpenAI Samurai is running!",
        "endpoints": {"health": "/health", "webhook": "/webhook", "docs": "/docs"},
    }
