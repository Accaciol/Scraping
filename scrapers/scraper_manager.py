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
        """Executa scraping em todos os sites configurados"""
        all_products = []
        search_terms = self.settings.get_search_terms()
        
        for scraper_name, scraper in self.scrapers.items():
            print(f"Executando scraper: {scraper_name}")
            
            for term in search_terms:
                try:
                    products = await scraper.search_products(term)
                    all_products.extend(products)
                    
                    # Log dos produtos encontrados
                    log_products_found(scraper_name, term, len(products))
                    print(f"  {term}: {len(products)} produtos encontrados")
                    
                    # Delay entre buscas
                    await asyncio.sleep(2)
                    
                except Exception as e:
                    log_error(e, f"Scraper {scraper_name}", search_term=term)
                    print(f"Erro no scraper {scraper_name} para '{term}': {e}")
        
        return all_products
    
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