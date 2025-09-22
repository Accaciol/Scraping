"""
Gerenciador de scrapers para diferentes sites de e-commerce
"""

import asyncio
import aiohttp
from typing import List, Dict, Any, Optional
from scrapers.base_scraper import BaseScraper
from scrapers.mercadolivre_scraper import MercadoLivreScraper
from scrapers.amazon_scraper import AmazonScraper
from scrapers.magazineluiza_scraper import MagazineLuizaScraper
from scrapers.casasbahia_scraper import CasasBahiaScraper
from scrapers.submarino_scraper import SubmarinoScraper
from scrapers.americanas_scraper import AmericanasScraper
from utils.logger import log_products_found, log_error, get_metrics
from utils.cache import scraping_cache

class ScraperManager:
    def __init__(self, settings):
        self.settings = settings
        self.scrapers = self._initialize_scrapers()
    
    def _initialize_scrapers(self) -> Dict[str, BaseScraper]:
        """Inicializa scrapers para cada site configurado"""
        scrapers = {}
        
        for site in self.settings.get_enabled_sites():
            site_name = site.get('name', '').lower()
            
            if site_name == 'mercadolivre':
                scrapers[site_name] = MercadoLivreScraper(site)
            elif site_name == 'amazon':
                scrapers[site_name] = AmazonScraper(site)
            elif site_name == 'magazineluiza':
                scrapers[site_name] = MagazineLuizaScraper(site)
            elif site_name == 'casasbahia':
                scrapers[site_name] = CasasBahiaScraper(site)
            elif site_name == 'submarino':
                scrapers[site_name] = SubmarinoScraper(site)
            elif site_name == 'americanas':
                scrapers[site_name] = AmericanasScraper(site)
            # Adicione mais scrapers aqui conforme necessário
        
        return scrapers
    
    async def scrape_all_sites(self) -> List[Dict[str, Any]]:
        """Executa scraping em todos os sites configurados com paralelização"""
        search_terms = self.settings.get_search_terms()
        
        # Cria tarefas para todos os scrapers e termos em paralelo
        tasks = []
        for scraper_name, scraper in self.scrapers.items():
            for term in search_terms:
                task = self._scrape_site_term(scraper_name, scraper, term)
                tasks.append(task)
        
        # Executa todas as tarefas em paralelo com limite de concorrência
        semaphore = asyncio.Semaphore(4)  # Máximo 4 scrapers simultâneos
        limited_tasks = [self._limited_scrape(semaphore, task) for task in tasks]
        
        results = await asyncio.gather(*limited_tasks, return_exceptions=True)
        
        # Processa resultados
        all_products = []
        for result in results:
            if isinstance(result, list):
                all_products.extend(result)
            elif isinstance(result, Exception):
                print(f"Erro em tarefa paralela: {result}")
        
        return all_products
    
    async def _limited_scrape(self, semaphore: asyncio.Semaphore, task):
        """Executa scraping com limite de concorrência"""
        async with semaphore:
            return await task
    
    async def _scrape_site_term(self, scraper_name: str, scraper: BaseScraper, term: str) -> List[Dict[str, Any]]:
        """Executa scraping para um site e termo específico"""
        try:
            print(f"Executando scraper: {scraper_name} - {term}")
            
            # Verifica cache primeiro
            cached_results = await scraping_cache.get(scraper_name, term, 1800)  # 30 minutos
            if cached_results is not None:
                print(f"  Cache HIT para {scraper_name} - {term}: {len(cached_results)} produtos")
                log_products_found(scraper_name, term, len(cached_results))
                return cached_results
            
            # Cache miss - executa scraping
            print(f"  Cache MISS para {scraper_name} - {term}")
            products = await scraper.search_products(term)
            
            # Salva no cache se houver produtos
            if products:
                await scraping_cache.set(scraper_name, term, products)
            
            # Log dos produtos encontrados
            log_products_found(scraper_name, term, len(products))
            print(f"  {scraper_name} - {term}: {len(products)} produtos encontrados")
            
            return products
            
        except Exception as e:
            log_error(e, f"Scraper {scraper_name}", search_term=term)
            print(f"Erro no scraper {scraper_name} para '{term}': {e}")
            return []
    
    def get_scraper(self, site_name: str) -> Optional[BaseScraper]:
        """Retorna scraper específico para um site"""
        return self.scrapers.get(site_name.lower())
    
    def add_scraper(self, site_name: str, scraper: BaseScraper):
        """Adiciona novo scraper"""
        self.scrapers[site_name.lower()] = scraper
    
    def remove_scraper(self, site_name: str):
        """Remove scraper"""
        if site_name.lower() in self.scrapers:
            del self.scrapers[site_name.lower()]
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas do cache"""
        return scraping_cache.get_stats()
    
    def clear_cache(self) -> None:
        """Limpa todo o cache"""
        scraping_cache.clear_all()
        print("Cache limpo com sucesso")
    
    def clear_expired_cache(self) -> int:
        """Remove apenas caches expirados"""
        removed = scraping_cache.clear_expired()
        print(f"Removidos {removed} caches expirados")
        return removed
    
    async def scrape_all_sites_fast(self) -> List[Dict[str, Any]]:
        """Versão ultra-rápida que usa cache agressivamente"""
        search_terms = self.settings.get_search_terms()
        
        # Executa tudo em paralelo sem limitações
        tasks = []
        for scraper_name, scraper in self.scrapers.items():
            for term in search_terms:
                task = self._scrape_site_term_fast(scraper_name, scraper, term)
                tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Processa resultados
        all_products = []
        for result in results:
            if isinstance(result, list):
                all_products.extend(result)
        
        return all_products
    
    async def _scrape_site_term_fast(self, scraper_name: str, scraper: BaseScraper, term: str) -> List[Dict[str, Any]]:
        """Versão rápida que prioriza cache"""
        try:
            # Verifica cache com TTL mais longo (2 horas)
            cached_results = await scraping_cache.get(scraper_name, term, 7200)
            if cached_results is not None:
                return cached_results
            
            # Se não há cache, executa scraping normal
            return await self._scrape_site_term(scraper_name, scraper, term)
            
        except Exception as e:
            print(f"Erro no scraper rápido {scraper_name} para '{term}': {e}")
            return []