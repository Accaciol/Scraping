#!/usr/bin/env python3
"""
Teste direto da funcionalidade de analytics sem servidor web
"""
import sys
sys.path.append('.')

from price_monitor.price_tracker import PriceTracker
from datetime import datetime, timedelta

def test_analytics_directly():
    """Testa diretamente a funcionalidade de analytics"""
    print("🔍 Testando funcionalidade de analytics diretamente...\n")
    
    # Configuração
    class SimpleSettings:
        def get_database_path(self):
            return "data/deals.db"
    
    settings = SimpleSettings()
    price_tracker = PriceTracker(settings)
    
    try:
        # Buscar deals
        print("1️⃣ Buscando deals das últimas 24 horas...")
        deals_24h = price_tracker.get_recent_deals(24)
        print(f"   ✅ {len(deals_24h)} deals encontrados")
        
        print("\n2️⃣ Buscando deals dos últimos 7 dias...")
        deals_7d = price_tracker.get_recent_deals(168)
        print(f"   ✅ {len(deals_7d)} deals encontrados")
        
        # Analisar categorias
        print("\n3️⃣ Analisando categorias...")
        categories = {}
        for deal in deals_7d:
            title = deal.get('title', '').lower()
            category = 'outros'
            
            if any(word in title for word in ['smartphone', 'celular', 'iphone']):
                category = 'smartphones'
            elif any(word in title for word in ['notebook', 'laptop']):
                category = 'notebooks'
            elif any(word in title for word in ['tv', 'televisão']):
                category = 'tv'
            elif any(word in title for word in ['fone', 'headphone']):
                category = 'áudio'
            elif any(word in title for word in ['tênis', 'sapato']):
                category = 'calçados'
            
            categories[category] = categories.get(category, 0) + 1
        
        print(f"   ✅ Categorias encontradas: {categories}")
        
        # Analisar sites
        print("\n4️⃣ Analisando performance por site...")
        site_stats = {}
        for deal in deals_7d:
            site = deal.get('site', 'unknown')
            if site not in site_stats:
                site_stats[site] = {
                    'count': 0,
                    'avg_discount': 0,
                    'total_discount': 0
                }
            site_stats[site]['count'] += 1
            site_stats[site]['total_discount'] += deal.get('discount_percentage', 0)
        
        # Calcular médias
        for site, stats in site_stats.items():
            if stats['count'] > 0:
                stats['avg_discount'] = stats['total_discount'] / stats['count']
        
        print(f"   ✅ Sites analisados:")
        for site, stats in site_stats.items():
            print(f"      {site}: {stats['count']} deals, {stats['avg_discount']:.1f}% desconto médio")
        
        # Top deals
        print("\n5️⃣ Encontrando top deals...")
        top_deals = sorted(deals_7d, key=lambda x: x.get('discount_percentage', 0), reverse=True)[:5]
        print(f"   ✅ Top 5 deals:")
        for i, deal in enumerate(top_deals, 1):
            print(f"      {i}. {deal.get('title', 'N/A')[:50]}... - {deal.get('discount_percentage', 0):.1f}%")
        
        # Verificar se há dados suficientes para visualização
        print("\n" + "="*50)
        print("📊 VERIFICAÇÃO PARA DASHBOARD")
        print("="*50)
        
        if len(deals_24h) == 0:
            print("❌ Problema: Nenhum deal encontrado nas últimas 24h")
            print("   Solução: Execute o scraper para coletar dados")
        else:
            print(f"✅ {len(deals_24h)} deals disponíveis para dashboard")
        
        if len(categories) == 0:
            print("❌ Problema: Nenhuma categoria identificada")
        else:
            print(f"✅ {len(categories)} categorias disponíveis para gráfico")
        
        if len(site_stats) == 0:
            print("❌ Problema: Nenhum site identificado")
        else:
            print(f"✅ {len(site_stats)} sites disponíveis para gráfico")
        
        if len(top_deals) == 0:
            print("❌ Problema: Nenhum top deal disponível")
        else:
            print(f"✅ {len(top_deals)} top deals disponíveis para tabela")
        
        # Simular resposta da API
        analytics_response = {
            "success": True,
            "summary": {
                "deals_24h": len(deals_24h),
                "deals_7d": len(deals_7d),
                "avg_discount_24h": sum(d.get('discount_percentage', 0) for d in deals_24h) / len(deals_24h) if deals_24h else 0,
            },
            "site_stats": site_stats,
            "top_deals": top_deals[:10],
            "categories": categories
        }
        
        print("\n📋 RESPOSTA DA API SIMULADA:")
        print(f"Deals 24h: {analytics_response['summary']['deals_24h']}")
        print(f"Deals 7d: {analytics_response['summary']['deals_7d']}")
        print(f"Desconto médio 24h: {analytics_response['summary']['avg_discount_24h']:.1f}%")
        print(f"Categorias: {len(analytics_response['categories'])}")
        print(f"Sites: {len(analytics_response['site_stats'])}")
        print(f"Top deals: {len(analytics_response['top_deals'])}")
        
        print("\n🎯 CONCLUSÃO:")
        if (len(deals_24h) > 0 and len(categories) > 0 and len(site_stats) > 0):
            print("✅ Dados suficientes para carregar a tela de analytics!")
            print("📍 O problema pode estar no frontend (JavaScript/Chart.js)")
            print("📍 Verifique:")
            print("   1. Console do navegador (F12)")
            print("   2. Se está clicando na aba 'Analytics'")
            print("   3. Se Chart.js está carregando")
            print("   4. Se há erros na função loadAnalytics()")
        else:
            print("❌ Dados insuficientes para analytics")
            print("📍 Execute primeiro: python main.py --run-once")
        
    except Exception as e:
        print(f"❌ Erro durante teste: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_analytics_directly()