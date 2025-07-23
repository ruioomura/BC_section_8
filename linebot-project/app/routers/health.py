from fastapi import APIRouter
from app.services.openai_service import openai_service

router = APIRouter()

@router.get("/health")
async def health_check():
    """ヘルスチェックエンドポイント"""
    health_status = {
        "status": "healthy",
        "service": "LINE Bot with OpenAI"
    }

    # OpenAI接続確認
    try:
        # 簡単なテスト
        test_response = openai_service.get_samurai_response("テスト")
        health_status["openai"] = "connected"
    except Exception as e:
        health_status["openai"] = f"error: {str(e)}"
        health_status["status"] = "degraded"

    return health_status