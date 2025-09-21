"""
Scraper para Submarino usando Selenium para contornar proteções anti-bot
"""

import asyncio
from typing import List, Dict, Any
from bs4 import BeautifulSoup
from scrapers.base_scraper import BaseScraper
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

class SubmarinoScraper(BaseScraper):
    def __init__(self, site_config: Dict[str, Any]):
        super().__init__(site_config)
        self.search_url = "https://www.submarino.com.br"
        self.headers.update({
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'pt-BR,pt;q=0.8,en;q=0.5,en-US;q=0.3',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
    
    async def search_products(self, search_term: str) -> List[Dict[str, Any]]:
        """Busca produtos no Submarino usando Selenium"""
        products = []
        driver = None
        
        try:
            # Configurações do Chrome
            chrome_options = Options()
            chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--window-size=1920,1080')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            chrome_options.add_argument(f'--user-agent={self.headers["User-Agent"]}')
            
            driver = webdriver.Chrome(options=chrome_options)
            driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            # URLs alternativas para teste
            search_urls = [
                f"https://www.submarino.com.br/busca?q={search_term}",
                f"https://www.submarino.com.br/busca/{search_term}",
            ]
            
            print(f"Buscando no Submarino: {search_term}")
            
            for search_url in search_urls:
                try:
                    driver.get(search_url)
                    WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located((By.TAG_NAME, "body"))
                    )
                    
                    time.sleep(3)
                    
                    page_source = driver.page_source
                    if "403" not in page_source and "Forbidden" not in page_source:
                        soup = BeautifulSoup(page_source, 'html.parser')
                        
                        # Seletores específicos do Submarino
                        product_selectors = [
                            'div[data-testid="product-card"]',
                            'article.product',
                            'div.product-grid-item',
                            '.product-item',
                            '[data-cy="product-card"]'
                        ]
                        
                        product_containers = []
                        for selector in product_selectors:
                            containers = soup.select(selector)
                            if containers:
                                product_containers = containers
                                break
                        
                        if product_containers:
                            for container in product_containers[:20]:
                                product_data = self.parse_product(container)
                                if product_data and product_data.get('title') != 'Sem título':
                                    products.append(product_data)
                                    print(f"✓ {product_data['title'][:50]}... - R$ {product_data['price']}")
                            break
                        
                except Exception as e:
                    print(f"Erro na URL {search_url}: {e}")
                    continue
            
            if not products:
                print(f"Nenhum produto encontrado para '{search_term}' - site pode estar bloqueando")
            else:
                print(f"  {search_term}: {len(products)} produtos encontrados")
            
        except Exception as e:
            print(f"Erro ao buscar produtos no Submarino: {e}")
        
        finally:
            if driver:
                driver.quit()
        
        await asyncio.sleep(self.delay)
        return products
    
    def parse_product(self, product_html) -> Dict[str, Any]:
        """Extrai informações do produto do HTML do Submarino"""
        try:
            # Título do produto
            title_selectors = [
                '[data-testid="product-name"]',
                '.product-name',
                '.product-title',
                'h2 a',
                'h3 a',
                '.title'
            ]
            
            title = "Sem título"
            for selector in title_selectors:
                title_elem = product_html.select_one(selector)
                if title_elem:
                    title = title_elem.get_text(strip=True)
                    break
            
            # Preço atual
            price_selectors = [
                '[data-testid="price-current"]',
                '.price-current',
                '.new-price',
                '.price',
                '.current-price',
                '.price-value'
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
                '.price-old',
                '.old-price',
                '.original-price',
                '.price-from'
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
                'a[data-testid="product-card-link"]',
                'a[href*="/produto/"]',
                'h2 a',
                'h3 a',
                '.product-link'
            ]
            
            url = ""
            for selector in url_selectors:
                url_elem = product_html.select_one(selector)
                if url_elem and url_elem.get('href'):
                    href = url_elem.get('href')
                    if href.startswith('/'):
                        url = f"https://www.submarino.com.br{href}"
                    else:
                        url = href
                    break
            
            # URL da imagem
            image_url = ""
            img_elem = product_html.select_one('img')
            if img_elem:
                img_src = img_elem.get('src') or img_elem.get('data-src') or img_elem.get('data-lazy')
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
            print(f"Erro ao extrair produto Submarino: {e}")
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