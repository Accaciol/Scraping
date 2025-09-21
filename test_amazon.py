"""
Teste específico para o Amazon scraper atualizado
"""

import asyncio
from scrapers.amazon_scraper import AmazonScraper

async def test_amazon():
    """Testa o scraper da Amazon atualizado"""
    
    # Configuração do scraper
    site_config = {
        'name': 'Amazon',
        'enabled': True,
        'delay': 2
    }
    
    scraper = AmazonScraper(site_config)
    
    try:
        print("🔍 Testando Amazon scraper com Selenium...")
        products = await scraper.search_products("notebook")
        
        print(f"\n✅ Encontrados {len(products)} produtos:")
        
        for i, product in enumerate(products[:5], 1):
            print(f"\n{i}. {product['title']}")
            print(f"   💰 Preço: R$ {product['price']:.2f}")
            if product['original_price'] != product['price']:
                discount = ((product['original_price'] - product['price']) / product['original_price']) * 100
                print(f"   💸 Preço original: R$ {product['original_price']:.2f} (desconto de {discount:.1f}%)")
            print(f"   🔗 URL: {product['url'][:100]}...")
    
    except Exception as e:
        print(f"❌ Erro no teste: {e}")

if __name__ == "__main__":
    asyncio.run(test_amazon())