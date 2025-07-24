# app/test_conversation_management.py

"""
会話管理機能のテストスクリプト
"""

import sys
sys.path.append('/app')

from database.models import get_database
from database.database import ConversationService, LineBotService
import traceback
from datetime import datetime

def test_conversation_management():
    """会話管理機能のテスト"""
    
    print("🧪 会話管理機能テスト開始")
    print("=" * 50)
    
    db_generator = get_database()
    db = next(db_generator)
    
    try:
        # テスト用ユーザー取得
        test_line_user_id = "linebot_user_001"
        user = LineBotService.get_user_by_line_id(db, test_line_user_id)
        
        if not user:
            print(f"⚠️  テストユーザーが見つかりません: {test_line_user_id}")
            return False
        
        test_user_id = user.id
        
        print(f"✅ テストユーザー: ID={test_user_id}, Name={user.display_name}")
        print()
        
        # 1. 新しい会話開始
        print("1. 新しい会話開始テスト")
        conversation = ConversationService.start_conversation(
            db=db,
            user_id=test_user_id,
            title="テスト会話"
        )
        print(f"✅ 会話開始成功: conversation_id={conversation.conversation_id}")
        print()
        
        # 2. メッセージ追加テスト
        print("2. メッセージ追加テスト")
        
        # ユーザーメッセージ追加
        user_message = ConversationService.add_message(
            db=db,
            conversation_id=conversation.conversation_id,
            role="user",
            content="こんにちは、今日の天気を教えて",
            metadata={"source": "LINE", "user_id": test_line_user_id}
        )
        print(f"✅ ユーザーメッセージ追加: message_id={user_message.message_id}")
        
        # アシスタントメッセージ追加
        assistant_message = ConversationService.add_message(
            db=db,
            conversation_id=conversation.conversation_id,
            role="assistant", 
            content="こんにちは！今日は晴れで気温は25度です。",
            metadata={"ai_model": "gpt-3.5-turbo", "tokens_used": 45},
            processing_time=1.2
        )
        print(f"✅ アシスタントメッセージ追加: message_id={assistant_message.message_id}")
        print()
        
        # 3. 会話履歴取得テスト
        print("3. 会話履歴取得テスト")
        history = ConversationService.get_conversation_history(
            db=db,
            conversation_id=conversation.conversation_id
        )
        print(f"✅ 履歴取得成功: {len(history)}件のメッセージ")
        
        for i, msg in enumerate(history, 1):
            print(f"   {i}. [{msg.role}] {msg.content[:30]}... (seq: {msg.sequence_number})")
        print()
        
        # 4. 文脈取得テスト
        print("4. AI用文脈取得テスト")
        context = ConversationService.get_conversation_context(
            db=db,
            conversation_id=conversation.conversation_id
        )
        print(f"✅ 文脈取得成功: {len(context)}件")
        
        for ctx in context:
            print(f"   [{ctx['role']}] {ctx['content'][:50]}...")
        print()
        
        # 5. ユーザー会話一覧取得テスト
        print("5. ユーザー会話一覧取得テスト")
        conversations = ConversationService.get_user_conversations(
            db=db,
            user_id=test_user_id
        )
        print(f"✅ 会話一覧取得成功: {len(conversations)}件")
        
        for conv in conversations:
            summary = conv.get_summary()
            print(f"   - {summary['title']} (メッセージ数: {summary['message_count']})")
        print()
        
        # 6. 会話終了テスト
        print("6. 会話終了テスト")
        end_result = ConversationService.end_conversation(
            db=db,
            conversation_id=conversation.conversation_id
        )
        print(f"✅ 会話終了{'成功' if end_result else '失敗'}")
        print()
        
        print("🎉 全ての会話管理テストが正常に完了しました！")
        return True
        
    except Exception as e:
        print(f"❌ テスト実行エラー: {e}")  
        print(f"📋 詳細: {traceback.format_exc()}")
        return False
        
    finally:
        try:
            db.close()
        except:
            pass

if __name__ == "__main__":
    print("🚀 会話管理機能テスト開始")
    print("=" * 60)
    
    success = test_conversation_management()
    
    if success:
        print("\n" + "=" * 60)
        print("🎉 会話管理機能は正常に動作しています！")
        print("✅ API層との接続準備が完了しました")
    else:
        print("\n" + "=" * 60)
        print("❌ 会話管理機能に問題があります。ログを確認してください。")
