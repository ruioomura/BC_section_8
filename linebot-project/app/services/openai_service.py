# TODO:DB接続の際、Dir名など合わせる
"""
OpenAI APIとの通信を管理するサービス
"""
import os
import asyncio
import logging
from typing import Optional, List, Dict
from models.conversation import get_or_create_conversation
import json
from datetime import datetime
from openai import OpenAI
from config import settings
from prompts import SAMURAI_PROMPT

# Add the new imports here
from app.services.context_builder import get_augmented_context
from app.services.openai_service import build_prompt

logger = logging.getLogger(__name__)

class OpenAIService:
    """OpenAI APIとやり取りするサービスクラス"""

    def __init__(self):
        self.api_key = settings.OPENAI_API_KEY
        self.client = None
        self._initialize_client()
        
    def _initialize_client(self):
        """OpenAIクライアントの初期化"""
        if self.api_key:
            try:
                self.client = OpenAI(api_key=self.api_key)
                logger.info("OpenAI client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize OpenAI client: {e}")
                self.client = None
        else:
            logger.warning("OpenAI API key not found")
            
    def is_configured(self) -> bool:
        """OpenAIサービスが正しく設定されているか確認"""
        return self.client is not None
    
    async def get_samurai_response(
        self, 
        user_message: str, 
        user_id: str,
        conversation_history: Optional[List[Dict]] = None
    ) -> str:
        """侍風の応答を生成"""
        if not self.is_configured():
            logger.error("OpenAI service is not configured")
            return self._get_error_message()
            
        try:
            # 会話履歴の準備
            messages = [
                {"role": "system", "content": SAMURAI_PROMPT}
            ]
            
            # 過去の会話履歴があれば追加（最新の5つまで）
            if conversation_history:
                recent_history = conversation_history[-5:]
                messages.extend(recent_history)
            
            # 現在のメッセージを追加
            messages.append({"role": "user", "content": user_message})
            
            # REVIEW: モデルを環境変数で定義
            # OpenAI APIを呼び出し - モデルを変更
            response = self.client.chat.completions.create(
                model="OPENAI_MODEL",  # gpt-3.5-turboから変更
                messages=messages,
                temperature=0.8,
                max_tokens=500,
                top_p=0.9,
                frequency_penalty=0.3,
                presence_penalty=0.3
            )
            
            samurai_response = response.choices[0].message.content
            
            # ログに記録
            logger.info(f"Generated response for user {user_id}")
            
            return samurai_response
            
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            return self._get_error_message()
    
    def _get_error_message(self) -> str:
        """エラー時の侍メッセージ"""
        return "申し訳ござらぬ。少々調子が悪いようでござる。しばしお待ちくだされ。"
    
    async def check_api_status(self) -> dict:
        """API接続状態を確認"""
        if not self.is_configured():
            return {
                "status": "error",
                "message": "OpenAI API key not configured"
            }
            
        try:
            # REVIEW: モデルを環境変数で定義
            # シンプルなテストリクエスト - モデルを変更
            response = self.client.chat.completions.create(
                model="OPENAI_MODEL",  # gpt-3.5-turboから変更
                messages=[
                    {"role": "system", "content": "You are a test bot."},
                    {"role": "user", "content": "Hello"}
                ],
                max_tokens=10
            )
            # REVIEW: モデルを環境変数で定義
            return {
                "status": "ok",
                "message": "OpenAI API is working correctly",
                "model": "OPENAI_MODEL"
            }
            
        except Exception as e:
            logger.error(f"OpenAI API check failed: {e}")
            return {
                "status": "error",
                "message": str(e)
            }
            
    async def get_samurai_response_with_memory(
        self,
        user_message: str,
        user_id: str
    ) -> str:
        """
        会話履歴を自動管理する侍応答生成
        
        このメソッドを使うと、会話の流れを自動的に記憶します。
        例：
        ユーザー：「こんにちは」
        Bot：「こんにちはでござる！」
        ユーザー：「名前は？」
        Bot：「拙者は侍でござる！」（前の会話を覚えている）
        
        Args:
            user_message: ユーザーからのメッセージ
            user_id: LINEユーザーID
            
        Returns:
            侍風の応答
        """
        # 1. ユーザーの会話履歴を取得または作成
        conversation = get_or_create_conversation(user_id)
        
        # 2. OpenAI API用の履歴フォーマットを取得
        history = conversation.get_history_for_openai(limit=10)
        
        # 3. 履歴を含めて応答を生成（既存のメソッドを活用）
        response = await self.get_samurai_response(
            user_message=user_message,
            user_id=user_id,
            conversation_history=history
        )
        
        # 4. 今回のやり取りを履歴に追加
        conversation.add_message("user", user_message)
        conversation.add_message("assistant", response)
        
        # 5. デバッグ情報をログ出力
        logger.info(
            f"Updated conversation for user {user_id[:10]}... "
            f"Total messages: {len(conversation.messages)}"
        )
        
        return response

    async def get_samurai_response_safe(
        self,
        message: str,
        user_id: str,
        retries: int = 3
    ) -> str:
        """
        エラーハンドリング付きの安全な応答生成
        
        このメソッドは以下のエラーに対処します：
        1. タイムアウト（10秒以上応答がない場合）
        2. レート制限（API呼び出し回数の上限）
        3. その他の予期しないエラー
        
        Args:
            message: ユーザーメッセージ
            user_id: ユーザーID
            retries: リトライ回数（デフォルト3回）
            
        Returns:
            侍風の応答またはエラーメッセージ
        """
        for attempt in range(retries):
            try:
                # タイムアウト設定（10秒）
                response = await asyncio.wait_for(
                    self.get_samurai_response_with_memory(
                        user_message=message,
                        user_id=user_id
                    ),
                    timeout=10.0
                )
                
                # 成功したらすぐに返す
                return response

            except asyncio.TimeoutError:
                # タイムアウトエラーの処理
                logger.warning(f"Timeout on attempt {attempt + 1} for user {user_id[:10]}...")
                
                if attempt == retries - 1:  # 最後の試行の場合
                    return "申し訳ござらぬ。返答に時間がかかりすぎたでござる。しばし待たれよ。"
                
                # リトライする場合は少し待つ
                await asyncio.sleep(1)

            except Exception as e:
                # その他のエラー処理
                error_message = str(e)
                
                # レート制限エラーの判定（エラーメッセージで判断）
                if "rate_limit" in error_message.lower() or "rate limit" in error_message.lower():
                    wait_time = (attempt + 1) * 2
                    logger.warning(f"Rate limit hit. Waiting {wait_time}s...")
                    
                    if attempt < retries - 1:  # まだリトライ可能
                        await asyncio.sleep(wait_time)
                        continue
                    else:  # 最後の試行
                        return "申し訳ござらぬ。ただいま大変混雑しているでござる。少々お待ちくだされ。"
                
                # その他のエラー
                logger.error(f"Unexpected error on attempt {attempt + 1}: {error_message}")
                
                if attempt == retries - 1:  # 最後の試行
                    return self._get_error_message()
                
                # リトライする場合は少し待つ
                await asyncio.sleep(0.5)

        # すべてのリトライが失敗した場合
        return self._get_error_message()

    def get_conversation_info(self, user_id: str) -> dict:
        """
        デバッグ用：ユーザーの会話情報を取得
        
        Returns:
            会話の統計情報
        """
        conversation = get_or_create_conversation(user_id)
        return {
            "user_id": user_id[:10] + "...",
            "message_count": len(conversation.messages),
            "created_at": conversation.created_at.isoformat(),
            "last_message": conversation.messages[-1].content if conversation.messages else None
        }

    async def get_samurai_response_with_context(
        self,
        user_id: str,
        message: str,
    ) -> str:
        """
        天気・検索情報（コンテキスト）を取得し、OpenAIへ送信するプロンプトを構築・応答を取得
        """
        try:
            # コンテキストを取得（天気＋検索）
            context = await get_augmented_context(user_id, message)

            # プロンプトを結合
            prompt = build_prompt(context, message)

            # OpenAIへ送信して応答を取得
            response = await self.get_samurai_response(
                user_message=prompt,
                user_id=user_id
            )

            return response

        except Exception as e:
            logger.error(f"Error in get_samurai_response_with_context: {e}")
            return self._get_error_message()
        
# シングルトンインスタンスを作成
openai_service = OpenAIService()

def build_prompt(context: str, message: str) -> str:
    """
    context（天気や検索結果など）とユーザー発言を結合し、プロンプト文字列を生成する。
    
    Args:
        context: 事前知識（天気・検索など）
        message: ユーザーからの発言
    
    Returns:
        OpenAI API に渡すプロンプト
    """
    return f"{context}\nUser: {message}"