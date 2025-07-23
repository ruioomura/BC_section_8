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


@router.post("/users/", response_model=dict)
async def create_user(user: UserCreate, db: Session = Depends(get_database)):
    """ユーザー作成API"""
    try:
        print(f"🔍 ユーザー作成リクエスト: {user.line_user_id}")
        existing_user = WeatherBotService.get_user_by_line_id(db, user.line_user_id)
        if existing_user:
            raise HTTPException(status_code=400, detail="User already exists")

        new_user = WeatherBotService.create_user(
            db=db,
            line_user_id=user.line_user_id,
            display_name=user.display_name,
            prefecture=user.prefecture,
            city=user.city,
        )
        print(f"✅ ユーザー作成成功: {new_user.id}")
        return {"message": "User created successfully", "user": new_user.to_dict()}
    except HTTPException:
        raise
    except Exception as e:
        print(f"User creation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/users/{line_user_id}")
async def get_user(line_user_id: str, db: Session = Depends(get_database)):
    """ユーザー取得"""
    try:
        print(f"🔍 ユーザー取得リクエスト: {line_user_id}")
        user = WeatherBotService.get_user_by_line_id(db, line_user_id)
        if not user:
            raise HTTPException(
                status_code=404, detail=f"User '{line_user_id}' not found"
            )
        print(f"✅ ユーザー取得成功: {user.id}")
        return user.to_dict()

    except HTTPException:
        raise
    except Exception as e:
        print(f"User get error: {e}")
        raise HTTPException(status_code=500, detail=f"User retrieval failed: {str(e)}")


@router.get("/users/")
async def get_users(
    skip: int = 0, limit: int = 100, db: Session = Depends(get_database)
):
    """ユーザー一覧取得"""
    try:
        print(f"🔍 ユーザー一覧取得リクエスト: skip={skip}, limit={limit}")

        users = WeatherBotService.get_users(db, skip=skip, limit=limit)
        result = [user.to_dict() for user in users]

        print(f"✅ ユーザー一覧取得成功: {len(result)}件")
        return result

        return [user.to_dict() for user in users]
    except Exception as e:
        print(f"Users list error: {e}")
        raise HTTPException(status_code=500, detail=f"Users retrieval failed: {str(e)}")


@router.get("/stats/")
async def _stats(db: Session = Depends(get_database)):
    """データベース統計情報"""
    try:
        print("🔍 統計情報取得リクエスト")

        stats = {
            "users": {
                "total": db.query(User).count(),
                "active": db.query(User).filter(User.is_active == True).count(),
            },
            "line_logs": {
                "total": db.query(LineLog).count(),
                "success": db.query(LineLog)
                .filter(LineLog.response_status == "success")
                .count(),
            },
            "search_logs": {
                "total": db.query(SearchLog).count(),
                "success": db.query(SearchLog)
                .filter(SearchLog.is_success == True)
                .count(),
            },
        }

        print(f"✅ 統計情報取得成功: users={stats['users']['total']}")
        return stats

    except Exception as e:
        print(f"❌ Stats error: {e}")
        raise HTTPException(
            status_code=500, detail=f"Statistics retrieval failed: {str(e)}"
        )


# ヘルスチェック用エンドポイント
@router.get("/health/")
async def api_health_check():
    """API ヘルスチェック"""
    return {"status": "healthy", "message": "API routes are working"}
