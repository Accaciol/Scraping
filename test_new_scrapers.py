#!/usr/bin/env python3
"""
Teste dos novos scrapers implementados
"""

import asyncio
import sys
import os

# Adicionar o diretório raiz ao path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scrapers.magazineluiza_scraper import MagazineLuizaScraper
from scrapers.casasbahia_scraper import CasasBahiaScraper
from scrapers.submarino_scraper import SubmarinoScraper
from scrapers.americanas_scraper import AmericanasScraper

async def test_scraper(scraper_class, site_name, search_term="smartphone"):
    """Testa um scraper específico"""
    print(f"\n🧪 Testando {site_name}")
    print("=" * 50)
    
    config = {
        'name': site_name,
        'delay': 1  # Delay menor para testes
    }
    
    try:
        scraper = scraper_class(config)
        products = await scraper.search_products(search_term)
        
        print(f"✅ {len(products)} produtos encontrados")
        
        if products:
            print("\n📦 Exemplos de produtos:")
            for i, product in enumerate(products[:3]):  # Mostrar apenas 3 exemplos
                print(f"{i+1}. {product.get('title', 'Sem título')[:50]}...")
                print(f"   💰 R$ {product.get('price', 0):.2f}")
                print(f"   🔗 {product.get('url', 'Sem URL')[:50]}...")
                print()
        else:
            print("❌ Nenhum produto encontrado")
            
    except Exception as e:
        print(f"❌ Erro ao testar {site_name}: {e}")

async def test_all_scrapers():
    """Testa todos os novos scrapers"""
    print("🚀 Testando Novos Scrapers")
    print("=" * 60)
    
    scrapers_to_test = [
        (MagazineLuizaScraper, "Magazine Luiza"),
        (CasasBahiaScraper, "Casas Bahia"),
        (SubmarinoScraper, "Submarino"),
        (AmericanasScraper, "Americanas")
    ]
    
    for scraper_class, site_name in scrapers_to_test:
        await test_scraper(scraper_class, site_name)
        await asyncio.sleep(2)  # Pausa entre testes
    
    print("\n" + "=" * 60)
    print("✅ Testes concluídos!")
    print("\n💡 Próximos passos:")
    print("1. Se os scrapers funcionaram, execute: python main.py --run-once")
    print("2. Para ver os resultados: python main.py --dashboard")
    print("3. Acesse http://localhost:8000 para usar os filtros")

if __name__ == "__main__":
    asyncio.run(test_all_scrapers())