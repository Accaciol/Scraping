"""
Sistema de logging estruturado para o Deal Finder
"""

import logging
import logging.handlers
import json
import os
from datetime import datetime
from typing import Dict, Any, Optional
import traceback

class JSONFormatter(logging.Formatter):
    """Formatter customizado para logs em formato JSON"""
    
    def format(self, record):
        log_entry = {
            'timestamp': datetime.fromtimestamp(record.created).isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno
        }
        
        # Adiciona informações extras se existirem
        if hasattr(record, 'extra_data') and getattr(record, 'extra_data', None):
            log_entry.update(getattr(record, 'extra_data'))
        
        # Adiciona stack trace para erros
        if record.exc_info:
            log_entry['exception'] = traceback.format_exception(*record.exc_info)
        
        return json.dumps(log_entry, ensure_ascii=False)

class DealFinderLogger:
    """Classe principal para gerenciar logging do sistema"""
    
    def __init__(self, log_dir: str = "logs"):
        self.log_dir = log_dir
        self.setup_logging()
        
        # Contadores para métricas
        self.metrics = {
            'requests_total': 0,
            'requests_success': 0,
            'requests_failed': 0,
            'products_found': 0,
            'deals_detected': 0,
            'sites_scraped': set(),
            'errors_by_type': {},
            'start_time': datetime.now()
        }
    
    def setup_logging(self):
        """Configura o sistema de logging"""
        os.makedirs(self.log_dir, exist_ok=True)
        
        # Configuração do root logger
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.INFO)
        
        # Remove handlers existentes
        for handler in root_logger.handlers[:]:
            root_logger.removeHandler(handler)
        
        # Handler para arquivo principal com rotação
        main_file_handler = logging.handlers.RotatingFileHandler(
            filename=os.path.join(self.log_dir, 'deal_finder.log'),
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5,
            encoding='utf-8'
        )
        main_file_handler.setFormatter(JSONFormatter())
        main_file_handler.setLevel(logging.INFO)
        
        # Handler para erros separado
        error_file_handler = logging.handlers.RotatingFileHandler(
            filename=os.path.join(self.log_dir, 'errors.log'),
            maxBytes=5*1024*1024,  # 5MB
            backupCount=3,
            encoding='utf-8'
        )
        error_file_handler.setFormatter(JSONFormatter())
        error_file_handler.setLevel(logging.ERROR)
        
        # Handler para console (mais simples)
        console_handler = logging.StreamHandler()
        console_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        console_handler.setLevel(logging.INFO)
        
        # Adiciona handlers
        root_logger.addHandler(main_file_handler)
        root_logger.addHandler(error_file_handler)
        root_logger.addHandler(console_handler)
        
        # Logger específico para scrapers
        self.scraper_logger = logging.getLogger('scraper')
        self.api_logger = logging.getLogger('api')
        self.system_logger = logging.getLogger('system')
    
    def log_request(self, url: str, status: str, site: str, duration: Optional[float] = None, **kwargs):
        """Log de requisições HTTP"""
        self.metrics['requests_total'] += 1
        self.metrics['sites_scraped'].add(site)
        
        if status == 'success':
            self.metrics['requests_success'] += 1
        else:
            self.metrics['requests_failed'] += 1
        
        extra_data = {
            'url': url,
            'status': status,
            'site': site,
            'duration_seconds': duration,
            'type': 'http_request'
        }
        extra_data.update(kwargs)
        
        level = logging.INFO if status == 'success' else logging.WARNING
        self.scraper_logger.log(
            level,
            f"HTTP {status} for {site}: {url}",
            extra={'extra_data': extra_data}
        )
    
    def log_products_found(self, site: str, category: str, count: int, **kwargs):
        """Log de produtos encontrados"""
        self.metrics['products_found'] += count
        
        extra_data = {
            'site': site,
            'category': category,
            'product_count': count,
            'type': 'products_scraped'
        }
        extra_data.update(kwargs)
        
        self.scraper_logger.info(
            f"Found {count} products on {site} for category '{category}'",
            extra={'extra_data': extra_data}
        )
    
    def log_deals_detected(self, deals: list, **kwargs):
        """Log de ofertas detectadas"""
        count = len(deals)
        self.metrics['deals_detected'] += count
        
        # Calcula estatísticas das ofertas
        if deals:
            discounts = [deal.get('discount_percentage', 0) for deal in deals]
            avg_discount = sum(discounts) / len(discounts)
            max_discount = max(discounts)
        else:
            avg_discount = max_discount = 0
        
        extra_data = {
            'deals_count': count,
            'avg_discount': round(avg_discount, 2),
            'max_discount': round(max_discount, 2),
            'type': 'deals_detected'
        }
        extra_data.update(kwargs)
        
        self.system_logger.info(
            f"Detected {count} deals with avg discount {avg_discount:.1f}%",
            extra={'extra_data': extra_data}
        )
    
    def log_error(self, error: Exception, context: Optional[str] = None, **kwargs):
        """Log de erros com contexto"""
        error_type = type(error).__name__
        
        if error_type not in self.metrics['errors_by_type']:
            self.metrics['errors_by_type'][error_type] = 0
        self.metrics['errors_by_type'][error_type] += 1
        
        extra_data = {
            'error_type': error_type,
            'error_message': str(error),
            'context': context,
            'type': 'error'
        }
        extra_data.update(kwargs)
        
        self.system_logger.error(
            f"Error in {context}: {error}",
            exc_info=True,
            extra={'extra_data': extra_data}
        )
    
    def log_api_request(self, endpoint: str, method: str, status_code: int, 
                       duration: Optional[float] = None, **kwargs):
        """Log de requisições da API"""
        extra_data = {
            'endpoint': endpoint,
            'method': method,
            'status_code': status_code,
            'duration_seconds': duration,
            'type': 'api_request'
        }
        extra_data.update(kwargs)
        
        level = logging.INFO if status_code < 400 else logging.WARNING
        self.api_logger.log(
            level,
            f"{method} {endpoint} - {status_code}",
            extra={'extra_data': extra_data}
        )
    
    def get_metrics(self) -> Dict[str, Any]:
        """Retorna métricas atuais do sistema"""
        uptime = datetime.now() - self.metrics['start_time']
        
        return {
            'uptime_seconds': uptime.total_seconds(),
            'requests_total': self.metrics['requests_total'],
            'requests_success': self.metrics['requests_success'],
            'requests_failed': self.metrics['requests_failed'],
            'success_rate': (
                self.metrics['requests_success'] / max(1, self.metrics['requests_total'])
            ) * 100,
            'products_found': self.metrics['products_found'],
            'deals_detected': self.metrics['deals_detected'],
            'sites_scraped': list(self.metrics['sites_scraped']),
            'errors_by_type': dict(self.metrics['errors_by_type']),
            'timestamp': datetime.now().isoformat()
        }
    
    def reset_metrics(self):
        """Reseta contadores de métricas"""
        self.metrics = {
            'requests_total': 0,
            'requests_success': 0,
            'requests_failed': 0,
            'products_found': 0,
            'deals_detected': 0,
            'sites_scraped': set(),
            'errors_by_type': {},
            'start_time': datetime.now()
        }

# Instância global do logger
deal_finder_logger = DealFinderLogger()

# Funções de conveniência
def log_request(url: str, status: str, site: str, **kwargs):
    """Função de conveniência para log de requisições"""
    deal_finder_logger.log_request(url, status, site, **kwargs)

def log_products_found(site: str, category: str, count: int, **kwargs):
    """Função de conveniência para log de produtos"""
    deal_finder_logger.log_products_found(site, category, count, **kwargs)

def log_deals_detected(deals: list, **kwargs):
    """Função de conveniência para log de ofertas"""
    deal_finder_logger.log_deals_detected(deals, **kwargs)

def log_error(error: Exception, context: Optional[str] = None, **kwargs):
    """Função de conveniência para log de erros"""
    deal_finder_logger.log_error(error, context, **kwargs)

def log_api_request(endpoint: str, method: str, status_code: int, **kwargs):
    """Função de conveniência para log de API"""
    deal_finder_logger.log_api_request(endpoint, method, status_code, **kwargs)

def get_metrics() -> Dict[str, Any]:
    """Função de conveniência para obter métricas"""
    return deal_finder_logger.get_metrics()