#!/usr/bin/env python3
"""
Script para executar todos os testes automatizados
"""
import subprocess
import sys
import os

def run_all_tests():
    """Executa todos os testes do projeto"""
    print("🚀 Executando todos os testes automatizados do Deal Finder\n")
    print("=" * 60)
    
    test_files = [
        ("APIs", "test_apis.py"),
        ("Filtros", "test_unit.py")
    ]
    
    all_passed = True
    results = {}
    
    for test_name, test_file in test_files:
        print(f"\n📋 Executando testes: {test_name}")
        print("-" * 40)
        
        try:
            result = subprocess.run([
                sys.executable, '-m', 'pytest', test_file, '-v', '--tb=short'
            ], capture_output=True, text=True, cwd=os.path.dirname(os.path.abspath(__file__)))
            
            if result.returncode == 0:
                print(f"✅ {test_name}: PASSOU")
                results[test_name] = "PASSOU"
            else:
                print(f"❌ {test_name}: FALHOU")
                results[test_name] = "FALHOU"
                all_passed = False
                
                # Mostra detalhes do erro
                if result.stdout:
                    print("Saída:")
                    print(result.stdout)
                if result.stderr:
                    print("Erros:")
                    print(result.stderr)
                    
        except Exception as e:
            print(f"❌ {test_name}: ERRO - {e}")
            results[test_name] = f"ERRO - {e}"
            all_passed = False
    
    # Resumo final
    print("\n" + "=" * 60)
    print("📊 RESUMO DOS TESTES")
    print("=" * 60)
    
    for test_name, status in results.items():
        status_icon = "✅" if status == "PASSOU" else "❌"
        print(f"{status_icon} {test_name}: {status}")
    
    print("-" * 60)
    if all_passed:
        print("🎉 TODOS OS TESTES PASSARAM!")
        print("✨ Sistema está funcionando corretamente!")
    else:
        print("⚠️  ALGUNS TESTES FALHARAM!")
        print("🔧 Verifique os erros acima e corrija antes de continuar.")
    
    return all_passed

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)