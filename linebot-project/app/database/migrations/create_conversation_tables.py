# app/database/migrations/create_conversation_tables.py - 修正版

"""
会話セッション管理テーブル作成マイグレーション
作成日: 2024-01-22
目的: 会話の文脈を管理する新しいテーブル構造を追加
"""

from sqlalchemy import text
from database.models import database_manager
import sys
from datetime import datetime

def create_conversation_tables():
    """会話管理テーブルを作成"""
    
    if not database_manager:
        print("❌ DatabaseManager が初期化されていません")
        return False
    
    try:
        engine = database_manager.engine
        
        print("🚀 会話管理テーブル作成開始...")
        print(f"📅 実行時刻: {datetime.now()}")
        
        # 実行するテーブル作成SQL
        table_sqls = [
            {
                "name": "conversations",
                "sql": """
                CREATE TABLE IF NOT EXISTS conversations (
                    conversation_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    title TEXT,
                    started_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    ended_at DATETIME,
                    is_active BOOLEAN NOT NULL DEFAULT TRUE,
                    message_count INTEGER DEFAULT 0,
                    last_activity_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                );
                """,
                "description": "会話セッション管理テーブル"
            },
            
            {
                "name": "conversation_messages", 
                "sql": """
                CREATE TABLE IF NOT EXISTS conversation_messages (
                    message_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id INTEGER NOT NULL,
                    sequence_number INTEGER NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('user', 'assistant', 'system')),
                    content TEXT NOT NULL,
                    message_metadata TEXT,
                    processing_time FLOAT,
                    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (conversation_id) REFERENCES conversations(conversation_id) ON DELETE CASCADE
                );
                """,
                "description": "会話メッセージ管理テーブル"
            }
        ]
        
        # インデックス作成SQL
        index_sqls = [
            "CREATE INDEX IF NOT EXISTS idx_conversations_user_id ON conversations(user_id);",
            "CREATE INDEX IF NOT EXISTS idx_conversations_is_active ON conversations(is_active);",
            "CREATE INDEX IF NOT EXISTS idx_conversations_last_activity ON conversations(last_activity_at DESC);",
            "CREATE INDEX IF NOT EXISTS idx_conversation_messages_conversation_id ON conversation_messages(conversation_id);",
            "CREATE INDEX IF NOT EXISTS idx_conversation_messages_sequence ON conversation_messages(conversation_id, sequence_number);",
            "CREATE INDEX IF NOT EXISTS idx_conversation_messages_role ON conversation_messages(role);"
        ]
        
        success_count = 0
        
        with engine.connect() as connection:
            # テーブル作成
            for table in table_sqls:
                try:
                    print(f"📝 {table['name']} テーブル作成中... ({table['description']})")
                    
                    # ✅ 修正: パラメータを使わずに直接チェック
                    check_sql = f"""
                    SELECT name FROM sqlite_master 
                    WHERE type='table' AND name='{table['name']}';
                    """
                    result = connection.execute(text(check_sql)).fetchone()
                    
                    if result:
                        print(f"ℹ️  {table['name']} テーブルは既に存在します")
                        # 既存テーブルを削除して再作成
                        drop_sql = f"DROP TABLE IF EXISTS {table['name']};"
                        connection.execute(text(drop_sql))
                        print(f"🗑️  既存の {table['name']} テーブルを削除しました")
                    
                    # テーブル作成実行
                    connection.execute(text(table['sql']))
                    print(f"✅ {table['name']} テーブル作成完了")
                    success_count += 1
                    
                except Exception as e:
                    print(f"❌ {table['name']} テーブル作成エラー: {e}")
                    import traceback
                    print(f"📋 詳細エラー: {traceback.format_exc()}")
            
            # インデックス作成
            for i, idx_sql in enumerate(index_sqls):
                try:
                    idx_name = f"index_{i+1}"
                    print(f"📝 {idx_name} インデックス作成中...")
                    connection.execute(text(idx_sql))
                    print(f"✅ {idx_name} インデックス作成完了")
                    
                except Exception as e:
                    print(f"❌ {idx_name} インデックス作成エラー: {e}")
            
            # ✅ 修正: 明示的にコミット
            connection.commit()
            print("💾 データベース変更をコミットしました")
        
        print(f"\n🎉 会話管理テーブル作成完了: {success_count}/{len(table_sqls)} テーブル")
        return success_count == len(table_sqls)
        
    except Exception as e:
        print(f"❌ 会話管理テーブル作成エラー: {e}")
        import traceback
        print(f"📋 詳細エラー: {traceback.format_exc()}")
        return False

