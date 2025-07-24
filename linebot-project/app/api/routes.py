from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database.models import get_database, User, LineLog, SearchLog
from pydantic import BaseModel
import json
from typing import Optional
import traceback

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
        # 遅延インポートで循環インポートを回避
        from database.database import LineBotService

        print(f"🔍 ユーザー作成リクエスト受信: {user.line_user_id}")
        print(f"📋 リクエストデータ: {user.dict()}")
        print(f"🔗 データベースセッション型: {type(db)}")

        print("🔍 既存ユーザーチェック開始...")
        existing_user = LineBotService.get_user_by_line_id(db, user.line_user_id)

        if existing_user:
            print(f"⚠️ ユーザー既存: {user.line_user_id}")
            raise HTTPException(status_code=400, detail="User already exists")

        print("✅ ユーザー重複なし、作成開始...")

        new_user = LineBotService.create_user(
            db=db,
            line_user_id=user.line_user_id,
            display_name=user.display_name,
            prefecture=user.prefecture,
            city=user.city,
        )

        print(f"✅ ユーザー作成成功: {new_user.id}")
        result = {"message": "User created successfully", "user": new_user.to_dict()}
        print(f"📤 レスポンス準備完了")
        
        return result

    except HTTPException as he:
        print(f"🔄 HTTPException: {he.detail}")
        raise he
    except Exception as e:
        print(f"❌ 予期しないエラー: {str(e)}")
        print(f"📋 エラー詳細: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"User creation failed: {str(e)}")


@router.get("/users/{line_user_id}")
async def get_user(line_user_id: str, db: Session = Depends(get_database)):
    """ユーザー取得"""
    try:
        from database.database import LineBotService

        print(f"🔍 ユーザー取得リクエスト: {line_user_id}")

        user = LineBotService.get_user_by_line_id(db, line_user_id)
        if not user:
            raise HTTPException(
                status_code=404, detail=f"User '{line_user_id}' not found"
            )

        print(f"✅ ユーザー取得成功: {user.id}")
        return user.to_dict()

    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ ユーザー取得エラー: {e}")
        print(f"📋 エラー詳細: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"User retrieval failed: {str(e)}")


@router.get("/users/")
async def get_users(
    skip: int = 0, limit: int = 100, db: Session = Depends(get_database)
):
    """ユーザー一覧取得"""
    try:
        from database.database import LineBotService

        print(f"🔍 ユーザー一覧取得リクエスト: skip={skip}, limit={limit}")

        users = LineBotService.get_users(db, skip=skip, limit=limit)
        result = [user.to_dict() for user in users]

        print(f"✅ ユーザー一覧取得成功: {len(result)}件")
        return result

    except Exception as e:
        print(f"❌ ユーザー一覧取得エラー: {e}")
        print(f"📋 エラー詳細: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Users retrieval failed: {str(e)}")


@router.get("/stats/")
async def get_database_stats(db: Session = Depends(get_database)):
    """データベース統計情報"""
    try:
        from database.models import User, LineLog, SearchLog

        print("🔍 統計情報取得リクエスト")

        # 個別にクエリして問題箇所を特定
        try:
            user_total = db.query(User).count()
            print(f"📊 総ユーザー数: {user_total}")
        except Exception as e:
            print(f"❌ ユーザー数取得エラー: {e}")
            user_total = 0
        
        try:
            user_active = db.query(User).filter(User.is_active == True).count()
            print(f"📊 アクティブユーザー数: {user_active}")
        except Exception as e:
            print(f"❌ アクティブユーザー数取得エラー: {e}")
            user_active = 0
        
        try:
            log_total = db.query(LineLog).count()
            print(f"📊 総ログ数: {log_total}")
        except Exception as e:
            print(f"❌ ログ数取得エラー: {e}")
            log_total = 0
        
        try:
            log_success = db.query(LineLog).filter(LineLog.response_status == "success").count()
            print(f"📊 成功ログ数: {log_success}")
        except Exception as e:
            print(f"❌ 成功ログ数取得エラー: {e}")
            log_success = 0
        
        try:
            search_total = db.query(SearchLog).count()
            print(f"📊 総検索数: {search_total}")
        except Exception as e:
            print(f"❌ 検索数取得エラー: {e}")
            search_total = 0
        
        try:
            search_success = db.query(SearchLog).filter(SearchLog.is_success == True).count()
            print(f"📊 成功検索数: {search_success}")
        except Exception as e:
            print(f"❌ 成功検索数取得エラー: {e}")
            search_success = 0

        # ここが修正箇所: statsの定義をすべての統計情報取得（およびエラー時のデフォルト値設定）が
        # 完了した後に移動しました。これにより、NameErrorのリスクをなくし、可読性を向上させます。
        stats = {
            "users": {
                "total": user_total,
                "active": user_active
            },
            "line_logs": {
                "total": log_total,
                "success": log_success
            },
            "search_logs": {
                "total": search_total,
                "success": search_success
            }
        }

        print(f"✅ 統計情報取得成功: {stats}")
        return stats

    except Exception as e:
        print(f"❌ 統計情報取得エラー: {e}")
        print(f"📋 エラー詳細: {traceback.format_exc()}")
        raise HTTPException(
            status_code=500, detail=f"Statistics retrieval failed: {str(e)}"
        )

# ヘルスチェック用エンドポイント
@router.get("/health/")
async def api_health_check():
    """API ヘルスチェック"""
    return {"status": "healthy", "message": "API routes are working"}



### NOTE新しいチャットエンドポイントの追加

# Chat機能のリクエスト用Pydanticモデル
class ChatRequest(BaseModel):
    user_id: str
    message: str

# チャット機能専用のAPIRouterインスタンスを作成
# これにより、既存の 'router' の定義には手を加えずに追加できます。
chat_router = APIRouter()

@chat_router.post("/")
async def chat_with_bot(request: ChatRequest):
    """
    ユーザーからのメッセージを受け取り、LINE Botとして応答を生成するAPI
    """
    print(f"💬 チャットリクエスト受信: user_id={request.user_id}, message='{request.message}'")
    
    # ここにチャット応答ロジックを実装します。
    # 例: OpenAI API呼び出し、データベースへのログ記録など
    
    # これは仮の応答です。
    response_message = f"あなたは「{request.message}」と言いましたね。これはチャット機能のテスト応答です。"
    print(f"✅ チャット応答生成成功: '{response_message}'")
    
    return {"user_id": request.user_id, "response": response_message}

# メインルーターにチャットルーターをインクルード
# これにより、`/api/v1/chat` でアクセス可能になります
router.include_router(chat_router, prefix="/chat", tags=["Chat"])