@'
# debug_api.ps1
Write-Host "🔍 API デバッグ開始..."

# 1. Dockerコンテナ状態確認
Write-Host "📋 Dockerコンテナ状態:"
docker-compose ps

# 2. API基本接続テスト
Write-Host "`n🌐 API基本接続テスト:"
try {
    $response = Invoke-RestMethod -Uri "http://localhost:8000/" -Method GET
    Write-Host "✅ 基本接続成功: $($response.message)"
} catch {
    Write-Host "❌ 基本接続失敗: $($_.Exception.Message)"
}

# 3. ヘルスチェック
Write-Host "`n💊 ヘルスチェック:"
try {
    $health = Invoke-RestMethod -Uri "http://localhost:8000/health" -Method GET
    Write-Host "✅ ヘルスチェック成功: $($health.status)"
} catch {
    Write-Host "❌ ヘルスチェック失敗: $($_.Exception.Message)"
}

# 4. デバッグ情報取得
Write-Host "`n🐛 デバッグ情報:"
try {
    $debug = Invoke-RestMethod -Uri "http://localhost:8000/debug" -Method GET
    Write-Host "✅ デバッグ情報取得成功"
    Write-Host "   ルーター読み込み: $($debug.router_loaded)"
    Write-Host "   現在のディレクトリ: $($debug.current_dir)"
} catch {
    Write-Host "❌ デバッグ情報取得失敗: $($_.Exception.Message)"
}

# 5. 統計情報テスト
Write-Host "`n📊 統計情報テスト:"
try {
    $stats = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/stats/" -Method GET
    Write-Host "✅ 統計情報取得成功"
    Write-Host "   ユーザー数: $($stats.users.total)"
} catch {
    Write-Host "❌ 統計情報取得失敗: $($_.Exception.Message)"
}



