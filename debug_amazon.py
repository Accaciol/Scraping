"""
Debug específico para Amazon
"""

import asyncio
import aiohttp
from bs4 import BeautifulSoup

async def debug_amazon():
    """Debug para ver a estrutura HTML atual da Amazon"""
    
    url = "https://www.amazon.com.br/s?k=notebook"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept-Language': 'pt-BR,pt;q=0.9,en;q=0.8',
        'Accept-Encoding': 'gzip, deflate, br',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8'
    }
    
    try:
        async with aiohttp.ClientSession(headers=headers) as session:
            async with session.get(url) as response:
                print(f"Status: {response.status}")
                html = await response.text()
        
        soup = BeautifulSoup(html, 'html.parser')
        
        # Procura por diferentes seletores de produtos
        print("=== PROCURANDO CONTAINERS DE PRODUTOS AMAZON ===")
        
        selectors = [
            'div[data-component-type="s-search-result"]',
            'div[data-asin]',
            'div.s-result-item',
            'div[cel_widget_id]',
            'div.a-section.a-spacing-base'
        ]
        
        products = []
        for selector in selectors:
            found = soup.select(selector)
            print(f"Seletor '{selector}': {len(found)} elementos encontrados")
            if found and len(found) > 3:  # Se encontrou vários produtos
                products = found[:3]  # Pega os 3 primeiros
                break
        
        if products:
            for i, product in enumerate(products):
                print(f"\n=== PRODUTO {i+1} ===")
                
                # Busca títulos em diferentes locais
                print("🔍 Buscando títulos:")
                title_selectors = [
                    'h2 a span',
                    'h2 span',
                    'h2 a',
                    'h1',
                    'span[data-cy="title-recipe"]',
                    '.a-size-medium',
                    '.a-size-base-plus'
                ]
                
                for selector in title_selectors:
                    elements = product.select(selector)
                    if elements:
                        for elem in elements[:2]:  # Primeiros 2 elementos
                            text = elem.get_text(strip=True)
                            if len(text) > 10:  # Só títulos com mais de 10 chars
                                print(f"   ✓ {selector}: '{text[:80]}...'")
                
                # Busca preços
                print("\n💰 Buscando preços:")
                price_selectors = [
                    '.a-price-whole',
                    '.a-price .a-offscreen',
                    '.a-price-fraction',
                    'span.a-price-symbol'
                ]
                
                for selector in price_selectors:
                    elements = product.select(selector)
                    if elements:
                        for elem in elements[:2]:
                            text = elem.get_text(strip=True)
                            if text:
                                print(f"   💵 {selector}: '{text}'")
                
                print(f"\n--- HTML do produto {i+1} (primeiros 500 chars) ---")
                print(product.prettify()[:500])
                print("...\n")
        else:
            print("❌ Nenhum produto encontrado!")
            print("HTML parcial:")
            print(soup.get_text()[:1000])
        
    except Exception as e:
        print(f"❌ Erro: {e}")

if __name__ == "__main__":
    asyncio.run(debug_amazon())