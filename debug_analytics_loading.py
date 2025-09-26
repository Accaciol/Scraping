#!/usr/bin/env python3
"""
Teste de Diagnóstico para Problemas na Tela de Analytics
"""
import requests
import time
import json

def test_analytics_loading():
    """Testa o carregamento da tela de analytics"""
    print("🔍 Iniciando diagnóstico da tela de analytics...\n")
    
    base_url = "http://localhost:8001"
    
    # Teste 1: Verificar se API analytics está funcionando
    print("1️⃣ Testando API de Analytics...")
    try:
        response = requests.get(f"{base_url}/api/v2/analytics", timeout=10)
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ API funcionando - {data.get('summary', {}).get('deals_24h', 0)} deals encontrados")
            
            # Verificar estrutura dos dados
            required_keys = ['summary', 'categories', 'site_stats', 'top_deals', 'daily_trends']
            missing_keys = [key for key in required_keys if key not in data]
            
            if missing_keys:
                print(f"   ⚠️ Chaves faltando na resposta: {missing_keys}")
            else:
                print(f"   ✅ Estrutura de dados completa")
                
                # Verificar se há dados suficientes
                if len(data.get('categories', {})) == 0:
                    print(f"   ⚠️ Nenhuma categoria encontrada")
                else:
                    print(f"   ✅ {len(data['categories'])} categorias encontradas")
                    
                if len(data.get('top_deals', [])) == 0:
                    print(f"   ⚠️ Nenhum top deal encontrado")
                else:
                    print(f"   ✅ {len(data['top_deals'])} top deals encontrados")
        else:
            print(f"   ❌ API retornou erro: {response.status_code}")
            print(f"   Resposta: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Erro na requisição: {e}")
    
    print()
    
    # Teste 2: Verificar se a página HTML está sendo servida
    print("2️⃣ Testando página do dashboard...")
    try:
        response = requests.get(f"{base_url}/", timeout=10)
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            content = response.text
            
            # Verificar se os elementos necessários estão no HTML
            if 'id="analytics-section"' in content:
                print("   ✅ Seção de analytics encontrada no HTML")
            else:
                print("   ❌ Seção de analytics não encontrada no HTML")
                
            if 'id="categoriesChart"' in content:
                print("   ✅ Canvas para gráfico de categorias encontrado")
            else:
                print("   ❌ Canvas para gráfico de categorias não encontrado")
                
            if 'Chart.js' in content or 'chart.js' in content:
                print("   ✅ Chart.js incluído na página")
            else:
                print("   ❌ Chart.js não encontrado na página")
                
            if '/static/dashboard.js' in content:
                print("   ✅ Script dashboard.js incluído")
            else:
                print("   ❌ Script dashboard.js não encontrado")
        else:
            print(f"   ❌ Página retornou erro: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Erro na requisição: {e}")
    
    print()
    
    # Teste 3: Verificar se arquivo JS está acessível
    print("3️⃣ Testando arquivo JavaScript...")
    try:
        response = requests.get(f"{base_url}/static/dashboard.js", timeout=10)
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            content = response.text
            
            # Verificar se funções necessárias estão no JS
            if 'loadAnalytics' in content:
                print("   ✅ Função loadAnalytics encontrada")
            else:
                print("   ❌ Função loadAnalytics não encontrada")
                
            if 'createCategoriesChart' in content:
                print("   ✅ Função createCategoriesChart encontrada")
            else:
                print("   ❌ Função createCategoriesChart não encontrada")
                
            if 'displayTopDeals' in content:
                print("   ✅ Função displayTopDeals encontrada")
            else:
                print("   ❌ Função displayTopDeals não encontrada")
        else:
            print(f"   ❌ Arquivo JS retornou erro: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Erro na requisição: {e}")
    
    print()
    
    # Teste 4: Simular ação de click na seção analytics
    print("4️⃣ Testando simulação de dados para analytics...")
    try:
        # Fazer uma requisição adicional para verificar se há latência
        start_time = time.time()
        response = requests.get(f"{base_url}/api/v2/analytics", timeout=10)
        end_time = time.time()
        
        latency = (end_time - start_time) * 1000
        print(f"   Latência da API: {latency:.2f}ms")
        
        if latency > 5000:  # 5 segundos
            print("   ⚠️ API muito lenta, pode causar timeout no frontend")
        elif latency > 2000:  # 2 segundos
            print("   ⚠️ API lenta, pode afetar experiência do usuário")
        else:
            print("   ✅ API com boa performance")
            
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Erro no teste de performance: {e}")
    
    print("\n" + "="*50)
    print("📋 RESUMO DO DIAGNÓSTICO")
    print("="*50)
    print("Se todos os testes passaram mas a tela ainda não carrega:")
    print("1. Verifique o console do navegador (F12)")
    print("2. Verifique se há erros JavaScript")
    print("3. Certifique-se de que está clicando na aba 'Analytics'")
    print("4. Tente fazer um hard refresh (Ctrl+F5)")
    print("5. Verifique se há bloqueadores de JavaScript")

if __name__ == "__main__":
    test_analytics_loading()