# TODO: チームに共有後コメントアウト削除
FROM python:3.11-slim

WORKDIR /app

# システムパッケージの更新とSQLite3のインストール
RUN apt-get update && \
  apt-get install -y sqlite3 curl && \
  apt-get clean && \
  rm -rf /var/lib/apt/lists/*

# requirements.txtをコピーして依存関係をインストール
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# アプリケーションコードをコピー
COPY ./app /app

# 必要なディレクトリの作成
RUN mkdir -p /app/data /app/logs && \
  chmod 755 /app/data /app/logs

# 非rootユーザーの作成（セキュリティ向上）
RUN useradd -m -u 1000 appuser && \
  chown -R appuser:appuser /app
USER appuser

# ポート公開
EXPOSE 8000

# データベース初期化とアプリケーション起動
CMD ["sh", "-c", "python database/models.py && uvicorn main:app --host 0.0.0.0 --port 8000 --reload"]
