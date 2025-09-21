@echo off
echo ===============================================
echo    DEAL FINDER - INICIALIZACAO COMPLETA
echo ===============================================
echo.

echo [1/2] Executando busca por promocoes...
python main.py --run-once

echo.
echo [2/2] Iniciando servidor dashboard...
echo Dashboard disponivel em: http://localhost:8000
echo Pressione Ctrl+C para parar o servidor
echo.

python main.py --dashboard