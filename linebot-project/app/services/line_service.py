import logging
from app.services.openai_service import openai_service

logger = logging.getLogger(__name__)

async def handle_line_message(user_id: str, user_message: str) -> str:
    """
    LINEからのメッセージを処理して、OpenAIの応答を返す

    Args:
        user_id (str): LINEユーザーのID
        user_message (str): ユーザーの送信メッセージ

    Returns:
        str: OpenAIからの応答
    """
    try:
        # OpenAIサービスを使って侍風の応答を取得
        response = await openai_service.get_samurai_response_with_context(
            user_id=user_id,
            message=user_message
        )
        return response

    except Exception as e:
        logger.error(f"Error handling message from {user_id}: {e}")
        return "申し訳ござらぬ。返答に失敗したでござる。"