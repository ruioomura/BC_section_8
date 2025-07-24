## 1. 概要

このアプリは、LINE 上で動作する「サムライ風チャットボット」です。  
ユーザーが送信したメッセージに対して、サムライの口調で親しみやすく返答します。

天気に関する質問には、外部 API（OpenWeatherMap）から取得した情報をもとに、  
現在の気温・天候・湿度などをわかりやすく伝えます。

また、OpenAI API を活用することで、自然な対話や案内、サポートも可能です。

---

## キャラクター紹介（サムライ）

この Bot では、ユーザーとの会話に「サムライ」が登場します。

<img src="app/さむらいいらすと.png" alt="サムライ" width="200" />

拙者、LINE でも Chat でも返答いたす！

### らんまる — 知の道を極める小さな侍

- **名前**：らんまる
- **年齢**：10 歳
- **好きなもの**：📜 和歌、📚 歴史書、☕ 温かいお茶
- **特徴**：
  - 剣の稽古よりも本棚が大好き！
  - 豆知識を披露して、みんなをワクワクさせるのが生きがい
  - 「武士道とは、知の道なり」と信じている
- **口ぐせ**：「それはですね、平安時代に遡ると…」

---

## 2. 機能

- LINE Bot（サムライ）として、ユーザーからのメッセージに応答
- 天気情報をサムライ口調で提供（例：「本日の空模様、晴れでござる！」）
- 以下の情報を提供：
  - 現在の天気（晴れ・曇り・雨など）
  - 気温・湿度
  - 地域に応じた天気
- OpenAI API により、自然な会話やヘルプメッセージにも対応

---

## 3. 技術スタック

- クライアント: LINE Messaging API（Bot）　　- LINE 上で動くチャットボット
- バックエンド: FastAPI（Python）　　　　　　- 高速で開発しやすい Web フレームワーク
- AI: OpenAI API 　　　　　　　　　　　　　 　- 会話や文章生成が得意な AI サービス
- 外部 API: OpenWeatherMap（天気情報）　　　- 天気データを取得
- その他ツール:
  - Docker - 開発環境や DB をコンテナで管理
  - ngrok - ローカルサーバーを外部に公開
- バージョン管理・共有: GitHub

---

## 4. ディレクトリ構成

```

linebot-project/
├── app/
│   ├── main.py                 # FastAPIメインアプリケーション
│   ├── models/                 # データベースモデル
│   │   ├── conversation.py     # 会話履歴を管理するモデル（仮）
│   ├── routers/
│   │   ├── webhook.py          # LINE Webhook(FastAPI のルーター)
│   │   └── health.py           # ヘルスチェック
│   ├── services/               # ビジネスロジック
│   │   ├── command_handler.py  # コマンド処理モジュール
│   │   ├── context_builder.py  # 検索と天気を繋ぐ
│   │   ├── external_api_manager.py # 外部API連携モジュール
│   │   ├── google_search_service.py # Google検索APIを使って検索結果を取得・整形する
│   │   ├── openai_service.py   # OpenAI API処理
│   │   ├── rate_limiter.py.    # 連続リクエストを一定時間制限する
│   │   ├── response_formatter.py #	検索結果からタイトルとリンクのみを抽出・整形する整形用
│   │   ├── response_generator.py #検索結果からユーザー向けの応答メッセージを生成
│   │   ├── search_filter.py.   #	検索結果から不要なデータを除外する
│   │   ├── search_result_parser.py #Google 検索APIの結果からタイトル・リンクなどを抽出
│   │   └── weather_service.py. # OpenWeatherMap API を使って天気情報を取得するサービス層
│   ├── utils/                  # ユーティリティ関数
│   │   └── logger.py           # ログ設定
│   └── config.py               # 設定ファイル
├── compose.yml                 # Docker Compose V2形式
├── Dockerfile                  # Dockerイメージ定義
├── requirements.txt            # Python依存関係
├── .env.example                # 環境変数テンプレート
├── .gitignore
└── docs/
    ├── DB-design.md       # データベース設計書
```

---

## 5. 事前準備・必要ツール

- Git
- Docker Desktop
- ngrok アカウント（無料）
- Python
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
