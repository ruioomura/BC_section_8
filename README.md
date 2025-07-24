## 1. 概要

このアプリは、LINE Bot を通じてユーザーに天気情報を伝えるアプリです。

外部 API（OpenWeatherMap）から取得した天気情報を、日本語で親しみやすく返信します。

---

## 2. 機能

- 天気は OpenWeatherMap API を使用して取得
- 回答文は日本語でカジュアルな口調
- 気温、天候、湿度などの情報を含む

---

## 3. 技術スタック

- クライアント: LINE Messaging API（Bot） - LINE 上で動くチャットボット
- バックエンド: FastAPI（Python） - 高速で開発しやすい Web フレームワーク
- AI: OpenAI API（gpt-3.5-turbo） - 会話や文章生成が得意な AI サービス
- 外部 API: OpenWeatherMap（天気情報） - 天気データを取得
- その他ツール:
  - Docker - 開発環境や DB をコンテナで管理
  - ngrok - ローカルサーバーを外部に公開
- バージョン管理・共有: GitHub

---

## 4. ディレクトリ構成

```

linebot-project/
├── app/
│   ├── main.py              # FastAPIメインアプリケーション
│   ├── models/              # データベースモデル
│   │   ├── __init__.py
│   │   ├── database.py      # DB接続設定
│   │   └── user.py          # ユーザーモデル
│   ├── routers/             # APIルーター
│   │   ├── __init__.py
│   │   ├── webhook.py       # LINE Webhook
│   │   └── health.py        # ヘルスチェック
│   ├── services/            # ビジネスロジック
│   │   ├── __init__.py
│   │   ├── line_service.py  # LINE API処理
│   │   └── openai_service.py # OpenAI API処理
│   ├── utils/               # ユーティリティ関数
│   │   ├── __init__.py
│   │   └── logger.py        # ログ設定
│   └── config.py            # 設定ファイル
├── compose.yml              # Docker Compose V2形式
├── Dockerfile               # Dockerイメージ定義
├── requirements.txt         # Python依存関係
├── .env.example             # 環境変数テンプレート
├── .gitignore               # Git無視ファイル
├── README.md                # プロジェクト説明書
└── docs/                    # チーム開発用ドキュメント
    ├── setup-guide.md       # セットアップガイド
    ├── team-rules.md        # チーム開発ルール
    └── troubleshooting.md   # トラブルシューティング
```

---

## 5. 事前準備・必要ツール

- Git
- Docker Desktop
- ngrok アカウント（無料）
- Python 3.11.4
- VSCode などのエディタ

---

## **6. セットアップ手順**

```bash
# 1. リポジトリをクローン
git clone https://github.com/ms-engineer-bc25-06/teamB_section8.git

cd teamB_section8/linebot-project

# 2. 環境変数ファイルを作成
cp .env.example .env
# → OpenAIキー、LINEチャンネルID、天気APIキーなどを記入

# 3. アプリ起動(Docker）
docker compose up --build
→ブラウザで http://localhost:8000 を開き、ヘルスチェックを確認

# 4.ngrokを起動し、表示されたURLをLINEのWebhookに設定
ngrok http 8000
→表示された https://xxxx.ngrok.io をLINE DevelopersのWebhook URL欄に登録してください
```

---

## 7. API 仕様

| メソッド | エンドポイント | 概要                           |
| -------- | -------------- | ------------------------------ |
| POST     | /webhook       | LINE からの Webhook 受信       |
| GET      | /health        | サーバー稼働確認               |
| POST     | /chat          | ユーザーメッセージを AI に送信 |

詳しくは API 仕様書を参照。※簡易表形式（別途 swagger, Redoc 参照が多い）

---

## 8. 開発ルール

### コミットメッセージ

- add: 新規ファイル、機能追加
- fix : バグ訂正
- update : 機能訂正（バグではない）
- remove : 削除　（ファイル）

### 再ビルドが必要な場合

以下のファイルが更新されたら再ビルド

- Dockerfile
- requirements.txt
- requirements-dev.txt

```bash
# 手順
git pull
docker-compose build
docker-compose up -d
```

### 開発 Tips

- `.py`  のみの変更なら再ビルド不要。保存で自動リロード。
- コミットメッセージで再ビルドが必要かわかるように

```bash
# ビルド必要な変更
git commit -m "update: requirements.txt に requests 追加（要ビルド）"

# ビルド不要な変更
git commit -m "fix: OpenAI応答の調整"
```

---

## 9. トラブルシューティング

- `Webhookが通らない` → ngrok の URL が最新か？ `/webhook`  を付け忘れていないか？
- `天気が返らない` → .env ファイルの API キー設定を確認
- `OpenAI応答が来ない` → 残高切れやトークン数超過の可能性

---

## 10. 連絡先・サポート

問題は GitHub の Issue またはチームの Notion・Discord で共有してください

---
