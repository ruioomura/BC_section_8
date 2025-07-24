# データベース設計書

## 概要

このアプリは、LINE Botを通じてユーザーに**天気情報**を伝えるアプリケーションのデータベース設計情報をまとめたものです。

---

- DBMS：SQLite
- OR Mapping：SQLAlchemy
- テーブル数：3
- 主な目的：
    - ユーザー情報管理
    - 投稿データ管理
    - 外部API連携履歴保持

---

## ER図

```Mermaid
erDiagram
    users {
        INTEGER user_id PK "ユーザーID"
        TEXT line_user_id UK "LINE UserID"
        TEXT display_name "表示名"
        TEXT prefecture "都道府県"
        TEXT city "市区町村"
        BOOLEAN is_active "アクティブ状態"
        DATETIME created_at "作成日時"
        DATETIME updated_at "更新日時"
        DATETIME last_accessed_at "最終アクセス日時"
    }
    
    line_logs {
        INTEGER log_id PK "ログID"
        INTEGER user_id FK "ユーザーID"
        TEXT message_type "メッセージタイプ"
        TEXT send_message "送信メッセージ"
        TEXT receive_message "受信メッセージ"
        TEXT weather_data "天気データ"
        TEXT response_status "応答ステータス"
        TEXT error_message "エラーメッセージ"
        REAL processing_time "処理時間"
        DATETIME created_at "作成日時"
    }
    
    search_logs {
        INTEGER search_id PK "検索ID"
        INTEGER user_id FK "ユーザーID"
        TEXT api_name "API名"
        TEXT search_query "検索クエリ"
        TEXT prefecture "都道府県"
        TEXT city "市区町村"
        TEXT api_response "APIレスポンス"
        INTEGER response_code "HTTPレスポンスコード"
        REAL response_time "レスポンス時間"
        BOOLEAN is_success "成功フラグ"
        TEXT error_details "エラー詳細"
        DATETIME created_at "作成日時"
    }
    
    users ||--o{ line_logs : "1対多(CASCADE)"
    users ||--o{ search_logs : "1対多(SET NULL)"
```

---

## ディレクトリ構成

```yaml
linebot-project
├── docker-compose.yml         # Docker Compose設定
├── Dockerfile                 # Dockerイメージ設定
├── requirements.txt           # Python依存関係
├── .env                       # 環境変数（Git管理外）
├── .env.example               # 環境変数テンプレート
├── .gitignore                 # Git除外ファイル
└── app/
    ├── main.py                # FastAPIメインアプリケーション
    ├── database/
    │   ├── __init__.py
    │   ├── models.py          # SQLAlchemyモデル
    │   ├── database.py        # データベース操作
    │   └── sample_data.py     # サンプルデータ
    ├── api/
    │   ├── __init__.py
    │   └── routes.py          # APIルート
    ├── services/
    │   ├── __init__.py
    │   └── openai_service.py  # OpenAI設定
    ├── data/                  # SQLiteファイル格納
    │   └── .gitkeep
    └── logs/
        └── .gitkeep
```

---

## テーブル一覧

| テーブル名 | 説明 |
| --- | --- |
| users | ユーザー情報 |
| line_logs | LINE送信履歴 |
| search_logs | 外部検索履歴 |

---

## テーブル定義

### 1. users テーブル

| カラム名 | 型 | NULL許可 | PK | 説明 |
| --- | --- | --- | --- | --- |
| user_id | INTEGER | NOT NULL | ✓ | ユーザーID（主キー、自動採番） |
| line_user_id | TEXT | NOT NULL | - | LINE UserID（ユニーク） |
| display_name | TEXT | NULL | - | LINEでの表示名 |
| prefecture | TEXT | NULL | - | 登録都道府県 |
| city | TEXT | NULL | - | 登録市区町村 |
| is_active | BOOLEAN | NOT NULL | - | アクティブ状態（デフォルト：TRUE） |
| created_at | DATETIME | NOT NULL | - | 作成日時 |
| updated_at | DATETIME | NOT NULL | - | 更新日時 |
| last_accessed_at | DATETIME | NULL | - | 最終アクセス日時 |

**制約・インデックス**

- `line_user_id`にユニーク制約
- `line_user_id`、`prefecture`、`city`にインデックス

### 2. line_logsテーブル（LINE送信履歴管理）

