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
from utils.logger import log_deals_detected, log_error, get_metrics, deal_finder_logger

# Importações do sistema de alertas
try:
    from test_alert_system import AlertManager
    ALERTS_ENABLED = True
except ImportError:
    ALERTS_ENABLED = False
    print("⚠️ Sistema de alertas não disponível")

class DealFinder:
    def __init__(self):
        self.settings = Settings()
        self.scraper_manager = ScraperManager(self.settings)
        self.price_tracker = PriceTracker(self.settings)
        self.notifier = Notifier(self.settings)
        
        # Inicializar sistema de alertas se disponível
        self.alert_manager = None
        if ALERTS_ENABLED:
            try:
                self.alert_manager = AlertManager()
                print("✅ Sistema de alertas inicializado")
            except Exception as e:
                print(f"⚠️ Erro ao inicializar alertas: {e}")
    
    async def run_single_scan(self):
        """Executa uma varredura única por promoções"""
        print(f"[{datetime.now()}] Iniciando busca por promoções...")
        
        try:
            # Executa scrapers
            products = await self.scraper_manager.scrape_all_sites()
            print(f"Encontrados {len(products)} produtos")
            
            # Analisa preços e detecta promoções
            deals = self.price_tracker.analyze_deals(products)
            print(f"Detectadas {len(deals)} promoções")
            
            # Log das ofertas detectadas
            log_deals_detected(deals)
            
            # Envia notificações se houver promoções
            if deals:
                await self.notifier.send_deal_notifications(deals)
                print("Notificações enviadas!")
                
                # Sistema de alertas inteligente
                if self.alert_manager:
                    try:
                        alert_result = self.alert_manager.check_new_deals()
                        if alert_result['alerts_sent'] > 0:
                            print(f"🔔 {alert_result['alerts_sent']} alertas inteligentes enviados")
                    except Exception as e:
                        print(f"⚠️ Erro no sistema de alertas: {e}")
            
            # Exibe métricas do sistema
            metrics = get_metrics()
            print(f"Métricas: {metrics['requests_total']} requests, "
                  f"taxa de sucesso: {metrics['success_rate']:.1f}%")
            
            return deals
            
        except Exception as e:
            log_error(e, "run_single_scan")
            print(f"Erro durante a execução: {e}")
            return []
    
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
    
    def test_alerts(self):
        """Testa o sistema de alertas"""
        if not self.alert_manager:
            print("❌ Sistema de alertas não está disponível")
            return
        
        print("🧪 Testando sistema de alertas...")
        
        try:
            # Teste do sistema
            test_result = self.alert_manager.test_alert_system()
            print(f"✅ Teste concluído: {test_result['message']}")
            
            if 'alerts_sent' in test_result:
                print(f"   📧 Alertas enviados: {test_result['alerts_sent']}")
            
            # Verificar alertas reais
            check_result = self.alert_manager.check_new_deals()
            print(f"🔍 Verificação de deals: {check_result['message']}")
            
            # Dashboard de alertas
            dashboard = self.alert_manager.get_alert_dashboard()
            print(f"📊 Dashboard: {len(dashboard['active_rules'])} regras ativas")
            
        except Exception as e:
            print(f"❌ Erro no teste de alertas: {e}")
    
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
    parser.add_argument("--test-alerts", action="store_true", help="Testa sistema de alertas")
    
    args = parser.parse_args()
    
    deal_finder = DealFinder()
    
    if args.run_once:
        asyncio.run(deal_finder.run_single_scan())
    elif args.monitor:
        deal_finder.start_monitoring()
    elif args.dashboard:
        deal_finder.start_dashboard()
    elif args.test_alerts:
        deal_finder.test_alerts()
    else:
        print("Use --help para ver as opções disponíveis")
        print("Exemplo: python main.py --run-once")
        print("Exemplo: python main.py --test-alerts")

if __name__ == "__main__":
    main()