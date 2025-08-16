# PowerShell скрипт для запуска клиента с установкой переменной окружения

Write-Host "🔧 Устанавливаю переменную окружения DEEPSEEK_API_KEY..." -ForegroundColor Green
$env:DEEPSEEK_API_KEY = "KEY_HERE"

Write-Host "✅ Переменная окружения установлена: $env:DEEPSEEK_API_KEY" -ForegroundColor Green
Write-Host ""

Write-Host "🚀 Запускаю клиент..." -ForegroundColor Yellow
Write-Host ""

try {
    python client.py
}
catch {
    Write-Host "❌ Ошибка при запуске клиента: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "👋 Клиент завершен." -ForegroundColor Cyan
Write-Host "Нажмите любую клавишу для выхода..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
