# TODO: チームに共有後コメントアウト削除
from sqlalchemy.orm import Session
from database.models import User, LineLog, SearchLog
from typing import Optional, List
import json
import os

class WeatherBotService:
    """FastAPI用データベースサービス"""

    @staticmethod
    def create_user(
        db: Session,
        line_user_id: str,
        display_name: str = None,
        prefecture: str = None,
        city: str = None,
    ) -> User:
        """ユーザー作成"""
        try:
            user = User(
                line_user_id=line_user_id,
                display_name=display_name,
                prefecture=prefecture,
                city=city
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            return user
        except Exception as e:
            db.rollback()
            raise e

    @staticmethod
    def get_user_by_line_id(db: Session, line_user_id: str) -> Optional[User]:
        """LINE User IDでユーザー取得"""
        try:
            return db.query(User).filter(User.line_user_id == line_user_id).first()
        except Exception as e:
            print(f"Database query error: {e}")
            return None

    @staticmethod
    def get_users(db: Session, skip: int = 0, limit: int = 100) -> List[User]:
        """ユーザー一覧取得"""
        try:
            return db.query(User).offset(skip).limit(limit).all()
        except Exception as e:
            print(f"Database query error: {e}")
            return []
    
    @staticmethod
    def update_user_location(db: Session, user_id: int, prefecture: str, city: str) -> Optional[User]:
        """ユーザー位置情報更新"""
        try:
            user = db.query(User).filter(User.id == user_id).first()
            if user:
                user.prefecture = prefecture
                user.city = city
                db.commit()
                db.refresh(user)
            return user
        except Exception as e:
            db.rollback()
            print(f"Database update error: {e}")
            return None    

    @staticmethod
    def add_line_log(db: Session, user_id: int, message_type: str, send_message: str = None,
                    receive_message: str = None, weather_data: dict = None, 
                    response_status: str = 'success', error_message: str = None,
                    processing_time: float = None) -> LineLog:
        """LINE送信履歴追加"""
        try:
            log = LineLog(
                user_id=user_id,
                message_type=message_type,
                send_message=send_message,
                receive_message=receive_message,
                weather_data=json.dumps(weather_data) if weather_data else None,
                response_status=response_status,
                error_message=error_message,
                processing_time=processing_time
            )
            db.add(log)
            db.commit()
            db.refresh(log)
            return log
        except Exception as e:
            db.rollback()
            raise e

    @staticmethod
    def get_user_line_logs(db: Session, user_id: int, skip: int = 0, limit: int = 50) -> List[LineLog]:
        """ユーザーのLINE送信履歴取得"""
        try:
            return db.query(LineLog)\
                     .filter(LineLog.user_id == user_id)\
                     .order_by(LineLog.created_at.desc())\
                     .offset(skip)\
                     .limit(limit)\
                     .all()
        except Exception as e:
            print(f"Database query error: {e}")
            return []

    @staticmethod
    def add_search_log(db: Session, api_name: str, search_query: str, response_code: int,
                      is_success: bool, user_id: int = None, prefecture: str = None,
                      city: str = None, api_response: dict = None, response_time: float = None,
                      error_details: str = None) -> SearchLog:
        """検索履歴追加"""
        try:
            log = SearchLog(
                user_id=user_id,
                api_name=api_name,
                search_query=search_query,
                prefecture=prefecture,
                city=city,
                api_response=json.dumps(api_response) if api_response else None,
                response_code=response_code,
                response_time=response_time,
                is_success=is_success,
                error_details=error_details
            )
            db.add(log)
            db.commit()
            db.refresh(log)
            return log
        except Exception as e:
            db.rollback()
            raise e