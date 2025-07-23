"""
OpenAI APIとの通信を管理するサービス
"""
from typing import List, Dict, Optional
import logging
from openai import OpenAI
from app.config import settings
from app.prompts import SAMURAI_SYSTEM_PROMPT, CONTEXT_PROMPTS

logger = logging.getLogger(__name__)

class OpenAIService:
    """OpenAI APIとやり取りするサービスクラス"""

    def __init__(self):
        """初期化"""
        if not settings.OPENAI_API_KEY:
            logger.error("OpenAI API key is not set")
            raise ValueError("OpenAI API key is required")

        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL

    def get_samurai_response(
        self,
        message: str,
        context: Optional[str] = None
    ) -> str:
        """
        侍として応答を生成

        Args:
            message: ユーザーからのメッセージ
            context: 追加のコンテキスト（greeting, advice, error など）

        Returns:
            侍の応答テキスト
        """
        try:
            # メッセージ配列を構築
            messages = [
                {"role": "system", "content": SAMURAI_SYSTEM_PROMPT}
            ]

            # コンテキストがあれば追加
            if context and context in CONTEXT_PROMPTS:
                messages.append({
                    "role": "system",
                    "content": CONTEXT_PROMPTS[context]
                })

            # ユーザーメッセージを追加
            messages.append({"role": "user", "content": message})

            # OpenAI APIを呼び出し
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=settings.OPENAI_MAX_TOKENS,
                temperature=settings.OPENAI_TEMPERATURE
            )

            return response.choices[0].message.content

        except Exception as e:
            logger.error(f"OpenAI API error: {str(e)}")
            return self._get_error_message()

    def _get_error_message(self) -> str:
        """エラー時の侍メッセージ"""
        return "申し訳ござらぬ。少々調子が悪いようでござる。しばしお待ちくだされ。"

# シングルトンインスタンス
openai_service = OpenAIService()