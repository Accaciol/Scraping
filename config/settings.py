"""
Gerenciador de configurações do sistema
"""

import json
import os
from typing import Dict, List, Any

class Settings:
    def __init__(self, config_path: str = "config/settings.json"):
        self.config_path = config_path
        self._settings = self._load_settings()
    
    def _load_settings(self) -> Dict[str, Any]:
        """Carrega configurações do arquivo JSON"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Arquivo de configuração não encontrado: {self.config_path}")
            return self._get_default_settings()
        except json.JSONDecodeError:
            print(f"Erro ao decodificar JSON: {self.config_path}")
            return self._get_default_settings()
    
    def _get_default_settings(self) -> Dict[str, Any]:
        """Retorna configurações padrão"""
        return {
            "scraping": {
                "sites": [],
                "search_terms": [],
                "max_price": 1000,
                "min_discount": 10
            },
            "notifications": {
                "email": {"enabled": False}
            },
            "database": {
                "type": "sqlite",
                "path": "data/deals.db"
            },
            "monitoring": {
                "interval_hours": 1,
                "max_retries": 3,
                "timeout_seconds": 30
            }
        }
    
    def get(self, key: str, default=None):
        """Obtém valor de configuração usando notação de ponto"""
        keys = key.split('.')
        value = self._settings
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def get_enabled_sites(self) -> List[Dict[str, Any]]:
        """Retorna lista de sites habilitados para scraping"""
        sites = self.get('scraping.sites', [])
        return [site for site in sites if site.get('enabled', False)]
    
    def get_search_terms(self) -> List[str]:
        """Retorna termos de busca configurados"""
        return self.get('scraping.search_terms', [])
    
    def get_email_config(self) -> Dict[str, Any]:
        """Retorna configurações de email"""
        return self.get('notifications.email', {})
    
    def get_database_path(self) -> str:
        """Retorna caminho do banco de dados"""
        return self.get('database.path', 'data/deals.db')
    
    def save_settings(self):
        """Salva configurações no arquivo"""
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(self._settings, f, indent=4, ensure_ascii=False)