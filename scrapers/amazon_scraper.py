"""
Scraper específico para Amazon Brasil
"""

from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup
from scrapers.base_scraper import BaseScraper
import urllib.parse
import asyncio
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class AmazonScraper(BaseScraper):
    def __init__(self, site_config: Dict[str, Any]):
        super().__init__(site_config)
        self.search_url = "https://www.amazon.com.br/s?k={}"
        # Headers específicos para Amazon
        self.headers.update({
            'Accept-Language': 'pt-BR,pt;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8'
        })
    
    def _create_selenium_driver(self):
        """Cria driver do Selenium com configurações otimizadas"""
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        return webdriver.Chrome(options=chrome_options)
    
    async def search_products(self, search_term: str) -> List[Dict[str, Any]]:
        """Busca produtos na Amazon usando Selenium"""
        products = []
        
        # Monta URL de busca
        encoded_term = urllib.parse.quote(search_term)
        search_url = self.search_url.format(encoded_term)
        
        print(f"Buscando na Amazon com Selenium: {search_term}")
        
        driver = None
        try:
            driver = self._create_selenium_driver()
            driver.get(search_url)
            
            # Aguarda os produtos carregarem
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, '[data-component-type="s-search-result"]'))
            )
            
            # Pega o HTML da página
            html_content = driver.page_source
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Encontra containers de produtos
            product_containers = soup.find_all('div', {'data-component-type': 's-search-result'})
            
            for container in product_containers[:15]:  # Limita a 15 produtos
                try:
                    product = self.parse_product(container)
                    if product and product['price'] > 0:
                        products.append(product)
                except Exception as e:
                    print(f"Erro ao processar produto da Amazon: {e}")
                    continue
        
        except Exception as e:
            print(f"Erro ao buscar produtos na Amazon: {e}")
            
        finally:
            if driver:
                driver.quit()
        
        await self.wait_delay()
        return products
    
    def parse_product(self, product_html) -> Dict[str, Any]:
        """Extrai informações do produto do HTML da Amazon"""
        try:
            # Múltiplos seletores para o título (Amazon muda frequentemente)
            title = ""
            title_selectors = [
                'h2.a-size-mini a span',
                'h2 a span',
                'h2 span',
                '[data-cy="title-recipe"]',
                '.a-size-medium.a-color-base',
                '.a-size-base-plus',
                'h2.s-size-mini a span'
            ]
            
            for selector in title_selectors:
                element = product_html.select_one(selector)
                if element:
                    title = element.get_text(strip=True)
                    if len(title) > 5:  # Título válido
                        break
            
            if not title:
                title = "Produto Amazon"  # Fallback
            
            # Múltiplos seletores para preço
            price = 0
            price_selectors = [
                '.a-price-whole',
                '.a-price .a-offscreen',
                '.a-price-symbol + .a-price-whole',
                'span[aria-label*="R$"]'
            ]
            
            for selector in price_selectors:
                element = product_html.select_one(selector)
                if element:
                    price_text = element.get_text(strip=True)
                    price = self.clean_price(price_text)
                    if price > 0:
                        break
            
            # Preço original (se houver desconto)
            original_price = price
            original_price_element = product_html.select_one('.a-text-price .a-offscreen')
            if original_price_element:
                original_price_text = original_price_element.get_text(strip=True)
                original_price_parsed = self.clean_price(original_price_text)
                if original_price_parsed > price:
                    original_price = original_price_parsed
            
            # URL do produto - múltiplos seletores
            url = ""
            link_selectors = [
                'h2 a',
                'h2.a-size-mini a',
                'h2.s-size-mini a',
                'a[href*="/dp/"]',
                'a[href*="/gp/product/"]',
                '.a-link-normal'
            ]
            
            for selector in link_selectors:
                link_element = product_html.select_one(selector)
                if link_element:
                    relative_url = link_element.get('href', '')
                    if relative_url:
                        if relative_url.startswith('/'):
                            url = f"https://www.amazon.com.br{relative_url}"
                        elif relative_url.startswith('http'):
                            url = relative_url
                        else:
                            url = f"https://www.amazon.com.br/{relative_url}"
                        break
            
            # Imagem
            image_url = ""
            img_element = product_html.select_one('img.s-image')
            if img_element:
                image_url = img_element.get('src', '')
            
            return self.create_product_dict(
                title=title,
                price=price,
                original_price=original_price,
                url=url,
                image_url=image_url
            )
            
        except Exception as e:
            print(f"Erro ao fazer parse do produto Amazon: {e}")
            # Retorna produto vazio em caso de erro
            return self.create_product_dict(
                title="Produto Amazon (erro)",
                price=0,
                original_price=0,
                url="",
                image_url=""
            )