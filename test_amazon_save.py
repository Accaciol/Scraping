"""
Teste apenas Amazon para verificar se os títulos estão sendo salvos corretamente
"""

import asyncio
from scrapers.amazon_scraper import AmazonScraper
from price_monitor.price_tracker import PriceTracker
from config.settings import Settings

async def test_amazon_only():
    """Testa apenas o Amazon scraper e salva no banco"""
    
    # Configuração do scraper
    site_config = {
        'name': 'Amazon',
        'enabled': True,
        'delay': 2
    }
    
    scraper = AmazonScraper(site_config)
    settings = Settings()
    price_tracker = PriceTracker(settings)
    
    try:
        print("🔍 Testando Amazon scraper...")
        products = await scraper.search_products("fone de ouvido")
        
        print(f"\n✅ Encontrados {len(products)} produtos:")
        
        for i, product in enumerate(products[:3], 1):
            print(f"\n{i}. {product['title']}")
            print(f"   💰 Preço: R$ {product['price']:.2f}")
            print(f"   🔗 URL: {product['url'][:100]}...")
        
        # Salva no banco
        print("\n💾 Salvando no banco de dados...")
        deals = price_tracker.analyze_deals(products)
        
        print(f"✅ {len(products)} produtos salvos!")
        print(f"🎯 {len(deals)} ofertas detectadas!")
        
    except Exception as e:
        print(f"❌ Erro no teste: {e}")

if __name__ == "__main__":
    asyncio.run(test_amazon_only())