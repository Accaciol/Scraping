"""
Utilities para bypass anti-bot e robustez de scraping
"""

import asyncio
import random
import time
import numpy as np
from typing import List, Optional, Callable, Any
from fake_useragent import UserAgent
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
import logging

logger = logging.getLogger(__name__)

class UserAgentRotator:
    """Rotacionador de User-Agents realistas"""
    
    def __init__(self):
        try:
            self.ua = UserAgent()
            # Lista de User-Agents conhecidos que funcionam bem
            self.fallback_agents = [
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0',
                'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            ]
        except Exception as e:
            logger.warning(f"Erro ao inicializar UserAgent: {e}")
            self.ua = None
    
    def get_random_agent(self) -> str:
        """Retorna um User-Agent aleatório"""
        try:
            if self.ua:
                return self.ua.random
        except Exception:
            pass
        
        # Fallback para lista manual
        return random.choice(self.fallback_agents)
    
    def get_chrome_agent(self) -> str:
        """Retorna um User-Agent específico do Chrome"""
        try:
            if self.ua:
                return self.ua.chrome
        except Exception:
            pass
        
        chrome_agents = [ua for ua in self.fallback_agents if 'Chrome' in ua]
        return random.choice(chrome_agents)

class SmartDelay:
    """Sistema de delays inteligentes com padrões humanos"""
    
    def __init__(self, base_delay: float = 2.0, max_delay: float = 30.0):
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.failure_count = 0
        self.success_count = 0
        
    async def wait(self, operation_type: str = "default"):
        """
        Aplica delay inteligente baseado em padrões humanos
        
        Args:
            operation_type: Tipo de operação (search, page_load, etc.)
        """
        # Delay base com distribuição normal (mais humano)
        human_delay = max(0.5, np.random.normal(self.base_delay, 0.5))
        
        # Ajuste baseado no tipo de operação
        if operation_type == "search":
            human_delay *= random.uniform(1.5, 2.5)  # Buscas demoram mais
        elif operation_type == "page_load":
            human_delay *= random.uniform(0.8, 1.2)  # Carregamento normal
        
        # Backoff exponencial para failures consecutivos
        if self.failure_count > 0:
            backoff_multiplier = min(8, 2 ** self.failure_count)
            human_delay *= backoff_multiplier
        
        # Adaptação baseada em sucessos (reduz delay gradualmente)
        if self.success_count > 5:
            human_delay *= 0.8
        
        # Jitter aleatório para evitar padrões
        jitter = random.uniform(0.7, 1.3)
        final_delay = min(self.max_delay, human_delay * jitter)
        
        logger.debug(f"Aplicando delay de {final_delay:.2f}s (tipo: {operation_type}, failures: {self.failure_count})")
        await asyncio.sleep(final_delay)
    
    def on_success(self):
        """Registra uma operação bem-sucedida"""
        self.failure_count = max(0, self.failure_count - 1)
        self.success_count += 1
        if self.success_count > 10:
            self.success_count = 5  # Evita overflow
    
    def on_failure(self):
        """Registra uma falha"""
        self.failure_count += 1
        self.success_count = 0

class EnhancedHeaders:
    """Gerador de headers HTTP realistas"""
    
    def __init__(self, user_agent_rotator: UserAgentRotator):
        self.ua_rotator = user_agent_rotator
        
    def get_realistic_headers(self, referer: Optional[str] = None) -> dict:
        """Gera headers HTTP realistas"""
        headers = {
            'User-Agent': self.ua_rotator.get_random_agent(),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'pt-BR,pt;q=0.9,en;q=0.8,en-US;q=0.7',
            'Accept-Encoding': 'gzip, deflate, br',
            'Accept-Charset': 'utf-8, iso-8859-1;q=0.5',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none' if not referer else 'same-origin',
            'Sec-Fetch-User': '?1',
            'Cache-Control': 'max-age=0',
            'DNT': '1',
        }
        
        if referer:
            headers['Referer'] = referer
        
        # Adiciona headers específicos aleatoriamente
        if random.choice([True, False]):
            headers['Sec-CH-UA'] = '"Google Chrome";v="120", "Chromium";v="120", "Not?A_Brand";v="99"'
            headers['Sec-CH-UA-Mobile'] = '?0'
            headers['Sec-CH-UA-Platform'] = '"Windows"'
        
        return headers

class RetryHandler:
    """Handler para retry automático com backoff exponencial"""
    
    @staticmethod
    def create_retry_decorator(
        max_attempts: int = 3,
        exceptions: tuple = (Exception,),
        backoff_factor: float = 2.0
    ):
        """
        Cria um decorator de retry personalizado
        
        Args:
            max_attempts: Número máximo de tentativas
            exceptions: Tupla de exceções que devem triggerar retry
            backoff_factor: Fator de multiplicação do delay
        """
        return retry(
            stop=stop_after_attempt(max_attempts),
            wait=wait_exponential(multiplier=1, min=1, max=10),
            retry=retry_if_exception_type(exceptions),
            reraise=True
        )

class AntiDetectionMixin:
    """Mixin com métodos para evitar detecção de bot"""
    
    @staticmethod
    def add_random_viewport_size(options):
        """Adiciona tamanho de viewport aleatório (para Selenium)"""
        viewports = [
            (1920, 1080), (1366, 768), (1440, 900), 
            (1536, 864), (1280, 1024), (1600, 900)
        ]
        width, height = random.choice(viewports)
        options.add_argument(f'--window-size={width},{height}')
        return options
    
    @staticmethod
    def add_stealth_options(options):
        """Adiciona opções para modo stealth (Selenium)"""
        stealth_options = [
            '--disable-blink-features=AutomationControlled',
            '--disable-dev-shm-usage',
            '--no-sandbox',
            '--disable-gpu',
            '--disable-features=VizDisplayCompositor',
            '--disable-extensions',
            '--disable-plugins',
            '--disable-images',  # Carrega mais rápido
            '--disable-javascript',  # Para sites que não dependem de JS
        ]
        
        for option in stealth_options:
            options.add_argument(option)
            
        # Remove indicadores de automação
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        return options
    
    @staticmethod
    def execute_stealth_script(driver):
        """Executa scripts para mascarar webdriver (Selenium)"""
        stealth_script = """
        Object.defineProperty(navigator, 'webdriver', {
            get: () => undefined,
        });
        
        Object.defineProperty(navigator, 'plugins', {
            get: () => [1, 2, 3, 4, 5],
        });
        
        Object.defineProperty(navigator, 'languages', {
            get: () => ['pt-BR', 'pt', 'en-US', 'en'],
        });
        
        window.chrome = {
            runtime: {},
        };
        """
        driver.execute_script(stealth_script)

# Função utilitária para simular comportamento humano
async def simulate_human_behavior():
    """Simula comportamento humano com micro-pausas"""
    # Pequenas pausas aleatórias como humanos fazem
    await asyncio.sleep(random.uniform(0.1, 0.5))

# Função para detectar se uma página foi bloqueada
def is_blocked_response(html_content: str, url: str) -> bool:
    """
    Detecta se uma resposta indica bloqueio por anti-bot
    
    Args:
        html_content: Conteúdo HTML da resposta
        url: URL da requisição
        
    Returns:
        True se detectar bloqueio
    """
    if not html_content:
        return True
    
    # Indicadores comuns de bloqueio
    blocking_indicators = [
        'access denied',
        'forbidden',
        'blocked',
        'cloudflare',
        'captcha',
        'security check',
        'rate limit',
        'too many requests',
        'suspicious activity',
        'verification',
        'robot',
        'automated'
    ]
    
    html_lower = html_content.lower()
    
    # Verifica indicadores de texto
    for indicator in blocking_indicators:
        if indicator in html_lower:
            logger.warning(f"Possível bloqueio detectado para {url}: {indicator}")
            return True
    
    # Verifica se o HTML é muito pequeno (geralmente indica erro)
    if len(html_content.strip()) < 500:
        logger.warning(f"Resposta muito pequena para {url}, possível bloqueio")
        return True
    
    return False

# Instâncias globais para uso nos scrapers
ua_rotator = UserAgentRotator()
smart_delay = SmartDelay()
header_generator = EnhancedHeaders(ua_rotator)
retry_handler = RetryHandler()