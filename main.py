"""
Sistema principal de busca por promoções
"""

import argparse
import asyncio
import schedule
import time
from datetime import datetime

from scrapers.scraper_manager import ScraperManager
from price_monitor.price_tracker import PriceTracker
from notifications.notifier import Notifier
from dashboard.app import create_app
from config.settings import Settings

class DealFinder:
    def __init__(self):
        self.settings = Settings()
        self.scraper_manager = ScraperManager(self.settings)
        self.price_tracker = PriceTracker(self.settings)
        self.notifier = Notifier(self.settings)
    
    async def run_single_scan(self):
        """Executa uma varredura única por promoções"""
        print(f"[{datetime.now()}] Iniciando busca por promoções...")
        
        # Executa scrapers
        products = await self.scraper_manager.scrape_all_sites()
        print(f"Encontrados {len(products)} produtos")
        
        # Analisa preços e detecta promoções
        deals = self.price_tracker.analyze_deals(products)
        print(f"Detectadas {len(deals)} promoções")
        
        # Envia notificações se houver promoções
        if deals:
            await self.notifier.send_deal_notifications(deals)
            print("Notificações enviadas!")
        
        return deals
    
    def start_monitoring(self):
        """Inicia monitoramento contínuo"""
        print("Iniciando monitoramento contínuo...")
        
        # Agenda execução a cada hora
        schedule.every().hour.do(lambda: asyncio.run(self.run_single_scan()))
        
        # Execução inicial
        asyncio.run(self.run_single_scan())
        
        # Loop de monitoramento
        while True:
            schedule.run_pending()
            time.sleep(60)
    
    def start_dashboard(self):
        """Inicia o dashboard web"""
        import uvicorn
        app = create_app(self.settings)
        uvicorn.run(app, host="0.0.0.0", port=8000)

def main():
    parser = argparse.ArgumentParser(description="Deal Finder - Sistema de Busca por Promoções")
    parser.add_argument("--run-once", action="store_true", help="Executa uma busca única")
    parser.add_argument("--monitor", action="store_true", help="Inicia monitoramento contínuo")
    parser.add_argument("--dashboard", action="store_true", help="Inicia dashboard web")
    
    args = parser.parse_args()
    
    deal_finder = DealFinder()
    
    if args.run_once:
        asyncio.run(deal_finder.run_single_scan())
    elif args.monitor:
        deal_finder.start_monitoring()
    elif args.dashboard:
        deal_finder.start_dashboard()
    else:
        print("Use --help para ver as opções disponíveis")
        print("Exemplo: python main.py --run-once")

if __name__ == "__main__":
    main()