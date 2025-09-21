"""
Scraper para Magazine Luiza
"""

import asyncio
from typing import List, Dict, Any
from bs4 import BeautifulSoup
from scrapers.base_scraper import BaseScraper

class MagazineLuizaScraper(BaseScraper):
    def __init__(self, site_config: Dict[str, Any]):
        super().__init__(site_config)
        self.search_url = "https://www.magazineluiza.com.br/busca"
    
    async def search_products(self, search_term: str) -> List[Dict[str, Any]]:
        """Busca produtos no Magazine Luiza"""
        products = []
        
        try:
            # URL de busca do Magazine Luiza
            search_url = f"{self.search_url}/{search_term.replace(' ', '+')}"
            
            print(f"Buscando no Magazine Luiza: {search_term}")
            html_content = await self.make_request(search_url)
            
            if not html_content:
                return products
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Seletores específicos do Magazine Luiza
            product_containers = soup.find_all('div', {'data-testid': 'product-card'}) or \
                               soup.find_all('li', class_='sc-hzhJZQ') or \
                               soup.find_all('div', class_='sc-fxNMLt')
            
            for container in product_containers[:20]:  # Limitar a 20 produtos
                product_data = self.parse_product(container)
                if product_data and product_data.get('title') != 'Sem título':
                    products.append(product_data)
                    print(f"✓ {product_data['title'][:50]}... - R$ {product_data['price']}")
            
            print(f"  {search_term}: {len(products)} produtos encontrados")
            
        except Exception as e:
            print(f"Erro ao buscar produtos no Magazine Luiza: {e}")
        
        await asyncio.sleep(self.delay)
        return products
    
    def parse_product(self, product_html) -> Dict[str, Any]:
        """Extrai informações do produto do HTML do Magazine Luiza"""
        try:
            # Título do produto
            title_selectors = [
                'h2[data-testid="product-title"]',
                'h3[data-testid="product-title"]',
                '.sc-dcJsrY',
                '.sc-fmBCVi',
                'h2 a',
                'h3 a'
            ]
            
            title = "Sem título"
            for selector in title_selectors:
                title_elem = product_html.select_one(selector)
                if title_elem:
                    title = title_elem.get_text(strip=True)
                    break
            
            # Preço atual
            price_selectors = [
                '[data-testid="price-value"]',
                '.sc-dcJsrY.hnkTGF',
                '.sc-koXPp',
                '.price',
                '.new-price'
            ]
            
            price = 0.0
            for selector in price_selectors:
                price_elem = product_html.select_one(selector)
                if price_elem:
                    price_text = price_elem.get_text(strip=True)
                    price = self.extract_price(price_text)
                    if price > 0:
                        break
            
            # Preço original (se houver desconto)
            original_price_selectors = [
                '[data-testid="price-original"]',
                '.sc-dcJsrY.bUjON',
                '.old-price',
                '.original-price'
            ]
            
            original_price = price
            for selector in original_price_selectors:
                original_elem = product_html.select_one(selector)
                if original_elem:
                    original_text = original_elem.get_text(strip=True)
                    extracted_price = self.extract_price(original_text)
                    if extracted_price > price:
                        original_price = extracted_price
                        break
            
            # URL do produto
            url_selectors = [
                'a[data-testid="product-card-container"]',
                'a[href*="/p/"]',
                'h2 a',
                'h3 a'
            ]
            
            url = ""
            for selector in url_selectors:
                url_elem = product_html.select_one(selector)
                if url_elem and url_elem.get('href'):
                    href = url_elem.get('href')
                    if href.startswith('/'):
                        url = f"https://www.magazineluiza.com.br{href}"
                    else:
                        url = href
                    break
            
            # URL da imagem
            image_url = ""
            img_elem = product_html.select_one('img')
            if img_elem:
                img_src = img_elem.get('src') or img_elem.get('data-src')
                if img_src:
                    image_url = img_src if img_src.startswith('http') else f"https:{img_src}"
            
            return self.create_product_dict(
                title=title,
                price=price,
                original_price=original_price,
                url=url,
                image_url=image_url
            )
            
        except Exception as e:
            print(f"Erro ao extrair produto Magazine Luiza: {e}")
            return {}
    
    def extract_price(self, price_text: str) -> float:
        """Extrai valor numérico do preço"""
        try:
            # Remove caracteres não numéricos exceto vírgula e ponto
            import re
            price_clean = re.sub(r'[^\d,.]', '', price_text)
            
            if not price_clean:
                return 0.0
            
            # Substitui vírgula por ponto para conversão
            if ',' in price_clean:
                # Se tem tanto vírgula quanto ponto, assume formato brasileiro (1.234,56)
                if '.' in price_clean and ',' in price_clean:
                    price_clean = price_clean.replace('.', '').replace(',', '.')
                else:
                    # Se só tem vírgula, substitui por ponto
                    price_clean = price_clean.replace(',', '.')
            
            return float(price_clean)
            
        except (ValueError, AttributeError):
            return 0.0