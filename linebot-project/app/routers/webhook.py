from fastapi import APIRouter, Request, HTTPException
from linebot import LineBotApi, WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import MessageEvent, TextMessage, TextSendMessage
import logging
import asyncio
from concurrent.futures import ThreadPoolExecutor

from config import settings
from services.openai_service import openai_service
from services.command_handler import handle_command

logger = logging.getLogger(__name__)
router = APIRouter()

line_bot_api = LineBotApi(settings.LINE_CHANNEL_ACCESS_TOKEN)
handler = WebhookHandler(settings.LINE_CHANNEL_SECRET)

# スレッドプールエグゼキューター
executor = ThreadPoolExecutor(max_workers=5)

def is_valid_message(message: str) -> bool:
    """メッセージの妥当性をチェック"""
    # 空文字やNoneでないかチェック
    if not message or len(message.strip()) == 0:
        return False
    
    # NGワードチェック（必要に応じて追加）
    # ng_words = ["NGワード1", "NGワード2"]
    # for ng_word in ng_words:
    #     if ng_word in message:
    #         return False
    
    return True
    
async def get_ai_response_wrapper(user_message: str, user_id: str):
    """非同期関数のラッパー"""
    return await openai_service.get_samurai_response_with_memory(
        user_message=user_message,
        user_id=user_id
    )

@router.post("/webhook")
async def webhook(request: Request):
    """LINE Webhook エンドポイント"""
    body = await request.body()
    signature = request.headers.get("X-Line-Signature", "")

    try:
        # イベントループを取得
        loop = asyncio.get_event_loop()
        
        # handler.handleを非同期で実行
        await loop.run_in_executor(
            executor,
            handler.handle,
            body.decode("utf-8"),
            signature
        )
    except InvalidSignatureError:
        logger.error("Invalid signature")
        raise HTTPException(status_code=400, detail="Invalid signature")

    return {"status": "ok"}

@handler.add(MessageEvent, message=TextMessage)
def handle_text_message(event: MessageEvent):
    """テキストメッセージの処理"""
    user_message = event.message.text
    user_id = event.source.user_id

    logger.info(f"Received message from {user_id}: {user_message}")

    #NGワードチェック
    if not is_valid_message(user_message):
        logger.warning(f"Invalid message from {user_id}: {user_message}")
        line_bot_api.reply_message(
            event.reply_token,
            TextSendMessage(text="むむっ、その言葉は通じぬ。")
        )
        return

    # ① コマンド処理
    command_response = handle_command(user_message, user_id)
    if command_response:
    # コマンドに該当 → 返信
        line_bot_api.reply_message(
            event.reply_token,
            TextSendMessage(text=command_response) 
    )
        return  # 処理終了

    # ② OpenAI で侍の応答を生成
    try:
        # 新しいイベントループで非同期関数を実行
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        ai_response = loop.run_until_complete(
          openai_service.get_samurai_response_with_memory(
            user_message=user_message,
            user_id=user_id
          )
        )
        
        loop.close()

    except Exception as e:
        logger.error(f"Error generating response: {str(e)}")
        ai_response = "申し訳ござらぬ。少々不具合が生じたようでござる。"

    # LINEに返信
    line_bot_api.reply_message(
        event.reply_token,
        TextSendMessage(text=ai_response)
    )