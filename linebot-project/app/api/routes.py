from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database.models import get_database, User, LineLog, SearchLog
from database.database import WeatherBotService
from pydantic import BaseModel
from typing import Optional

router = APIRouter()

# リクエスト用Pydanticモデル
class UserCreate(BaseModel):
    line_user_id: str
    display_name: Optional[str] = None
    prefecture: Optional[str] = None
    city: Optional[str] = None

class UserResponse(BaseModel):
    id: int
    line_user_id: str
    display_name: Optional[str]
    prefecture: Optional[str]
    city: Optional[str]
    is_active: bool
    created_at: str
    updated_at: str
    last_accessed_at: Optional[str]

@router.post("/users/", response_model=dict)
async def create_user(user: UserCreate, db: Session = Depends(get_database)):
    """ユーザー作成API"""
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
      print(f"User creation error: {e}")
      raise HTTPException(status_code=500, detail=str(e))

@router.get("/users/{line_user_id}")
async def get_user(line_user_id: str, db: Session = Depends(get_database)):
    """ユーザー取得"""
    try:
        user = WeatherBotService.get_user_by_line_id(db, line_user_id)
        if not user:
            raise HTTPException(status_code=404, detail=f"User '{line_user_id}' not found")
        return user.to_dict()
    except HTTPException:
        raise
    except Exception as e:
        print(f"User get error: {e}")
        raise HTTPException(status_code=500, detail=f"User retrieval failed: {str(e)}")

@router.get("/users/")
async def get_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_database)):
    """ユーザー一覧取得"""
    try:
        users = WeatherBotService.get_users(db, skip=skip, limit=limit)
        return [user.to_dict() for user in users]
    except Exception as e:
        print(f"Users list error: {e}")
        raise HTTPException(status_code=500, detail=f"Users retrieval failed: {str(e)}")

@router.get("/stats/")
async def get_database_stats(db: Session = Depends(get_database)):
    """データベース統計情報"""
    from database.models import User, LineLog, SearchLog
    
@router.get("/stats/")
async def get_database_stats(db: Session = Depends(get_database)):
    """データベース統計情報"""
    try:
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
    except Exception as e:
        print(f"Stats error: {e}")  # デバッグ用
        raise HTTPException(status_code=500, detail=f"Statistics retrieval failed: {str(e)}")

# ヘルスチェック用エンドポイント
@router.get("/health/")
async def api_health_check():
    """API ヘルスチェック"""
    return {"status": "healthy", "message": "API routes are working"}