def drop_conversation_tables():
    """会話管理テーブルを削除（ロールバック用）"""
    
    if not database_manager:
        print("❌ DatabaseManager が初期化されていません")
        return False
    
    try:
        engine = database_manager.engine
        
        print("🗑️  会話管理テーブル削除開始...")
        
        # ✅ 修正: 依存関係を考慮した削除順序
        drop_sqls = [
            "DROP TABLE IF EXISTS conversation_messages;",
            "DROP TABLE IF EXISTS conversations;"
        ]
        
        with engine.connect() as connection:
            for drop_sql in drop_sqls:
                try:
                    connection.execute(text(drop_sql))
                    print(f"✅ テーブル削除実行: {drop_sql}")
                except Exception as e:
                    print(f"❌ テーブル削除エラー: {e}")
            
            connection.commit()
            print("💾 削除をコミットしました")
        
        print("🎉 会話管理テーブル削除完了")
        return True
        
    except Exception as e:
        print(f"❌ 会話管理テーブル削除エラー: {e}")
        return False

def check_conversation_tables():
    """作成されたテーブルの確認"""
    
    if not database_manager:
        print("❌ DatabaseManager が初期化されていません")
        return False
    
    try:
        engine = database_manager.engine
        
        print("🔍 会話管理テーブル構造確認...")
        
        with engine.connect() as connection:
            # テーブル一覧確認
            tables_sql = """
            SELECT name FROM sqlite_master 
            WHERE type='table' AND (name='conversations' OR name='conversation_messages')
            ORDER BY name;
            """
            tables = connection.execute(text(tables_sql)).fetchall()
            
            if tables:
                print(f"\n📋 会話管理テーブル一覧 ({len(tables)}個):")
                print("-" * 60)
                
                for table in tables:
                    table_name = table[0]
                    print(f"\n• {table_name}")
                    
                    # テーブル構造確認
                    columns_sql = f"PRAGMA table_info({table_name});"
                    columns = connection.execute(text(columns_sql)).fetchall()
                    
                    print("  カラム名 | 型 | NULL許可 | デフォルト | 主キー")
                    print("  " + "-" * 50)
                    for col in columns:
                        pk_mark = "🔑" if col[5] else " "
                        null_ok = "✅" if col[3] else "❌"
                        default_val = col[4] or "なし"
                        print(f"  {pk_mark} {col[1]:<20} | {col[2]:<10} | {null_ok:<8} | {default_val:<15} | {col[5]}")
                
                # データ件数確認
                for table in tables:
                    table_name = table[0]
                    try:
                        count_sql = f"SELECT COUNT(*) FROM {table_name};"
                        count = connection.execute(text(count_sql)).scalar()
                        print(f"\n📊 {table_name}: {count}件のレコード")
                    except Exception as e:
                        print(f"📊 {table_name}: データ件数取得エラー - {e}")
                
            else:
                print("⚠️  会話管理テーブルが見つかりません")
                
                # 全テーブル一覧を表示（デバッグ用）
                all_tables_sql = "SELECT name FROM sqlite_master WHERE type='table';"
                all_tables = connection.execute(text(all_tables_sql)).fetchall()
                print(f"\n🔍 データベース内の全テーブル ({len(all_tables)}個):")
                for table in all_tables:
                    print(f"  • {table[0]}")
            
            return True
            
    except Exception as e:
        print(f"❌ テーブル構造確認エラー: {e}")
        import traceback
        print(f"📋 詳細エラー: {traceback.format_exc()}")
        return False

if __name__ == "__main__":
    """
    実行方法:
    python database/migrations/create_conversation_tables.py create  # テーブル作成
    python database/migrations/create_conversation_tables.py drop    # テーブル削除
    python database/migrations/create_conversation_tables.py check   # テーブル確認
    """
    
    if len(sys.argv) < 2:
        print("使用方法: python create_conversation_tables.py [create|drop|check]")
        print("\nコマンド:")
        print("  create - 会話管理テーブルを作成")
        print("  drop   - 会話管理テーブルを削除")
        print("  check  - テーブル構造を確認")
        sys.exit(1)
    
    command = sys.argv[1].lower()
    
    if command == "create":
        success = create_conversation_tables()
        if success:
            print("\n🎉 テーブル作成が完了しました！")
            print("次のコマンドで確認してください:")
            print("python database/migrations/create_conversation_tables.py check")
        sys.exit(0 if success else 1)
    elif command == "drop":
        success = drop_conversation_tables()
        sys.exit(0 if success else 1)
    elif command == "check":
        success = check_conversation_tables()
        sys.exit(0 if success else 1)
    else:
        print("❌ 無効なコマンド: create, drop, check のいずれかを指定してください")
        sys.exit(1)
