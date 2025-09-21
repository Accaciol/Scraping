# Deal Finder - Script PowerShell de Inicialização Completa

Write-Host "===============================================" -ForegroundColor Cyan
Write-Host "    DEAL FINDER - INICIALIZAÇÃO COMPLETA" -ForegroundColor Cyan  
Write-Host "===============================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "[1/2] Executando busca por promoções..." -ForegroundColor Yellow
try {
    python main.py --run-once
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Busca concluída com sucesso!" -ForegroundColor Green
    } else {
        Write-Host "⚠️ Busca finalizada com avisos" -ForegroundColor Yellow
    }
} catch {
    Write-Host "❌ Erro na busca: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "[2/2] Iniciando servidor dashboard..." -ForegroundColor Yellow
Write-Host "🌐 Dashboard disponível em: http://localhost:8000" -ForegroundColor Green
Write-Host "📱 Acesso na rede: http://$(Get-NetIPConfiguration | Where-Object {$_.IPv4DefaultGateway -ne $null}).IPv4Address.IPAddress):8000" -ForegroundColor Green
Write-Host "⏹️ Pressione Ctrl+C para parar o servidor" -ForegroundColor Cyan
Write-Host ""

python main.py --dashboard