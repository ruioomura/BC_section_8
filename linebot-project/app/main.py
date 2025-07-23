from fastapi import FastAPI
from dotenv import load_dotenv
from app.routers import health, webhook  # ルーターをインポート

load_dotenv()

app = FastAPI(
    title="LINE Bot with OpenAI",
    version="1.0.0",
    description="侍として会話する LINE Bot"
)

# ルーターを登録
app.include_router(health.router, tags=["health"])
app.include_router(webhook.router, tags=["webhook"])

# ルートエンドポイント
@app.get("/")
def root():
    return {
        "message": "LINE Bot with OpenAI Samurai is running!",
        "endpoints": {
            "health": "/health",
            "webhook": "/webhook",
            "docs": "/docs"
        }
    }