| カラム名 | 型 | NULL許可 | PK | 説明 |
| --- | --- | --- | --- | --- |
| log_id | INTEGER | NOT NULL | ✓ | ログID（主キー、自動採番） |
| user_id | INTEGER | NOT NULL | - | ユーザーID（外部キー） |
| message_type | TEXT | NOT NULL | - | メッセージタイプ（text/image/weather等） |
| send_message | TEXT | NULL | - | 送信メッセージ内容 |
| receive_message | TEXT | NULL | - | 受信メッセージ内容 |
| weather_data | TEXT | NULL | - | 天気データ（JSON形式） |
| response_status | TEXT | NOT NULL | - | 応答ステータス（success/error） |
| error_message | TEXT | NULL | - | エラーメッセージ |
| processing_time | REAL | NULL | - | 処理時間（ミリ秒） |
| created_at | DATETIME | NOT NULL | - | 作成日時 |

**制約・インデックス**

- `user_id`に外部キー制約（users.user_id参照）
- `user_id`、`message_type`、`created_at`にインデックス

### 3. search_logsテーブル（外部API検索履歴管理）

| カラム名 | 型 | NULL許可 | PK | 説明 |
| --- | --- | --- | --- | --- |
| search_id | INTEGER | NOT NULL | ✓ | 検索ID（主キー、自動採番） |
| user_id | INTEGER | NULL | - | ユーザーID（外部キー、NULL許可） |
| api_name | TEXT | NOT NULL | - | API名（weather_api/geocoding等） |
| search_query | TEXT | NOT NULL | - | 検索クエリ |
| prefecture | TEXT | NULL | - | 検索対象都道府県 |
| city | TEXT | NULL | - | 検索対象市区町村 |
| api_response | TEXT | NULL | - | APIレスポンス（JSON形式） |
| response_code | INTEGER | NOT NULL | - | HTTPレスポンスコード |
| response_time | REAL | NULL | - | レスポンス時間（ミリ秒） |
| is_success | BOOLEAN | NOT NULL | - | 成功フラグ |
| error_details | TEXT | NULL | - | エラー詳細 |
| created_at | DATETIME | NOT NULL | - | 作成日時 |

**制約・インデックス**

- `user_id`に外部キー制約（users.user_id参照、NULL許可）
- `api_name`、`prefecture`、`city`、`created_at`にインデックス

---

## テーブル間リレーション一覧

| リレーション | 関連 | 説明 |
| --- | --- | --- |
| users (1) ←→ (N) line_logs | 1対多 | 1ユーザーは複数のLINE送信履歴（line-logs）を持つ |
| users (1) ←→ (N) search_logs | 1対多 | 1ユーザーは複数の検索履歴（search-logs）を持つ |

### 制約詳細

1. **`users.line_user_id`**: UNIQUE制約（重複登録防止）
2. **`line_logs.user_id`**: users.user_idへの外部キー
3. **`search_logs.user_id`**: users.user_idへの外部キー（NULL許可、匿名検索対応）

## 詳細リレーション定義

### users ←→ line_logs

- **関係性**：1対多
- **参照元**：line_logs.user_id
- **参照先**：users.user_id
- **ON DELETE**：CASCADE（ユーザー削除時にLINE送信履歴も削除）
- **補足**：
    - 1人のユーザーが複数のLINE送信履歴を持つ
    - ユーザー削除時は関連する全ての送信履歴も自動削除
    - SQLAlchemy例：

```python
class User(db.Model):
    __tablename__ = 'users'
    user_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    line_user_id = db.Column(db.String(255), nullable=False, unique=True)
    display_name = db.Column(db.String(255))
    prefecture = db.Column(db.String(100))
    city = db.Column(db.String(100))
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_accessed_at = db.Column(db.DateTime)
    
    # リレーション定義
    line_logs = db.relationship('LineLog', backref='user', cascade='all, delete-orphan')

class LineLog(db.Model):
    __tablename__ = 'line_logs'
    log_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='CASCADE'), nullable=False)
    message_type = db.Column(db.String(50), nullable=False)
    send_message = db.Column(db.Text)
    receive_message = db.Column(db.Text)
    weather_data = db.Column(db.Text)  # JSON形式
    response_status = db.Column(db.String(20), nullable=False)
    error_message = db.Column(db.Text)
    processing_time = db.Column(db.Float)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
```

### users ←→ search_logs

- **関係性**：1対多（NULL許可）
- **参照元**：search_logs.user_id
- **参照先**：users.user_id
- **ON DELETE**：SET NULL（ユーザー削除時は検索履歴のuser_idをNULLに設定）
- **補足**：
    - 1人のユーザーが複数の検索履歴を持つ
    - 匿名検索（user_id = NULL）にも対応
    - ユーザー削除後も検索統計データとして保持
    - SQLAlchemy例：

