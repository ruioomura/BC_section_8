from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database.models import get_database
from database.database import WeatherBotService
from pydantic import BaseModel
from typing import Optional

router = APIRouter()

# Pydanticモデル
class UserCreate(BaseModel):
    line_user_id: str
    display_name: Optional[str] = None
    prefecture: Optional[str] = None
    city: Optional[str] = None

@router.post("/users/")
async def create_user(user: UserCreate, db: Session = Depends(get_database)):
    """ユーザー作成"""
    try:
        existing_user = WeatherBotService.get_user_by_line_id(db, user.line_user_id)
        if existing_user:
            raise HTTPException(status_code=400, detail="User already exists")
        
        new_user = WeatherBotService.create_user(
            db=db,
            line_user_id=user.line_user_id,
            display_name=user.display_name,
            prefecture=user.prefecture,
            city=user.city
        )
        
        return {"message": "User created successfully", "user": new_user.to_dict()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/users/{line_user_id}")
async def get_user(line_user_id: str, db: Session = Depends(get_database)):
    """ユーザー取得"""
    user = WeatherBotService.get_user_by_line_id(db, line_user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user.to_dict()

@router.get("/stats/")
async def get_database_stats(db: Session = Depends(get_database)):
    """データベース統計情報"""
    from database.models import User, LineLog, SearchLog
    
    stats = {
        "users": {
            "total": db.query(User).count(),
            "active": db.query(User).filter(User.is_active == True).count()
        },
        "line_logs": {
            "total": db.query(LineLog).count(),
            "success": db.query(LineLog).filter(LineLog.response_status == "success").count()
        },
        "search_logs": {
            "total": db.query(SearchLog).count(),
            "success": db.query(SearchLog).filter(SearchLog.is_success == True).count()
        }
    }
    
    return stats
