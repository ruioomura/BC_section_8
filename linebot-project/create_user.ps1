# create_user.ps1
Write-Host "🚀 LINE Bot ユーザー作成を開始します..."

# Dockerコンテナ状態確認
Write-Host "🔍 Dockerコンテナ状態確認..."
docker-compose ps

# API接続確認
Write-Host "🌐 LINE Bot API接続確認..."
try {
    $healthCheck = Invoke-RestMethod -Uri "http://localhost:8000/" -Method GET
    Write-Host "✅ API接続成功: $($healthCheck.message)"
} catch {
    Write-Host "❌ API接続失敗"
    exit 1
}

# JSON データ作成
Write-Host "📝 ユーザーデータ準備..."
$userData = @{
    line_user_id = "linebot_user_001"  # 変更
    display_name = "LINE Botテストユーザー"  # 変更
    prefecture = "東京都"
    city = "渋谷区"
}

$body = $userData | ConvertTo-Json
Write-Host "送信データ:"
Write-Host $body

# ユーザー作成実行
Write-Host "👤 LINE Bot ユーザー作成実行..."
try {
    $response = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/users/" -Method POST -Body $body -ContentType "application/json"
    Write-Host "✅ ユーザー作成成功:"
    Write-Host ($response | ConvertTo-Json -Depth 3)
    
    # 作成確認
    Write-Host "🔍 作成ユーザー確認..."
    $user = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/users/linebot_user_001" -Method GET  # 変更
    Write-Host "確認結果:"
    Write-Host ($user | ConvertTo-Json -Depth 2)
    
} catch {
    Write-Host "❌ エラー発生:"
    Write-Host $_.Exception.Message
    
    # エラー詳細表示
    if ($_.Exception.Response) {
        $reader = New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())
        $responseBody = $reader.ReadToEnd()
        Write-Host "エラー詳細: $responseBody"
    }
}

Write-Host "🏁 LINE Bot ユーザー作成処理完了"
