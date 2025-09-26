#!/usr/bin/env python3
"""
Sistema de Monitoramento Contínuo
Executa verificações automáticas em intervalos regulares
"""

import schedule
import time
import threading
import subprocess
import json
import logging
from datetime import datetime, timedelta
from pathlib import Path
import requests
import sqlite3
from typing import Dict, List, Any

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/monitoring.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class ContinuousMonitor:
    """Sistema de monitoramento contínuo"""
    
    def __init__(self):
        self.base_dir = Path(__file__).parent
        self.database_path = self.base_dir / 'data' / 'deals.db'
        self.dashboard_url = "http://localhost:8001"
        self.monitoring_active = False
        self.stats_history = []
        
        # Configurações de monitoramento
        self.config = {
            'dashboard_check_interval': 5,      # minutos
            'database_check_interval': 10,     # minutos
            'scraping_check_interval': 30,     # minutos
            'system_health_interval': 15,      # minutos
            'performance_check_interval': 60,  # minutos
            'max_history_records': 288         # 24h com checagem a cada 5min
        }
        
    def start_monitoring(self):
        """Inicia o monitoramento contínuo"""
        logger.info("🚀 Iniciando Sistema de Monitoramento Contínuo")
        logger.info("=" * 60)
        
        self.monitoring_active = True
        
        # Configurar tarefas agendadas
        self.setup_scheduled_tasks()
        
        # Executar verificação inicial
        self.run_initial_checks()
        
        # Loop principal
        self.run_monitoring_loop()
    
    def setup_scheduled_tasks(self):
        """Configura as tarefas agendadas"""
        logger.info("⚙️ Configurando tarefas agendadas...")
        
        # Dashboard health check
        schedule.every(self.config['dashboard_check_interval']).minutes.do(
            self.check_dashboard_health
        )
        
        # Database monitoring
        schedule.every(self.config['database_check_interval']).minutes.do(
            self.check_database_status
        )
        
        # Scraping system check
        schedule.every(self.config['scraping_check_interval']).minutes.do(
            self.check_scraping_system
        )
        
        # System health
        schedule.every(self.config['system_health_interval']).minutes.do(
            self.check_system_health
        )
        
        # Performance monitoring
        schedule.every(self.config['performance_check_interval']).minutes.do(
            self.check_performance_metrics
        )
        
        # Relatório diário às 8:00
        schedule.every().day.at("08:00").do(self.generate_daily_report)
        
        # Limpeza de logs semanalmente
        schedule.every().sunday.at("02:00").do(self.cleanup_old_logs)
        
        logger.info("✅ Tarefas agendadas configuradas")
    
    def run_initial_checks(self):
        """Executa verificações iniciais"""
        logger.info("🔍 Executando verificações iniciais...")
        
        try:
            self.check_dashboard_health()
            self.check_database_status()
            self.check_system_health()
            logger.info("✅ Verificações iniciais concluídas")
        except Exception as e:
            logger.error(f"❌ Erro nas verificações iniciais: {e}")
    
    def run_monitoring_loop(self):
        """Loop principal de monitoramento"""
        logger.info("🔄 Iniciando loop de monitoramento...")
        logger.info(f"📊 Intervalo de verificação: {self.config['dashboard_check_interval']} minutos")
        
        try:
            while self.monitoring_active:
                schedule.run_pending()
                time.sleep(60)  # Verificar a cada minuto
                
        except KeyboardInterrupt:
            logger.info("⏹️ Monitoramento interrompido pelo usuário")
            self.monitoring_active = False
        except Exception as e:
            logger.error(f"❌ Erro no loop de monitoramento: {e}")
    
    def check_dashboard_health(self):
        """Verifica saúde do dashboard"""
        logger.info("🖥️ Verificando saúde do dashboard...")
        
        try:
            # Verificar se o dashboard responde
            response = requests.get(f"{self.dashboard_url}/api/v2/system-status", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                # Extrair métricas
                db_products = data.get('system', {}).get('database', {}).get('total_products', 0)
                active_deals = data.get('system', {}).get('database', {}).get('active_deals', 0)
                
                logger.info(f"✅ Dashboard OK - Produtos: {db_products}, Deals ativos: {active_deals}")
                
                # Salvar estatísticas
                self.save_monitoring_stats({
                    'timestamp': datetime.now().isoformat(),
                    'type': 'dashboard_health',
                    'status': 'healthy',
                    'products': db_products,
                    'active_deals': active_deals,
                    'response_time': response.elapsed.total_seconds()
                })
                
            else:
                logger.warning(f"⚠️ Dashboard respondeu com status {response.status_code}")
                
        except requests.RequestException as e:
            logger.error(f"❌ Dashboard não responde: {e}")
            self.save_monitoring_stats({
                'timestamp': datetime.now().isoformat(),
                'type': 'dashboard_health',
                'status': 'error',
                'error': str(e)
            })
        except Exception as e:
            logger.error(f"❌ Erro ao verificar dashboard: {e}")
    
    def check_database_status(self):
        """Verifica status do banco de dados"""
        logger.info("🗄️ Verificando status do banco de dados...")
        
        try:
            if not self.database_path.exists():
                logger.error("❌ Arquivo de banco de dados não encontrado")
                return
            
            conn = sqlite3.connect(self.database_path)
            cursor = conn.cursor()
            
            # Estatísticas básicas
            cursor.execute("SELECT COUNT(*) FROM products")
            total_products = cursor.fetchone()[0]
            
            cursor.execute("""
                SELECT COUNT(*) FROM products 
                WHERE last_updated >= datetime('now', '-24 hours')
            """)
            recent_updates = cursor.fetchone()[0]
            
            cursor.execute("""
                SELECT COUNT(*) FROM products 
                WHERE discount_percentage > 0
            """)
            products_on_sale = cursor.fetchone()[0]
            
            # Verificar integridade
            cursor.execute("PRAGMA integrity_check")
            integrity_result = cursor.fetchone()[0]
            
            conn.close()
            
            logger.info(f"✅ DB OK - Total: {total_products}, Atualizados 24h: {recent_updates}, Em promoção: {products_on_sale}")
            
            if integrity_result != "ok":
                logger.warning(f"⚠️ Integridade do DB: {integrity_result}")
            
            # Salvar estatísticas
            self.save_monitoring_stats({
                'timestamp': datetime.now().isoformat(),
                'type': 'database_status',
                'total_products': total_products,
                'recent_updates': recent_updates,
                'products_on_sale': products_on_sale,
                'integrity': integrity_result
            })
            
        except Exception as e:
            logger.error(f"❌ Erro ao verificar banco de dados: {e}")
    
    def check_scraping_system(self):
        """Verifica sistema de scraping"""
        logger.info("🕷️ Verificando sistema de scraping...")
        
        try:
            # Verificar se há produtos atualizados recentemente
            conn = sqlite3.connect(self.database_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT site, COUNT(*) as count, MAX(last_updated) as last_update
                FROM products 
                WHERE last_updated >= datetime('now', '-2 hours')
                GROUP BY site
            """)
            
            recent_scraping = cursor.fetchall()
            conn.close()
            
            if recent_scraping:
                logger.info("✅ Sistema de scraping ativo:")
                for site, count, last_update in recent_scraping:
                    logger.info(f"   📊 {site}: {count} produtos atualizados (último: {last_update})")
            else:
                logger.warning("⚠️ Nenhuma atualização de scraping nas últimas 2 horas")
            
            # Salvar estatísticas
            self.save_monitoring_stats({
                'timestamp': datetime.now().isoformat(),
                'type': 'scraping_status',
                'recent_scraping': dict(recent_scraping) if recent_scraping else {}
            })
            
        except Exception as e:
            logger.error(f"❌ Erro ao verificar sistema de scraping: {e}")
    
    def check_system_health(self):
        """Verifica saúde geral do sistema"""
        logger.info("⚡ Verificando saúde do sistema...")
        
        try:
            import psutil
            
            # CPU e memória
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage(str(self.base_dir))
            
            logger.info(f"📊 CPU: {cpu_percent}%, RAM: {memory.percent}%, Disco: {disk.percent}%")
            
            # Verificar arquivos de log
            log_files = list(Path('logs').glob('*.log'))
            total_log_size = sum(f.stat().st_size for f in log_files) / (1024 * 1024)  # MB
            
            logger.info(f"📝 Logs: {len(log_files)} arquivos, {total_log_size:.2f} MB")
            
            # Alertas se necessário
            if cpu_percent > 80:
                logger.warning(f"⚠️ CPU alta: {cpu_percent}%")
            if memory.percent > 85:
                logger.warning(f"⚠️ Memória alta: {memory.percent}%")
            if disk.percent > 90:
                logger.warning(f"⚠️ Disco quase cheio: {disk.percent}%")
            
            # Salvar estatísticas
            self.save_monitoring_stats({
                'timestamp': datetime.now().isoformat(),
                'type': 'system_health',
                'cpu_percent': cpu_percent,
                'memory_percent': memory.percent,
                'disk_percent': disk.percent,
                'log_files_count': len(log_files),
                'total_log_size_mb': total_log_size
            })
            
        except ImportError:
            logger.warning("⚠️ psutil não instalado, estatísticas de sistema limitadas")
        except Exception as e:
            logger.error(f"❌ Erro ao verificar saúde do sistema: {e}")
    
    def check_performance_metrics(self):
        """Verifica métricas de performance"""
        logger.info("🚀 Verificando métricas de performance...")
        
        try:
            # Testar velocidade do dashboard
            start_time = time.time()
            response = requests.get(f"{self.dashboard_url}/api/v2/analytics", timeout=30)
            response_time = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                logger.info(f"✅ Analytics API: {response_time:.3f}s")
                
                # Salvar métricas
                self.save_monitoring_stats({
                    'timestamp': datetime.now().isoformat(),
                    'type': 'performance_metrics',
                    'analytics_response_time': response_time,
                    'api_status': 'healthy'
                })
            else:
                logger.warning(f"⚠️ Analytics API status: {response.status_code}")
                
        except Exception as e:
            logger.error(f"❌ Erro ao verificar performance: {e}")
    
    def save_monitoring_stats(self, stats: Dict[str, Any]):
        """Salva estatísticas de monitoramento"""
        self.stats_history.append(stats)
        
        # Manter apenas os registros mais recentes
        if len(self.stats_history) > self.config['max_history_records']:
            self.stats_history = self.stats_history[-self.config['max_history_records']:]
        
        # Salvar em arquivo JSON
        stats_file = Path('logs/monitoring_stats.json')
        try:
            with open(stats_file, 'w', encoding='utf-8') as f:
                json.dump(self.stats_history, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"❌ Erro ao salvar estatísticas: {e}")
    
    def generate_daily_report(self):
        """Gera relatório diário"""
        logger.info("📋 Gerando relatório diário...")
        
        try:
            today = datetime.now().date()
            
            # Filtrar estatísticas de hoje
            today_stats = [
                s for s in self.stats_history 
                if datetime.fromisoformat(s['timestamp']).date() == today
            ]
            
            # Resumo do dia
            dashboard_checks = len([s for s in today_stats if s['type'] == 'dashboard_health'])
            db_checks = len([s for s in today_stats if s['type'] == 'database_status'])
            system_checks = len([s for s in today_stats if s['type'] == 'system_health'])
            
            logger.info("📊 RELATÓRIO DIÁRIO")
            logger.info("=" * 40)
            logger.info(f"📅 Data: {today}")
            logger.info(f"🖥️ Verificações Dashboard: {dashboard_checks}")
            logger.info(f"🗄️ Verificações Database: {db_checks}")
            logger.info(f"⚡ Verificações Sistema: {system_checks}")
            logger.info("=" * 40)
            
        except Exception as e:
            logger.error(f"❌ Erro ao gerar relatório diário: {e}")
    
    def cleanup_old_logs(self):
        """Limpa logs antigos"""
        logger.info("🧹 Limpando logs antigos...")
        
        try:
            log_dir = Path('logs')
            cutoff_date = datetime.now() - timedelta(days=30)
            
            cleaned_files = 0
            for log_file in log_dir.glob('*.log'):
                if log_file.stat().st_mtime < cutoff_date.timestamp():
                    log_file.unlink()
                    cleaned_files += 1
            
            logger.info(f"✅ {cleaned_files} arquivos de log antigos removidos")
            
        except Exception as e:
            logger.error(f"❌ Erro ao limpar logs: {e}")
    
    def stop_monitoring(self):
        """Para o monitoramento"""
        logger.info("⏹️ Parando monitoramento...")
        self.monitoring_active = False

def main():
    """Função principal"""
    try:
        monitor = ContinuousMonitor()
        monitor.start_monitoring()
    except KeyboardInterrupt:
        logger.info("👋 Monitoramento finalizado pelo usuário")
    except Exception as e:
        logger.error(f"❌ Erro fatal: {e}")

if __name__ == "__main__":
    main()