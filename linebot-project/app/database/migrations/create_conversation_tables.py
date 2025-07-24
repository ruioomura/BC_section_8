# TODO: 共有後、コメント削除
# app/database/migrations/create_conversation_tables.py
"""
会話セッション管理テーブル作成マイグレーション
目的: 会話の文脈を管理する新しいテーブル構造を追加

変更内容:
- conversations テーブル追加
- conversation_messages テーブル追加  
- 関連インデックス追加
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
        table_commands = [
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
                    metadata TEXT,  -- JSON形式でメタデータ保存
                    processing_time FLOAT,
                    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (conversation_id) REFERENCES conversations(conversation_id) ON DELETE CASCADE
                );
                """,
                "description": "会話メッセージ管理テーブル"
            }
        ]
        
        # インデックス作成SQL
        index_commands = [
            {
                "name": "idx_conversations_user_id",
                "sql": "CREATE INDEX IF NOT EXISTS idx_conversations_user_id ON conversations(user_id);",
                "description": "ユーザー別会話検索用"
            },
            
            {
                "name": "idx_conversations_is_active",
                "sql": "CREATE INDEX IF NOT EXISTS idx_conversations_is_active ON conversations(is_active);",
                "description": "アクティブ会話フィルタ用"
            },
            
            {
                "name": "idx_conversations_last_activity",
                "sql": "CREATE INDEX IF NOT EXISTS idx_conversations_last_activity ON conversations(last_activity_at DESC);",
                "description": "最新活動順ソート用"
            },
            
            {
                "name": "idx_conversation_messages_conversation_id",
                "sql": "CREATE INDEX IF NOT EXISTS idx_conversation_messages_conversation_id ON conversation_messages(conversation_id);",
                "description": "会話別メッセージ取得用"
            },
            
            {
                "name": "idx_conversation_messages_sequence",
                "sql": "CREATE INDEX IF NOT EXISTS idx_conversation_messages_sequence ON conversation_messages(conversation_id, sequence_number);",
                "description": "メッセージ順序管理用"
            },
            
            {
                "name": "idx_conversation_messages_role",
                "sql": "CREATE INDEX IF NOT EXISTS idx_conversation_messages_role ON conversation_messages(role);",
                "description": "ロール別フィルタ用"
            }
        ]
        
        success_count = 0
        
        with engine.connect() as connection:
            # テーブル作成
            for table in table_commands:
                try:
                    print(f"📝 {table['name']} テーブル作成中... ({table['description']})")
                    
                    # テーブル存在確認
                    check_sql = """
                    SELECT name FROM sqlite_master 
                    WHERE type='table' AND name=?;
                    """
                    result = connection.execute(text(check_sql), (table['name'],)).fetchone()
                    
                    if result:
                        print(f"ℹ️  {table['name']} テーブルは既に存在します")
                    else:
                        # テーブル作成実行
                        connection.execute(text(table['sql']))
                        print(f"✅ {table['name']} テーブル作成完了")
                    
                    success_count += 1
                    
                except Exception as e:
                    print(f"❌ {table['name']} テーブル作成エラー: {e}")
            
            # インデックス作成
            for idx in index_commands:
                try:
                    print(f"📝 {idx['name']} インデックス作成中... ({idx['description']})")
                    connection.execute(text(idx['sql']))
                    print(f"✅ {idx['name']} インデックス作成完了")
                    
                except Exception as e:
                    print(f"❌ {idx['name']} インデックス作成エラー: {e}")
            
            # コミット
            connection.commit()
        
        print(f"\n🎉 会話管理テーブル作成完了: {success_count}/{len(table_commands)} テーブル")
        return success_count == len(table_commands)
        
    except Exception as e:
        print(f"❌ 会話管理テーブル作成エラー: {e}")
        return False

def drop_conversation_tables():
    """会話管理テーブルを削除（ロールバック用）"""
    
    if not database_manager:
        print("❌ DatabaseManager が初期化されていません")
        return False
    
    try:
        engine = database_manager.engine
        
        print("🗑️  会話管理テーブル削除開始...")
        
        drop_commands = [
            "DROP TABLE IF EXISTS conversation_messages;",
            "DROP TABLE IF EXISTS conversations;"
        ]
        
        with engine.connect() as connection:
            for drop_sql in drop_commands:
                try:
                    connection.execute(text(drop_sql))
                    print(f"✅ テーブル削除実行: {drop_sql}")
                except Exception as e:
                    print(f"❌ テーブル削除エラー: {e}")
            
            connection.commit()
        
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
            WHERE type='table' AND name LIKE '%conversation%'
            ORDER BY name;
            """
            tables = connection.execute(text(tables_sql)).fetchall()
            
            if tables:
                print(f"\n📋 会話管理テーブル一覧 ({len(tables)}個):")
                print("-" * 50)
                
                for table in tables:
                    table_name = table[0]
                    print(f"\n• {table_name}")
                    
                    # テーブル構造確認
                    columns_sql = f"PRAGMA table_info({table_name});"
                    columns = connection.execute(text(columns_sql)).fetchall()
                    
                    print("  カラム名 | 型 | NULL許可 | デフォルト | 主キー")
                    print("  " + "-" * 45)
                    for col in columns:
                        pk_mark = "🔑" if col[5] else " "
                        null_ok = "✅" if col[3] else "❌"
                        default_val = col[4] or "なし"
                        print(f"  {pk_mark} {col[1]:<20} | {col[2]:<8} | {null_ok:<8} | {default_val:<12} | {col[5]}")
                
                # インデックス確認
                print(f"\n📋 関連インデックス:")
                indexes_sql = """
                SELECT name, sql FROM sqlite_master 
                WHERE type='index' 
                AND tbl_name LIKE '%conversation%'
                AND name NOT LIKE 'sqlite_%'
                ORDER BY name;
                """
                indexes = connection.execute(text(indexes_sql)).fetchall()
                
                if indexes:
                    for idx in indexes:
                        print(f"  • {idx[0]}")
                else:
                    print("  ❌ カスタムインデックスはありません")
                    
            else:
                print("⚠️  会話管理テーブルが見つかりません")
            
            return True
            
    except Exception as e:
        print(f"❌ テーブル構造確認エラー: {e}")
        return False

if __name__ == "__main__":
    """
    実行方法:
    python app/database/migrations/create_conversation_tables.py create  # テーブル作成
    python app/database/migrations/create_conversation_tables.py drop    # テーブル削除
    python app/database/migrations/create_conversation_tables.py check   # テーブル確認
    """
    
    if len(sys.argv) < 2:
        print("使用方法: python create_conversation_tables.py [create|drop|check]")
        sys.exit(1)
    
    command = sys.argv[1].lower()
    
    if command == "create":
        success = create_conversation_tables()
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
