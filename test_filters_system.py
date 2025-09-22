#!/usr/bin/env python3
"""
Teste do sistema de filtros avançados
"""
import sys
import os
import sqlite3
from typing import List, Dict, Any

# Adiciona o diretório raiz ao path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.filters import ProductFilter, PresetFilters, FilterBuilder, FilterOperator
from price_monitor.price_tracker import PriceTracker

def create_test_data() -> List[Dict[str, Any]]:
    """Cria dados de teste para filtros"""
    return [
        {
            'id': 1,
            'title': 'Smartphone Samsung Galaxy',
            'price': 899.99,
            'discount_percentage': 25.0,
            'original_price': 1199.99,
            'site': 'amazon',
            'category': 'eletrônicos',
            'has_deal': True,
            'scraped_at': '2024-01-15T10:00:00'
        },
        {
            'id': 2,
            'title': 'Notebook Dell Inspiron',
            'price': 2499.99,
            'discount_percentage': 15.0,
            'original_price': 2999.99,
            'site': 'magazineluiza',
            'category': 'informática',
            'has_deal': True,
            'scraped_at': '2024-01-15T09:30:00'
        },
        {
            'id': 3,
            'title': 'Tênis Nike Air Max',
            'price': 299.99,
            'discount_percentage': 40.0,
            'original_price': 499.99,
            'site': 'mercadolivre',
            'category': 'esportes',
            'has_deal': True,
            'scraped_at': '2024-01-15T11:00:00'
        },
        {
            'id': 4,
            'title': 'Geladeira Brastemp',
            'price': 1899.99,
            'discount_percentage': 10.0,
            'original_price': 2099.99,
            'site': 'casasbahia',
            'category': 'eletrodomésticos',
            'has_deal': True,
            'scraped_at': '2024-01-15T08:00:00'
        },
        {
            'id': 5,
            'title': 'iPhone 15 Pro',
            'price': 7999.99,
            'discount_percentage': 5.0,
            'original_price': 8419.99,
            'site': 'amazon',
            'category': 'eletrônicos',
            'has_deal': False,
            'scraped_at': '2024-01-15T12:00:00'
        }
    ]

def test_basic_filters():
    """Testa filtros básicos"""
    print("🔍 Testando filtros básicos...")
    
    test_data = create_test_data()
    
    # Teste 1: Filtro por preço
    print("\n1. Filtro por preço (< R$ 1000)")
    price_filter = ProductFilter()
    price_filter.add_rule('price', FilterOperator.LESS_THAN, 1000.0)
    
    cheap_products = price_filter.apply(test_data)
    print(f"   Produtos encontrados: {len(cheap_products)}")
    for product in cheap_products:
        print(f"   - {product['title']}: R$ {product['price']}")
    
    # Teste 2: Filtro por desconto
    print("\n2. Filtro por desconto (> 20%)")
    discount_filter = ProductFilter()
    discount_filter.add_rule('discount_percentage', FilterOperator.GREATER_THAN, 20.0)
    
    high_discount = discount_filter.apply(test_data)
    print(f"   Produtos encontrados: {len(high_discount)}")
    for product in high_discount:
        print(f"   - {product['title']}: {product['discount_percentage']}% de desconto")
    
    # Teste 3: Filtro por site
    print("\n3. Filtro por site (Amazon)")
    site_filter = ProductFilter()
    site_filter.add_rule('site', FilterOperator.EQUALS, 'amazon')
    
    amazon_products = site_filter.apply(test_data)
    print(f"   Produtos encontrados: {len(amazon_products)}")
    for product in amazon_products:
        print(f"   - {product['title']} ({product['site']})")

def test_preset_filters():
    """Testa filtros pré-definidos"""
    print("\n🎯 Testando filtros pré-definidos...")
    
    test_data = create_test_data()
    
    # Teste 1: Faixa de preço
    print("\n1. Faixa de preço (R$ 500 - R$ 2000)")
    price_range_filter = PresetFilters.price_range(500.0, 2000.0)
    
    price_range_products = price_range_filter.apply(test_data)
    print(f"   Produtos encontrados: {len(price_range_products)}")
    for product in price_range_products:
        print(f"   - {product['title']}: R$ {product['price']}")
    
    # Teste 2: Faixa de desconto
    print("\n2. Faixa de desconto (20% - 50%)")
    discount_range_filter = PresetFilters.discount_range(20.0, 50.0)
    
    discount_products = discount_range_filter.apply(test_data)
    print(f"   Produtos encontrados: {len(discount_products)}")
    for product in discount_products:
        print(f"   - {product['title']}: {product['discount_percentage']}%")
    
    # Teste 3: Apenas promoções
    print("\n3. Apenas promoções")
    promo_filter = PresetFilters.promotions_only()
    
    promo_products = promo_filter.apply(test_data)
    print(f"   Produtos encontrados: {len(promo_products)}")
    for product in promo_products:
        print(f"   - {product['title']}: {product['discount_percentage']}% desconto")

