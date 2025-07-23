# create_user.ps1
Write-Host "ユーザー作成を開始します..."

# JSON 繝・・繧ｿ菴懈・
$userData = @{
    line_user_id = "test_user_123"
    display_name = "テストユーザー"
    prefecture = "東京都"
    city = "渋谷区"
}

$body = $userData | ConvertTo-Json
Write-Host "送信データ:"
Write-Host $body

try {
    # API呼び出し
    $response = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/users/" -Method POST -Body $body -ContentType "application/json"
    Write-Host "ユーザー作成成功:"
    Write-Host ($response | ConvertTo-Json -Depth 3)
} catch {
    Write-Host "エラー発生:"
    Write-Host $_.Exception.Message
}
