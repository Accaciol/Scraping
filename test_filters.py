#!/usr/bin/env python3
"""
Script para testar os filtros da API
"""

import requests
import json
import time

def test_filters():
    base_url = "http://localhost:8000"
    
    print("🧪 Testando Sistema de Filtros")
    print("=" * 50)
    
    # Aguardar servidor inicializar
    time.sleep(2)
    
    try:
        # Teste 1: Buscar todas as ofertas
        print("\n1. Buscando todas as ofertas...")
        response = requests.get(f"{base_url}/api/deals")
        data = response.json()
        print(f"   ✅ Total de ofertas: {data['count']}")
        
        # Teste 2: Filtrar por site
        print("\n2. Filtrando por site Amazon...")
        response = requests.get(f"{base_url}/api/deals?site=amazon")
        data = response.json()
        print(f"   ✅ Ofertas da Amazon: {data['count']}")
        
        # Teste 3: Filtrar por categoria
        print("\n3. Filtrando por categoria smartphone...")
        response = requests.get(f"{base_url}/api/deals?category=smartphone")
        data = response.json()
        print(f"   ✅ Ofertas de smartphone: {data['count']}")
        
        # Teste 4: Filtrar por desconto mínimo
        print("\n4. Filtrando por desconto mínimo de 10%...")
        response = requests.get(f"{base_url}/api/deals?min_discount=10")
        data = response.json()
        print(f"   ✅ Ofertas com desconto >= 10%: {data['count']}")
        
        # Teste 5: Buscar por nome
        print("\n5. Buscando por 'samsung'...")
        response = requests.get(f"{base_url}/api/deals?search=samsung")
        data = response.json()
        print(f"   ✅ Ofertas com 'samsung': {data['count']}")
        
        # Teste 6: Filtros combinados
        print("\n6. Testando filtros combinados...")
        response = requests.get(f"{base_url}/api/deals?site=amazon&min_discount=5&search=smartphone")
        data = response.json()
        print(f"   ✅ Amazon + smartphone + desconto >= 5%: {data['count']}")
        
        # Teste 7: Opções de filtros
        print("\n7. Testando endpoint de opções...")
        response = requests.get(f"{base_url}/api/filters")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Sites disponíveis: {data.get('sites', [])}")
            print(f"   ✅ Categorias disponíveis: {data.get('categories', [])}")
        else:
            print(f"   ❌ Erro ao buscar opções: {response.status_code}")
        
        print("\n" + "=" * 50)
        print("✅ Todos os testes concluídos!")
        print("\n🌐 Acesse http://localhost:8000 para usar a interface web")
        
    except requests.exceptions.ConnectionError:
        print("❌ Erro: Não foi possível conectar ao servidor.")
        print("   Certifique-se de que o dashboard está rodando:")
        print("   python main.py --dashboard")
        
    except Exception as e:
        print(f"❌ Erro inesperado: {e}")

if __name__ == "__main__":
    test_filters()