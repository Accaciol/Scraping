"""
Scraper para Casas Bahia usando Selenium para contornar proteções anti-bot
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

class CasasBahiaScraper(BaseScraper):
    def __init__(self, site_config: Dict[str, Any]):
        super().__init__(site_config)
        self.search_url = "https://www.casasbahia.com.br"
        self.headers.update({
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'pt-BR,pt;q=0.8,en;q=0.5,en-US;q=0.3',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0'
        })
    
    async def search_products(self, search_term: str) -> List[Dict[str, Any]]:
        """Busca produtos no Casas Bahia usando Selenium"""
        products = []
        driver = None
        
        try:
            # Configurações do Chrome para Selenium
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
            
            # URL de busca alternativa que pode funcionar melhor
            search_urls = [
                f"https://www.casasbahia.com.br/busca?q={search_term}",
                f"https://www.casasbahia.com.br/busca/{search_term}",
                f"https://www.casasbahia.com.br/{search_term}",
            ]
            
            print(f"Buscando no Casas Bahia: {search_term}")
            
            for search_url in search_urls:
                try:
                    driver.get(search_url)
                    WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located((By.TAG_NAME, "body"))
                    )
                    
                    # Aguardar carregamento completo
                    time.sleep(3)
                    
                    # Verificar se não há erro 403 ou bloqueio
                    page_source = driver.page_source
                    if "403" not in page_source and "Forbidden" not in page_source:
                        soup = BeautifulSoup(page_source, 'html.parser')
                        
                        # Múltiplos seletores para produtos
                        product_selectors = [
                            'div[data-testid="product-card"]',
                            'article.product-card',
                            'div.product-item',
                            '.product-grid-item',
                            '[data-cy="product-card"]',
                            '.showcase-item'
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
            print(f"Erro ao buscar produtos no Casas Bahia: {e}")
        
        finally:
            if driver:
                driver.quit()
        
        await asyncio.sleep(self.delay)
        return products
    
    def parse_product(self, product_html) -> Dict[str, Any]:
        """Extrai informações do produto do HTML do Casas Bahia"""
        try:
            # Título do produto
            title_selectors = [
                '.product-card__title',
                '.product-title',
                'h2 a',
                'h3 a',
                '.title',
                '[data-testid="product-name"]'
            ]
            
            title = "Sem título"
            for selector in title_selectors:
                title_elem = product_html.select_one(selector)
                if title_elem:
                    title = title_elem.get_text(strip=True)
                    break
            
            # Preço atual
            price_selectors = [
                '.product-card__price--current',
                '.price-current',
                '.new-price',
                '.price',
                '[data-testid="price-current"]',
                '.current-price'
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
                '.product-card__price--old',
                '.price-old',
                '.old-price',
                '.original-price',
                '[data-testid="price-original"]'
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
                '.product-card__link',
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
                        url = f"https://www.casasbahia.com.br{href}"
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
            print(f"Erro ao extrair produto Casas Bahia: {e}")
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