"""
Scraper específico para MercadoLivre
"""

from typing import List, Dict, Any
from bs4 import BeautifulSoup
from scrapers.base_scraper import BaseScraper
import urllib.parse

class MercadoLivreScraper(BaseScraper):
    def __init__(self, site_config: Dict[str, Any]):
        super().__init__(site_config)
        self.search_url = "https://lista.mercadolivre.com.br/{}"
    
    async def search_products(self, search_term: str) -> List[Dict[str, Any]]:
        """Busca produtos no MercadoLivre"""
        products = []
        
        # Monta URL de busca
        encoded_term = urllib.parse.quote(search_term)
        search_url = self.search_url.format(encoded_term)
        
        print(f"Buscando no MercadoLivre: {search_term}")
        
        # Faz requisição com retry automático e anti-bot
        html_content = await self.make_request(search_url)
        if not html_content:
            return products
        
        # Parse do HTML
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Encontra containers de produtos (atualizado para estrutura atual)
        product_containers = soup.select('div.ui-search-result__wrapper')
        
        for container in product_containers[:20]:  # Limita a 20 produtos
            try:
                product = self.parse_product(container)
                if product and product['price'] > 0:
                    products.append(product)
            except Exception as e:
                print(f"Erro ao processar produto do MercadoLivre: {e}")
                continue
        
        # Usa delay inteligente
        await self.wait_delay()
        return products
    
    def parse_product(self, product_html) -> Dict[str, Any]:
        """Extrai informações do produto do HTML do MercadoLivre"""
        try:
            # Título - nova estrutura do MercadoLivre
            title_element = (
                product_html.find('a', class_='poly-component__title') or
                product_html.find('h2', class_='ui-search-item__title') or
                product_html.find('h3', class_='poly-component__title-wrapper') or
                product_html.find('a', {'title': True})
            )
            
            if title_element:
                title = title_element.get_text(strip=True) or title_element.get('title', '')
            else:
                title = "Produto sem título"
            
            # Preço atual - nova estrutura
            price_element = (
                product_html.find('span', class_='andes-money-amount__fraction') or
                product_html.find('span', class_='price-tag-fraction')
            )
            
            price_text = price_element.get_text(strip=True) if price_element else "0"
            price = self.clean_price(price_text)
            
            # Preço original (se houver desconto) - estrutura atualizada
            original_price_element = product_html.find('s', class_='andes-money-amount--previous')
            
            if original_price_element:
                original_price_fraction = original_price_element.find('span', class_='andes-money-amount__fraction')
                if original_price_fraction:
                    original_price_text = original_price_fraction.get_text(strip=True)
                    original_price = self.clean_price(original_price_text)
                else:
                    original_price = price
            else:
                original_price = price
            
            # URL do produto - nova estrutura
            link_element = (
                product_html.find('a', class_='poly-component__title') or
                product_html.find('a', class_='ui-search-link') or
                product_html.find('a', href=True)
            )
            
            url = ''
            if link_element:
                url = link_element.get('href', '')
                # Remove parâmetros de tracking se necessário
                if '#' in url:
                    url = url.split('#')[0]
            
            # Imagem - nova estrutura
            img_element = (
                product_html.find('img', class_='poly-component__picture') or
                product_html.find('img', class_='ui-search-result-image__element') or
                product_html.find('img', {'src': True})
            )
            
            image_url = ''
            if img_element:
                image_url = (
                    img_element.get('src', '') or
                    img_element.get('data-src', '') or
                    img_element.get('data-original', '')
                )
            
            # Debug mais limpo
            print(f"✓ {title[:50]}... - R$ {price}")
            
            return self.create_product_dict(
                title=title,
                price=price,
                original_price=original_price,
                url=url,
                image_url=image_url
            )
            
        except Exception as e:
            print(f"Erro ao fazer parse do produto MercadoLivre: {e}")
            return None