```python
class User(db.Model):
    # 上記のUserクラスに追加
    search_logs = db.relationship('SearchLog', backref='user')

class SearchLog(db.Model):
    __tablename__ = 'search_logs'
    search_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='SET NULL'))
    api_name = db.Column(db.String(100), nullable=False)
    search_query = db.Column(db.String(500), nullable=False)
    prefecture = db.Column(db.String(100))
    city = db.Column(db.String(100))
    api_response = db.Column(db.Text)  # JSON形式
    response_code = db.Column(db.Integer, nullable=False)
    response_time = db.Column(db.Float)
    is_success = db.Column(db.Boolean, nullable=False)
    error_details = db.Column(db.Text)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
```

---

## 注意事項

### 1. データ整合性に関する注意点

- **外部キー制約の有効化**

```python
# SQLiteでは外部キー制約がデフォルトで無効のため、明示的に有効化が必要
from sqlalchemy import event
from sqlalchemy.engine import Engine
import sqlite3

@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    if isinstance(dbapi_connection, sqlite3.Connection):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
```

### 2. パフォーマンスに関する注意点

- **インデックス設定の重要性**
    - `users.line_user_id`：頻繁な検索対象のためインデックス必須
    - `line_logs.user_id, created_at`：複合インデックスでクエリ高速化
    - `search_logs.api_name, prefecture, city`：検索条件に応じたインデックス
- **大量データ対策**

```python
# ページネーション実装例
def get_line_logs_paginated(user_id, page=1, per_page=50):
    return LineLog.query.filter_by(user_id=user_id)\
                       .order_by(LineLog.created_at.desc())\
                       .paginate(page=page, per_page=per_page)
```

**3. データ保持・削除に関する注意点**

- **自動削除バッチ処理の実装**

```python
from datetime import datetime, timedelta

def cleanup_old_logs():
    # 1年以上前のLINE送信履歴を削除
    cutoff_date = datetime.utcnow() - timedelta(days=365)
    LineLog.query.filter(LineLog.created_at < cutoff_date).delete()
    
    # 6ヶ月以上前の検索履歴を削除
    cutoff_date = datetime.utcnow() - timedelta(days=180)
    SearchLog.query.filter(SearchLog.created_at < cutoff_date).delete()
    
    db.session.commit()
```

### 4. セキュリティに関する注意点

- **個人情報の取り扱い**
    - `line_user_id`は暗号化推奨
    - `display_name`は個人情報のため適切な保護が必要
    - ログデータには位置情報が含まれるため注意
- **データ暗号化例**

```python
from cryptography.fernet import Fernet

class User(db.Model):
    # 暗号化されたline_user_idを保存
    _line_user_id = db.Column('line_user_id', db.String(255), nullable=False)
    
    @property
    def line_user_id(self):
        # 復号化して返す
        f = Fernet(current_app.config['ENCRYPTION_KEY'])
        return f.decrypt(self._line_user_id.encode()).decode()
    
    @line_user_id.setter
    def line_user_id(self, value):
        # 暗号化して保存
        f = Fernet(current_app.config['ENCRYPTION_KEY'])
        self._line_user_id = f.encrypt(value.encode()).decode()

```

### 5. 運用に関する注意点

- **バックアップ戦略**
    - 日次自動バックアップの実装
    - 重要データの複数箇所保存
- **監視・アラート**
    - データベース容量の監視
    - エラーログの定期確認
    - レスポンス時間の監視
- **マイグレーション管理**

```python
# Flask-Migrateを使用したマイグレーション例
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

### 6. テスト環境での注意点

- **テストデータの分離**
    - 本番データとテストデータの完全分離
    - テスト後のデータクリーンアップ自動化
- **単体テスト例**

```python
import unittest
from app import create_app, db
from models import User, LineLog

class DatabaseTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app('testing')
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_user_line_log_relationship(self):
        # ユーザー作成
        user = User(line_user_id='test_user_123')
        db.session.add(user)
        db.session.commit()
        
        # LINE送信履歴作成
        log = LineLog(user_id=user.user_id, message_type='text', response_status='success')
        db.session.add(log)
        db.session.commit()
        
        # リレーション確認
        self.assertEqual(len(user.line_logs), 1)
        self.assertEqual(log.user.line_user_id, 'test_user_123')
```

---

## 更新履歴

| 日付 | 内容 | 担当者 |
| --- | --- | --- |
| 2025/07/23 | 初版作成 | るい |
| 2025/07/23 | 改編 | るい |
| 2025/07/24 | 改編 | るい |

---

以下、必要あれば

## 意思決定ログ