# TODO:DB接続の際、Dir名など合わせる
"""
OpenAI APIとの通信を管理するサービス
"""
import os
import asyncio
import logging
from typing import Optional, List, Dict
import json
from datetime import datetime
from openai import OpenAI
from config import settings
from prompts import SAMURAI_PROMPT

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
            
            # OpenAI APIを呼び出し - モデルを変更
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",  # gpt-3.5-turboから変更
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
            # シンプルなテストリクエスト - モデルを変更
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",  # gpt-3.5-turboから変更
                messages=[
                    {"role": "system", "content": "You are a test bot."},
                    {"role": "user", "content": "Hello"}
                ],
                max_tokens=10
            )
            
            return {
                "status": "ok",
                "message": "OpenAI API is working correctly",
                "model": "gpt-4o-mini"
            }
            
        except Exception as e:
            logger.error(f"OpenAI API check failed: {e}")
            return {
                "status": "error",
                "message": str(e)
            }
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

# シングルトンインスタンスを作成
openai_service = OpenAIService()