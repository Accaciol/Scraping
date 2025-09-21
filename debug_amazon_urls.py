"""
Debug específico para URLs da Amazon
"""

import asyncio
from scrapers.amazon_scraper import AmazonScraper

async def debug_amazon_urls():
    """Debug para ver como extrair URLs da Amazon"""
    
    site_config = {
        'name': 'Amazon',
        'enabled': True,
        'delay': 2
    }
    
    scraper = AmazonScraper(site_config)
    
    try:
        print("🔍 Testando extração de URLs da Amazon...")
        products = await scraper.search_products("fone bluetooth")
        
        print(f"\n✅ Encontrados {len(products)} produtos:")
        
        for i, product in enumerate(products[:3], 1):
            print(f"\n{i}. {product['title'][:80]}...")
            print(f"   💰 Preço: R$ {product['price']:.2f}")
            print(f"   🔗 URL: {product['url']}")
            print(f"   🖼️ Imagem: {product['image_url'][:100]}...")
    
    except Exception as e:
        print(f"❌ Erro no teste: {e}")

if __name__ == "__main__":
    asyncio.run(debug_amazon_urls())