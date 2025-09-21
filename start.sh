#!/bin/bash

echo "==============================================="
echo "    DEAL FINDER - INICIALIZAÇÃO COMPLETA"
echo "==============================================="
echo

echo "[1/2] Executando busca por promoções..."
python main.py --run-once

echo
echo "[2/2] Iniciando servidor dashboard..."
echo "Dashboard disponível em: http://localhost:8000"
echo "Pressione Ctrl+C para parar o servidor"
echo

python main.py --dashboard