#!/usr/bin/env python3
"""
Teste específico da tela de Analytics
Verifica se todos os componentes estão funcionando
"""

import requests
import json
from datetime import datetime

def test_analytics_api():
    """Testa a API de analytics"""
    try:
        print("🔍 Testando API de Analytics...")
        
        response = requests.get("http://localhost:8001/api/v2/analytics", timeout=10)
        
        if response.status_code != 200:
            print(f"❌ Status HTTP: {response.status_code}")
            return False
        
        data = response.json()
        
        # Verificar estrutura esperada
        required_keys = ['success', 'summary', 'site_stats', 'top_deals', 'daily_trends', 'categories']
        missing_keys = [key for key in required_keys if key not in data]
        
        if missing_keys:
            print(f"❌ Chaves faltando: {missing_keys}")
            return False
        
        print("✅ Estrutura da API OK")
        
        # Verificar dados específicos
        summary = data['summary']
        print(f"📊 Deals 24h: {summary.get('deals_24h', 0)}")
        print(f"📊 Desconto médio: {summary.get('avg_discount_24h', 0):.1f}%")
        
        site_stats = data['site_stats']
        print(f"📊 Sites: {list(site_stats.keys())}")
        
        categories = data['categories']
        print(f"📊 Categorias: {list(categories.keys())}")
        
        top_deals = data['top_deals']
        print(f"📊 Top deals: {len(top_deals)} ofertas")
        
        daily_trends = data['daily_trends']
        print(f"📊 Tendências diárias: {len(daily_trends)} dias")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro na API: {e}")
        return False

def test_dashboard_analytics_page():
    """Testa se a página do dashboard carrega a seção analytics"""
    try:
        print("\n🖥️ Testando página do Dashboard...")
        
        response = requests.get("http://localhost:8001/", timeout=10)
        
        if response.status_code != 200:
            print(f"❌ Status HTTP: {response.status_code}")
            return False
        
        html = response.text
        
        # Verificar elementos necessários para analytics
        required_elements = [
            'categoriesChart',
            'performanceChart', 
            'top-deals-table',
            'analytics-section'
        ]
        
        missing_elements = []
        for element in required_elements:
            if element not in html:
                missing_elements.append(element)
        
        if missing_elements:
            print(f"❌ Elementos HTML faltando: {missing_elements}")
            return False
        
        print("✅ Elementos HTML encontrados")
        
        # Verificar se Chart.js está incluído
        if 'chart.js' not in html.lower():
            print("⚠️ Chart.js pode não estar carregado")
        else:
            print("✅ Chart.js encontrado")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro na página: {e}")
        return False

def test_chart_data_format():
    """Testa se os dados estão no formato correto para os gráficos"""
    try:
        print("\n📈 Testando formato dos dados para gráficos...")
        
        response = requests.get("http://localhost:8001/api/v2/analytics")
        data = response.json()
        
        # Testar dados de categorias (para gráfico de barras)
        categories = data['categories']
        if not categories or len(categories) == 0:
            print("⚠️ Nenhuma categoria encontrada")
        else:
            print(f"✅ Categorias: {len(categories)} items")
            for cat, count in categories.items():
                print(f"   📊 {cat}: {count}")
        
        # Testar dados de sites (para gráfico radar)
        site_stats = data['site_stats']
        if not site_stats:
            print("⚠️ Nenhum dado de site encontrado")
        else:
            print(f"✅ Sites: {len(site_stats)} sites")
            for site, stats in site_stats.items():
                avg_discount = stats.get('avg_discount', 0)
                count = stats.get('count', 0)
                print(f"   📊 {site}: {count} deals, {avg_discount:.1f}% desconto médio")
        
        # Testar top deals (para tabela)
        top_deals = data['top_deals']
        if not top_deals:
            print("⚠️ Nenhum top deal encontrado")
        else:
            print(f"✅ Top deals: {len(top_deals)} ofertas")
            for i, deal in enumerate(top_deals[:3]):  # Mostrar apenas 3
                title = deal.get('title', 'N/A')[:50] + '...' if len(deal.get('title', '')) > 50 else deal.get('title', 'N/A')
                discount = deal.get('discount_percentage', 0)
                price = deal.get('price', 0)
                print(f"   🔥 {i+1}. {title} - {discount:.0f}% OFF - R$ {price:.2f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro no formato dos dados: {e}")
        return False

def main():
    """Executa todos os testes"""
    print("🧪 TESTE DA TELA DE ANALYTICS")
    print("=" * 50)
    
    tests = [
        test_analytics_api,
        test_dashboard_analytics_page,
        test_chart_data_format
    ]
    
    results = []
    
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"❌ Erro no teste {test.__name__}: {e}")
            results.append(False)
    
    print("\n" + "=" * 50)
    print("📊 RESUMO DOS TESTES")
    print("=" * 50)
    
    passed = sum(results)
    total = len(results)
    
    print(f"✅ Testes aprovados: {passed}/{total}")
    print(f"❌ Testes falharam: {total - passed}/{total}")
    
    if all(results):
        print("🎉 Analytics funcionando perfeitamente!")
        print("\n💡 Para acessar:")
        print("   1. Abra http://localhost:8001")
        print("   2. Clique na aba 'Analytics'")
        print("   3. Verifique os gráficos e tabelas")
    else:
        print("⚠️ Alguns problemas encontrados na seção Analytics")
    
    return all(results)

if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)