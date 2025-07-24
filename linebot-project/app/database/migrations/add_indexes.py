# app/database/migrations/add_indexes.py

"""
チャット履歴機能用インデックス追加マイグレーション
作成日: 2024-01-20
目的: クエリパフォーマンス向上
"""

from sqlalchemy import text
from database.models import database_manager
import sys
import os

def add_indexes():
    """インデックスを追加"""
    
    if not database_manager:
        print("❌ DatabaseManager が初期化されていません")
        return False
    
    try:
        engine = database_manager.engine
        
        print("🚀 インデックス追加開始...")
        
        # 実行するインデックス作成SQL
        index_commands = [
            # 1. user_id インデックス（最重要）
            {
                "name": "idx_line_logs_user_id",
                "sql": "CREATE INDEX IF NOT EXISTS idx_line_logs_user_id ON line_logs(user_id);",
                "description": "ユーザー別履歴取得用"
            },
            
            # 2. created_at インデックス（時系列ソート用）
            {
                "name": "idx_line_logs_created_at", 
                "sql": "CREATE INDEX IF NOT EXISTS idx_line_logs_created_at ON line_logs(created_at DESC);",
                "description": "時系列ソート用"
            },
            
            # 3. user_id + created_at 複合インデックス（最適化）
            {
                "name": "idx_line_logs_user_created",
                "sql": "CREATE INDEX IF NOT EXISTS idx_line_logs_user_created ON line_logs(user_id, created_at DESC);",
                "description": "ユーザー別時系列取得用（複合）"
            },
            
            # 4. message_type インデックス（フィルタリング用）
            {
                "name": "idx_line_logs_message_type",
                "sql": "CREATE INDEX IF NOT EXISTS idx_line_logs_message_type ON line_logs(message_type);",
                "description": "メッセージタイプフィルタ用"
            },
            
            # 5. response_status インデックス（統計用）
            {
                "name": "idx_line_logs_response_status",
                "sql": "CREATE INDEX IF NOT EXISTS idx_line_logs_response_status ON line_logs(response_status);",
                "description": "成功率統計用"
            },
            
            # 6. 検索用インデックス（send_message, receive_message）
            # ※ SQLiteはフルテキスト検索に制限があるため、基本的なインデックスのみ
        ]
        
        success_count = 0
        
        with engine.connect() as connection:
            for idx in index_commands:
                try:
                    print(f"📝 {idx['name']} 作成中... ({idx['description']})")
                    
                    # インデックス存在確認（SQLite用）
                    check_sql = """
                    SELECT name FROM sqlite_master 
                    WHERE type='index' AND name=?;
                    """
                    result = connection.execute(text(check_sql), (idx['name'],)).fetchone()
                    
                    if result:
                        print(f"ℹ️  {idx['name']} は既に存在します")
                        success_count += 1
                        continue
                    
                    # インデックス作成実行
                    connection.execute(text(idx['sql']))
                    connection.commit()
                    
                    print(f"✅ {idx['name']} 作成完了")
                    success_count += 1
                    
                except Exception as e:
                    print(f"❌ {idx['name']} 作成エラー: {e}")
        
        print(f"\n🎉 インデックス追加完了: {success_count}/{len(index_commands)} 個")
        return success_count == len(index_commands)
        
    except Exception as e:
        print(f"❌ インデックス追加処理エラー: {e}")
        return False

def remove_indexes():
    """インデックスを削除（ロールバック用）"""
    
    if not database_manager:
        print("❌ DatabaseManager が初期化されていません")
        return False
    
    try:
        engine = database_manager.engine
        
        print("🗑️  インデックス削除開始...")
        
        index_names = [
            "idx_line_logs_user_id",
            "idx_line_logs_created_at", 
            "idx_line_logs_user_created",
            "idx_line_logs_message_type",
            "idx_line_logs_response_status"
        ]
        
        success_count = 0
        
        with engine.connect() as connection:
            for idx_name in index_names:
                try:
                    print(f"🗑️  {idx_name} 削除中...")
                    
                    drop_sql = f"DROP INDEX IF EXISTS {idx_name};"
                    connection.execute(text(drop_sql))
                    connection.commit()
                    
                    print(f"✅ {idx_name} 削除完了")
                    success_count += 1
                    
                except Exception as e:
                    print(f"❌ {idx_name} 削除エラー: {e}")
        
        print(f"\n🎉 インデックス削除完了: {success_count}/{len(index_names)} 個")
        return success_count == len(index_names)
        
    except Exception as e:
        print(f"❌ インデックス削除処理エラー: {e}")
        return False

def check_indexes():
    """現在のインデックス状況を確認"""
    
    if not database_manager:
        print("❌ DatabaseManager が初期化されていません")
        return False
    
    try:
        engine = database_manager.engine
        
        print("🔍 インデックス状況確認中...")
        
        with engine.connect() as connection:
            # SQLiteのインデックス一覧取得
            check_sql = """
            SELECT name, sql 
            FROM sqlite_master 
            WHERE type='index' 
            AND tbl_name='line_logs'
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name;
            """
            
            result = connection.execute(text(check_sql)).fetchall()
            
            if result:
                print(f"\n📋 line_logs テーブルのインデックス一覧 ({len(result)}個):")
                print("-" * 60)
                for row in result:
                    print(f"• {row[0]}")
                    if row[1]:
                        print(f"  SQL: {row[1]}")
                    print()
            else:
                print("⚠️  line_logs テーブルにカスタムインデックスはありません")
            
            return True
            
    except Exception as e:
        print(f"❌ インデックス確認エラー: {e}")
        return False

if __name__ == "__main__":
    """
    実行方法:
    python app/database/migrations/add_indexes.py add     # インデックス追加
    python app/database/migrations/add_indexes.py remove  # インデックス削除  
    python app/database/migrations/add_indexes.py check   # インデックス確認
    """
    
    if len(sys.argv) < 2:
        print("使用方法: python add_indexes.py [add|remove|check]")
        sys.exit(1)
    
    command = sys.argv[1].lower()
    
    if command == "add":
        success = add_indexes()
        sys.exit(0 if success else 1)
    elif command == "remove":
        success = remove_indexes()
        sys.exit(0 if success else 1)
    elif command == "check":
        success = check_indexes()
        sys.exit(0 if success else 1)
    else:
        print("❌ 無効なコマンド: add, remove, check のいずれかを指定してください")
        sys.exit(1)