"""
Classe base simplificada para scrapers com correção do erro Brotli
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any
import aiohttp
import asyncio
from datetime import datetime
import random
import time
from utils.logger import log_request, log_products_found, log_error

class ConnectionPool:
    """Pool de conexões global para otimizar performance"""
    _instance = None
    _connector = None
    _session = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    async def get_session(self) -> aiohttp.ClientSession:
        """Retorna sessão HTTP reutilizável"""
        if self._session is None or self._session.closed:
            self._connector = aiohttp.TCPConnector(
                limit=100,  # Máximo 100 conexões
                limit_per_host=20,  # Máximo 20 por host
                ttl_dns_cache=300,  # Cache DNS por 5 minutos
                use_dns_cache=True,
                enable_cleanup_closed=True,
                keepalive_timeout=60
            )
            
            timeout = aiohttp.ClientTimeout(
                total=30,
                connect=10,
                sock_read=20
            )
            
            self._session = aiohttp.ClientSession(
                connector=self._connector,
                timeout=timeout
            )
        
        return self._session
    
    async def close(self):
        """Fecha pool de conexões"""
        if self._session and not self._session.closed:
            await self._session.close()
        if self._connector:
            await self._connector.close()

# Pool global
connection_pool = ConnectionPool()

class BaseScraper(ABC):
    def __init__(self, site_config: Dict[str, Any]):
        self.site_config = site_config
        self.name = site_config.get('name', 'Unknown')
        self.base_url = site_config.get('base_url', '')
        self.delay = site_config.get('delay', 2)
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'pt-BR,pt;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate',  # Removido br (brotli) temporariamente
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
        self.max_retries = 3
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        ]
    
    @abstractmethod
    async def search_products(self, search_term: str) -> List[Dict[str, Any]]:
        """Busca produtos para um termo específico"""
        pass
    
    @abstractmethod
    def parse_product(self, product_html) -> Dict[str, Any]:
        """Extrai informações de um produto do HTML"""
        pass

    def get_random_user_agent(self) -> str:
        """Retorna um User-Agent aleatório"""
        return random.choice(self.user_agents)

    async def smart_delay(self):
        """Delay inteligente com variação humana"""
        base_delay = self.delay
        # Adiciona variação humana (distribuição normal)
        human_delay = max(0.5, random.normalvariate(base_delay, base_delay * 0.3))
        # Adiciona jitter aleatório
        jitter = random.uniform(0.8, 1.2)
        final_delay = human_delay * jitter
        
        await asyncio.sleep(final_delay)
    
    async def make_request(self, url: str) -> str:
        """Faz requisição HTTP com tratamento de erros e retry usando pool de conexões"""
        
        start_time = time.time()
        
        for attempt in range(self.max_retries):
            try:
                # Rotacionar User-Agent a cada tentativa
                headers = self.headers.copy()
                headers['User-Agent'] = self.get_random_user_agent()
                
                # Usa pool de conexões global
                session = await connection_pool.get_session()
                
                async with session.get(url, headers=headers) as response:
                    if response.status == 200:
                        try:
                            content = await response.text()
                            duration = time.time() - start_time
                            log_request(url, 'success', self.name, 
                                       duration=duration, status_code=200)
                            return content
                        except Exception as decode_error:
                            log_error(decode_error, f"Decode error for {self.name}", 
                                     url=url, attempt=attempt+1)
                            print(f"Erro ao decodificar resposta de {url}: {decode_error}")
                            # Tentar com encoding específico
                            try:
                                content = await response.text(encoding='utf-8', errors='ignore')
                                duration = time.time() - start_time
                                log_request(url, 'success', self.name, 
                                           duration=duration, status_code=200, 
                                           note='fallback_encoding')
                                return content
                            except:
                                return ""
                    else:
                        log_request(url, 'failed', self.name, 
                                   status_code=response.status, attempt=attempt+1)
                        print(f"Erro HTTP {response.status} para {url}")
                        
                        if attempt < self.max_retries - 1:
                            await self.smart_delay()
                            continue
                        else:
                            return ""
                        
            except aiohttp.ClientError as e:
                log_error(e, f"HTTP request error for {self.name}", 
                         url=url, attempt=attempt+1)
                print(f"Erro na requisição para {url}: {e}")
                
                if attempt < self.max_retries - 1:
                    await self.smart_delay()
                    continue
                else:
                    break
            
            except Exception as e:
                log_error(e, f"Unexpected error for {self.name}", 
                         url=url, attempt=attempt+1)
                print(f"Erro inesperado para {url}: {e}")
                
                if attempt < self.max_retries - 1:
                    await self.smart_delay()
                    continue
                else:
                    break
        
        # Se chegou aqui, todas as tentativas falharam
        duration = time.time() - start_time
        log_request(url, 'failed', self.name, duration=duration, attempts=self.max_retries)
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
        await self.smart_delay()