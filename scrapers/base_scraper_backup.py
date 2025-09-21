"""
Classe base para scrapers de sites de e-commerce
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any
import aiohttp
import asyncio
import logging
from datetime import datetime

# Importar utilities anti-bot
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.anti_bot import (
    ua_rotator, smart_delay, header_generator, retry_handler,
    simulate_human_behavior, is_blocked_response
)

logger = logging.getLogger(__name__)

class BaseScraper(ABC):
    def __init__(self, site_config: Dict[str, Any]):
        self.site_config = site_config
        self.name = site_config.get('name', 'Unknown')
        self.base_url = site_config.get('base_url', '')
        self.delay = site_config.get('delay', 2)
        
        # Usar headers inteligentes em vez de fixos
        self.headers = header_generator.get_realistic_headers()
        
        # Contador de tentativas para este scraper
        self.request_count = 0
        self.success_count = 0
        self.failure_count = 0
    
    @abstractmethod
    async def search_products(self, search_term: str) -> List[Dict[str, Any]]:
        """Busca produtos para um termo específico"""
        pass
    
    @abstractmethod
    def parse_product(self, product_html) -> Dict[str, Any]:
        """Extrai informações de um produto do HTML"""
        pass
    
    @retry_handler.create_retry_decorator(max_attempts=3, exceptions=(aiohttp.ClientError, asyncio.TimeoutError))
    async def make_request(self, url: str, use_cloudscraper: bool = False) -> str:
        """
        Faz requisição HTTP com tratamento de erros e anti-bot melhorado
        
        Args:
            url: URL para fazer requisição
            use_cloudscraper: Se deve usar cloudscraper para bypass Cloudflare
        """
        self.request_count += 1
        
        try:
            # Rotaciona headers para cada requisição
            headers = header_generator.get_realistic_headers()
            
            # Simula comportamento humano antes da requisição
            await simulate_human_behavior()
            
            if use_cloudscraper:
                # Usa cloudscraper para bypass Cloudflare
                import cloudscraper
                scraper = cloudscraper.create_scraper(
                    browser={
                        'browser': 'chrome',
                        'platform': 'windows',
                        'mobile': False
                    }
                )
                
                # Adiciona delay antes da requisição
                await smart_delay.wait("page_load")
                
                response = scraper.get(url, headers=headers, timeout=30)
                
                if response.status_code == 200:
                    html_content = response.text
                    
                    # Verifica se a resposta foi bloqueada
                    if is_blocked_response(html_content, url):
                        logger.warning(f"Resposta bloqueada detectada para {url}")
                        smart_delay.on_failure()
                        self.failure_count += 1
                        raise Exception("Response appears to be blocked")
                    
                    # Sucesso
                    smart_delay.on_success()
                    self.success_count += 1
                    logger.debug(f"Requisição bem-sucedida para {url} (cloudscraper)")
                    return html_content
                else:
                    logger.warning(f"Erro HTTP {response.status_code} para {url}")
                    smart_delay.on_failure()
                    self.failure_count += 1
                    return ""
                    
            else:
                # Usa aiohttp normal com headers inteligentes
                timeout = aiohttp.ClientTimeout(total=30)
                
                # Configurar connector para suportar brotli
                connector = aiohttp.TCPConnector(limit=10, limit_per_host=5)
                
                async with aiohttp.ClientSession(
                    headers=headers, 
                    timeout=timeout,
                    connector=connector
                ) as session:
                    # Adiciona delay antes da requisição
                    await smart_delay.wait("page_load")
                    
                    async with session.get(url) as response:
                        if response.status == 200:
                            try:
                                html_content = await response.text()
                            except Exception as e:
                                # Se falhar ao decodificar, tentar sem compressão
                                logger.warning(f"Erro ao decodificar resposta de {url}: {e}")
                                html_content = await response.text(encoding='utf-8', errors='ignore')
                            
                            # Verifica se a resposta foi bloqueada
                            if is_blocked_response(html_content, url):
                                logger.warning(f"Resposta bloqueada detectada para {url}")
                                smart_delay.on_failure()
                                self.failure_count += 1
                                raise Exception("Response appears to be blocked")
                            
                            # Sucesso
                            smart_delay.on_success()
                            self.success_count += 1
                            logger.debug(f"Requisição bem-sucedida para {url}")
                            return html_content
                        else:
                            logger.warning(f"Erro HTTP {response.status} para {url}")
                            smart_delay.on_failure()
                            self.failure_count += 1
                            return ""
                            
        except Exception as e:
            logger.error(f"Erro na requisição para {url}: {e}")
            smart_delay.on_failure()
            self.failure_count += 1
            raise
    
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
        """Aplica delay inteligente entre requisições"""
        await smart_delay.wait("search")
    
    def get_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas do scraper"""
        total_requests = self.request_count
        success_rate = (self.success_count / total_requests * 100) if total_requests > 0 else 0
        
        return {
            'site': self.name,
            'total_requests': total_requests,
            'successful_requests': self.success_count,
            'failed_requests': self.failure_count,
            'success_rate': round(success_rate, 2)
        }