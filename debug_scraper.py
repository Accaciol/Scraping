"""
Script para debug do scraper do MercadoLivre
"""

import asyncio
import aiohttp
from bs4 import BeautifulSoup

async def debug_mercadolivre():
    """Debug para ver a estrutura HTML atual do MercadoLivre"""
    
    url = "https://lista.mercadolivre.com.br/smartphone"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    async with aiohttp.ClientSession(headers=headers) as session:
        async with session.get(url) as response:
            html = await response.text()
    
    soup = BeautifulSoup(html, 'html.parser')
    
    # Encontra containers de produtos com diferentes seletores
    print("=== BUSCANDO CONTAINERS DE PRODUTOS ===")
    
    selectors = [
        'div[class*="ui-search-result"]',
        'li[class*="ui-search-layout"]',
        'div[class*="result"]',
        'article',
        'div[data-id]'
    ]
    
    products = []
    for selector in selectors:
        found = soup.select(selector)
        print(f"Seletor '{selector}': {len(found)} elementos encontrados")
        if found and len(found) > 5:  # Se encontrou vários produtos
            products = found
            break
    
    if not products:
        # Fallback: pega qualquer div que pareça ser produto
        all_divs = soup.find_all('div', limit=50)
        products = [div for div in all_divs if len(div.get_text(strip=True)) > 100]
    
    if products:
        product = products[0]
        print(f"\n=== ESTRUTURA DO PRIMEIRO PRODUTO (total: {len(products)}) ===")
        print(product.prettify()[:3000])  # Primeiros 3000 caracteres
        
        # Busca por textos que parecem títulos
        print("\n=== BUSCANDO TEXTOS QUE PARECEM TÍTULOS ===")
        all_texts = product.find_all(text=True)
        for text in all_texts:
            text_clean = text.strip()
            if (len(text_clean) > 20 and 
                not text_clean.startswith('R$') and 
                not text_clean.isdigit() and
                'smartphone' in text_clean.lower()):
                print(f"Possível título: '{text_clean}'")
                parent = text.parent
                print(f"  Tag pai: {parent.name}, Classes: {parent.get('class', [])}")
    else:
        print("Nenhum produto encontrado!")

if __name__ == "__main__":
    asyncio.run(debug_mercadolivre())