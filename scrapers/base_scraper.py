"""
Classe base para scrapers de sites de e-commerce
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any
import aiohttp
import asyncio
from datetime import datetime

class BaseScraper(ABC):
    def __init__(self, site_config: Dict[str, Any]):
        self.site_config = site_config
        self.name = site_config.get('name', 'Unknown')
        self.base_url = site_config.get('base_url', '')
        self.delay = site_config.get('delay', 2)
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
    
    @abstractmethod
    async def search_products(self, search_term: str) -> List[Dict[str, Any]]:
        """Busca produtos para um termo específico"""
        pass
    
    @abstractmethod
    def parse_product(self, product_html) -> Dict[str, Any]:
        """Extrai informações de um produto do HTML"""
        pass
    
    async def make_request(self, url: str) -> str:
        """Faz requisição HTTP com tratamento de erros"""
        try:
            async with aiohttp.ClientSession(headers=self.headers) as session:
                async with session.get(url, timeout=30) as response:
                    if response.status == 200:
                        return await response.text()
                    else:
                        print(f"Erro HTTP {response.status} para {url}")
                        return ""
        except Exception as e:
            print(f"Erro na requisição para {url}: {e}")
            return ""
    
    def create_product_dict(self, title: str, price: float, original_price: float, 
                           url: str, image_url: str = "", description: str = "") -> Dict[str, Any]:
        """Cria dicionário padronizado para produto"""
        discount_percentage = 0
        if original_price > 0:
            discount_percentage = ((original_price - price) / original_price) * 100
        
        return {
            'title': title.strip(),
            'price': price,
            'original_price': original_price,
            'discount_percentage': round(discount_percentage, 2),
            'url': url,
            'image_url': image_url,
            'description': description.strip(),
            'site': self.name,
            'scraped_at': datetime.now().isoformat(),
            'is_promotion': discount_percentage >= 10  # Considera promoção se desconto >= 10%
        }
    
    def clean_price(self, price_text: str) -> float:
        """Limpa e converte texto de preço para float"""
        if not price_text:
            return 0.0
        
        # Remove caracteres não numéricos exceto vírgula e ponto
        import re
        price_text = re.sub(r'[^\d,.]', '', price_text)
        
        # Substitui vírgula por ponto para decimais brasileiros
        if ',' in price_text and '.' in price_text:
            # Se tem ambos, vírgula é separador decimal
            price_text = price_text.replace('.', '').replace(',', '.')
        elif ',' in price_text:
            # Se só tem vírgula, é separador decimal
            price_text = price_text.replace(',', '.')
        
        try:
            return float(price_text)
        except ValueError:
            return 0.0
    
    async def wait_delay(self):
        """Aplica delay configurado entre requisições"""
        await asyncio.sleep(self.delay)