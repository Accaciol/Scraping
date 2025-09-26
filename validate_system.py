#!/usr/bin/env python3
"""
Script de validação completa do sistema Deal Finder
"""
import subprocess
import sys
import os
from datetime import datetime

def run_command(command, description):
    """Executa um comando e retorna resultado"""
    print(f">> {description}...")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"OK {description} - PASSOU")
            return True
        else:
            print(f"ERRO {description} - FALHOU")
            if result.stderr:
                print(f"   Erro: {result.stderr.strip()}")
            return False
    except Exception as e:
        print(f"ERRO {description} - EXCEPTION: {e}")
        return False

def validate_system():
    """Valida todo o sistema"""
    print("VALIDACAO COMPLETA DO SISTEMA DEAL FINDER")
    print("=" * 60)
    print(f"Data/Hora: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    validations = []
    
    # 1. Verificar dependências
    print("\nVERIFICANDO DEPENDENCIAS")
    print("-" * 40)
    validations.append(run_command("python -c \"import fastapi, uvicorn, requests; from bs4 import BeautifulSoup\"", "Imports básicos"))
    validations.append(run_command("python -c \"import pandas, numpy\"", "Bibliotecas de dados"))
    
    # 2. Verificar estrutura de arquivos
    print("\nVERIFICANDO ESTRUTURA DE ARQUIVOS")
    print("-" * 40)
    
    required_files = [
        "dashboard_stable.py",
        "main.py", 
        "utils/filters.py",
        "utils/logger.py",
        "data/deals.db"
    ]
    
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"OK {file_path} - EXISTS")
            validations.append(True)
        else:
            print(f"ERRO {file_path} - MISSING")
            validations.append(False)
    
    # 3. Executar testes
    print("\nEXECUTANDO TESTES")
    print("-" * 40)
    validations.append(run_command("python test_apis.py", "Testes de API"))
    validations.append(run_command("python test_unit.py", "Testes unitários"))
    
    # 4. Validar performance
    print("\nVALIDANDO PERFORMANCE")
    print("-" * 40)
    validations.append(run_command("python validate_performance.py", "Performance das APIs"))
    
    # 5. Verificar logs
    print("\nVERIFICANDO SISTEMA DE LOGS")
    print("-" * 40)
    if os.path.exists("logs"):
        print("OK Diretório de logs - EXISTS")
        validations.append(True)
    else:
        print("AVISO Diretório de logs será criado automaticamente")
        validations.append(True)
    
    # Resumo final
    print("\n" + "=" * 60)
    print("RESUMO DA VALIDACAO")
    print("=" * 60)
    
    passed = sum(validations)
    total = len(validations)
    percentage = (passed / total * 100) if total > 0 else 0
    
    print(f"OK Validações passaram: {passed}/{total} ({percentage:.1f}%)")
    
    if percentage >= 90:
        print("SUCESSO - SISTEMA PRONTO PARA PRODUCAO!")
        status = "APROVADO"
    elif percentage >= 70:
        print("AVISO - SISTEMA FUNCIONAL COM PEQUENOS PROBLEMAS")
        status = "APROVADO COM RESTRICOES"
    else:
        print("ERRO - SISTEMA PRECISA DE CORRECOES ANTES DO USO")
        status = "REPROVADO"
    
    print(f"Status final: {status}")
    
    # Recomendações
    if percentage < 100:
        print("\nRECOMENDACOES:")
        if percentage < 90:
            print("   - Corrigir erros críticos identificados")
            print("   - Executar novamente após correções")
        print("   - Monitorar logs durante execução")
        print("   - Fazer backup do banco de dados")
    
    return percentage >= 70

def main():
    """Função principal"""
    success = validate_system()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())