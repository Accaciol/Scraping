#!/usr/bin/env python3
"""
Teste de performance do sistema de filtros com dados reais
"""
import sys
import os
import time
from typing import List, Dict, Any

# Adiciona o diretório raiz ao path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.filters import ProductFilter, PresetFilters, FilterBuilder, FilterOperator
from price_monitor.price_tracker import PriceTracker
from config.settings import Settings

def test_real_data_performance():
    """Testa performance com dados reais do banco"""
    print("⚡ TESTE DE PERFORMANCE COM DADOS REAIS")
    print("=" * 50)
    
    try:
        settings = Settings()
        tracker = PriceTracker(settings)
        
        # Teste 1: Busca por palavras-chave comuns
        print("\n🔍 Teste 1: Busca por 'smartphone' com limite de preço")
        start_time = time.time()
        smartphones = tracker.search_products_by_keywords(['smartphone'], max_price=2000.0)
        end_time = time.time()
        
        print(f"   Produtos encontrados: {len(smartphones)}")
        print(f"   Tempo de execução: {(end_time - start_time):.3f}s")
        
        if smartphones:
            print("   Exemplos encontrados:")
            for i, product in enumerate(smartphones[:3]):
                price = product.get('price', 'N/A')
                print(f"   {i+1}. {product['title'][:50]}... - R$ {price}")
        
        # Teste 2: Filtros por site
        print("\n🏪 Teste 2: Ofertas por site")
        sites = ['amazon', 'magazineluiza', 'mercadolivre', 'casasbahia']
        
        for site in sites:
            start_time = time.time()
            site_deals = tracker.get_deals_by_site(site, min_discount=15.0)
            end_time = time.time()
            
            print(f"   {site.capitalize()}: {len(site_deals)} ofertas (≥15% desconto) em {(end_time - start_time):.3f}s")
        
        # Teste 3: Ofertas de alto valor
        print("\n💎 Teste 3: Ofertas de alto valor")
        start_time = time.time()
        high_value = tracker.get_high_value_deals(min_value=1000.0, min_discount=25.0)
        end_time = time.time()
        
        print(f"   Ofertas > R$ 1000 com ≥25% desconto: {len(high_value)}")
        print(f"   Tempo de execução: {(end_time - start_time):.3f}s")
        
        if high_value:
            print("   Melhores ofertas:")
            for i, deal in enumerate(high_value[:3]):
                price = deal.get('price', 'N/A')
                discount = deal.get('discount_percentage', 'N/A')
                print(f"   {i+1}. {deal['title'][:40]}... - R$ {price} ({discount}%)")
        
        # Teste 4: Filtro complexo customizado
        print("\n🎯 Teste 4: Filtro complexo customizado")
        start_time = time.time()
        
        builder = FilterBuilder()
        complex_filter = (builder
                         .price_between(100.0, 1500.0)
                         .min_discount(20.0)
                         .from_sites(['amazon', 'magazineluiza'])
                         .build())
        
        complex_results = tracker.get_filtered_products(complex_filter)
        end_time = time.time()
        
        print(f"   Produtos R$ 100-1500, ≥20% desconto, Amazon/Magazine: {len(complex_results)}")
        print(f"   Tempo de execução: {(end_time - start_time):.3f}s")
        
        # Teste 5: Categorias automáticas
        print("\n📦 Teste 5: Filtros por categoria")
        categories = ['eletrônicos', 'eletrodomésticos', 'casa', 'moda']
        
        for category in categories:
            start_time = time.time()
            category_deals = tracker.get_category_deals([category], hours=168)  # 1 semana
            end_time = time.time()
            
            print(f"   {category.capitalize()}: {len(category_deals)} ofertas em {(end_time - start_time):.3f}s")
        
        print("\n" + "=" * 50)
        print("✅ TESTE DE PERFORMANCE CONCLUÍDO!")
        
    except Exception as e:
        print(f"\n❌ Erro durante teste: {e}")
        import traceback
        traceback.print_exc()

def test_filter_combinations():
    """Testa diferentes combinações de filtros"""
    print("\n🧩 TESTE DE COMBINAÇÕES DE FILTROS")
    print("=" * 50)
    
    try:
        settings = Settings()
        tracker = PriceTracker(settings)
        
        # Combinação 1: Eletrônicos baratos com desconto
        print("\n1. Eletrônicos até R$ 500 com ≥30% desconto")
        builder1 = FilterBuilder()
        filter1 = (builder1
                   .max_price(500.0)
                   .min_discount(30.0)
                   .contains_text('smartphone')
                   .build())
        
        result1 = tracker.get_filtered_products(filter1)
        print(f"   Encontrados: {len(result1)} produtos")
        
        # Combinação 2: Produtos premium com pequeno desconto
        print("\n2. Produtos premium (>R$ 2000) com qualquer desconto")
        builder2 = FilterBuilder()
        filter2 = (builder2
                   .min_price(2000.0)
                   .min_discount(5.0)
                   .build())
        
        result2 = tracker.get_filtered_products(filter2)
        print(f"   Encontrados: {len(result2)} produtos")
        
        # Combinação 3: Busca específica
        print("\n3. Notebooks Dell ou HP até R$ 3000")
        builder3 = FilterBuilder()
        filter3 = (builder3
                   .max_price(3000.0)
                   .custom(lambda p: any(brand in p.get('title', '').lower() 
                                       for brand in ['dell', 'hp', 'notebook']))
                   .build())
        
        result3 = tracker.get_filtered_products(filter3)
        print(f"   Encontrados: {len(result3)} produtos")
        
        print("\n✅ Combinações testadas com sucesso!")
        
    except Exception as e:
        print(f"\n❌ Erro nas combinações: {e}")

def main():
    """Função principal"""
    test_real_data_performance()
    test_filter_combinations()

if __name__ == "__main__":
    main()