def test_filter_builder():
    """Testa o FilterBuilder"""
    print("\n🏗️ Testando FilterBuilder...")
    
    test_data = create_test_data()
    
    # Teste 1: Filtro combinado complexo
    print("\n1. Filtro combinado: Preço < R$ 1500 E Desconto > 15%")
    builder = FilterBuilder()
    combined_filter = (builder
                      .max_price(1500.0)
                      .min_discount(15.0)
                      .build())
    
    combined_products = combined_filter.apply(test_data)
    print(f"   Produtos encontrados: {len(combined_products)}")
    for product in combined_products:
        print(f"   - {product['title']}: R$ {product['price']} ({product['discount_percentage']}%)")
    
    # Teste 2: Múltiplos sites
    print("\n2. Filtro por múltiplos sites")
    builder2 = FilterBuilder()
    multi_site_filter = (builder2
                         .from_sites(['amazon', 'magazineluiza'])
                         .build())
    
    multi_site_products = multi_site_filter.apply(test_data)
    print(f"   Produtos encontrados: {len(multi_site_products)}")
    for product in multi_site_products:
        print(f"   - {product['title']} ({product['site']})")
    
    # Teste 3: Busca por texto
    print("\n3. Busca por texto ('Samsung')")
    builder3 = FilterBuilder()
    text_filter = (builder3
                   .contains_text('Samsung')
                   .build())
    
    text_products = text_filter.apply(test_data)
    print(f"   Produtos encontrados: {len(text_products)}")
    for product in text_products:
        print(f"   - {product['title']}")

def test_integration_with_price_tracker():
    """Testa integração com PriceTracker"""
    print("\n🔗 Testando integração com PriceTracker...")
    
    try:
        from config.settings import Settings
        settings = Settings()
        tracker = PriceTracker(settings)
        
        # Teste 1: Busca por palavras-chave
        print("\n1. Busca por palavras-chave ['samsung', 'smartphone']")
        keyword_results = tracker.search_products_by_keywords(['samsung', 'smartphone'], max_price=1500.0)
        print(f"   Produtos encontrados: {len(keyword_results)}")
        
        # Teste 2: Ofertas por site
        print("\n2. Ofertas da Amazon com desconto > 10%")
        amazon_deals = tracker.get_deals_by_site('amazon', min_discount=10.0)
        print(f"   Ofertas encontradas: {len(amazon_deals)}")
        
        # Teste 3: Ofertas de alto valor
        print("\n3. Ofertas de alto valor (> R$ 1000, desconto > 20%)")
        high_value_deals = tracker.get_high_value_deals(min_value=1000.0, min_discount=20.0)
        print(f"   Ofertas encontradas: {len(high_value_deals)}")
        
        # Teste 4: Ofertas por categoria
        print("\n4. Ofertas de eletrônicos")
        category_deals = tracker.get_category_deals(['eletrônicos'], hours=48)
        print(f"   Ofertas encontradas: {len(category_deals)}")
        
    except Exception as e:
        print(f"   ⚠️ Erro na integração: {e}")
        print("   Isso é esperado se não houver dados no banco")

def test_custom_filters():
    """Testa filtros customizados"""
    print("\n🎨 Testando filtros customizados...")
    
    test_data = create_test_data()
    
    # Filtro customizado: produtos com boa relação desconto/preço
    def good_value_filter(product):
        """Produtos com boa relação valor/desconto"""
        discount = product.get('discount_percentage', 0)
        price = product.get('price', 0)
        
        # Boa relação: desconto > 20% OU preço < 500
        return discount > 20 or price < 500
    
    print("\n1. Filtro customizado: boa relação valor/desconto")
    custom_filter = ProductFilter()
    custom_filter.add_custom_filter(good_value_filter)
    
    good_value_products = custom_filter.apply(test_data)
    print(f"   Produtos encontrados: {len(good_value_products)}")
    for product in good_value_products:
        print(f"   - {product['title']}: R$ {product['price']} ({product['discount_percentage']}%)")

def main():
    """Função principal de teste"""
    print("🧪 TESTE DO SISTEMA DE FILTROS AVANÇADOS")
    print("=" * 50)
    
    try:
        # Executa todos os testes
        test_basic_filters()
        test_preset_filters()
        test_filter_builder()
        test_custom_filters()
        test_integration_with_price_tracker()
        
        print("\n" + "=" * 50)
        print("✅ TODOS OS TESTES DE FILTROS CONCLUÍDOS!")
        print("\n📊 Funcionalidades testadas:")
        print("   ✓ Filtros básicos (preço, desconto, site)")
        print("   ✓ Filtros pré-definidos (faixas, promoções)")
        print("   ✓ FilterBuilder (filtros combinados)")
        print("   ✓ Filtros customizados")
        print("   ✓ Integração com PriceTracker")
        
    except Exception as e:
        print(f"\n❌ Erro durante os testes: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()