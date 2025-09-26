#!/usr/bin/env python3
"""
Testes automatizados para as APIs do Deal Finder
"""
import pytest
import asyncio
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
import sys
import os

# Adicionar o diretório raiz ao path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dashboard_stable import app

# Configurar cliente de teste com compatibilidade
try:
    # Tenta a forma moderna primeiro
    client = TestClient(app=app)
except TypeError:
    # Fallback para versões mais antigas
    client = TestClient(app)

class TestAnalyticsAPI:
    """Testes para a API de Analytics"""
    
    def test_analytics_success(self):
        """Testa se a API de analytics retorna dados válidos"""
        response = client.get("/api/v2/analytics")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "summary" in data
        assert "site_stats" in data
        assert "top_deals" in data
        assert "categories" in data
        assert "daily_trends" in data
        
    def test_analytics_structure(self):
        """Testa a estrutura dos dados de analytics"""
        response = client.get("/api/v2/analytics")
        data = response.json()
        
        # Verifica estrutura do summary
        summary = data["summary"]
        assert "deals_24h" in summary
        assert "deals_7d" in summary
        assert "avg_discount_24h" in summary
        
        # Verifica se valores são numéricos
        assert isinstance(summary["deals_24h"], int)
        assert isinstance(summary["deals_7d"], int)
        assert isinstance(summary["avg_discount_24h"], (int, float))

class TestAlertsAPI:
    """Testes para a API de Alertas"""
    
    def test_alerts_success(self):
        """Testa se a API de alertas retorna dados válidos"""
        response = client.get("/api/v2/alerts")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "stats" in data
        assert "rules" in data
        
    def test_alerts_structure(self):
        """Testa a estrutura dos dados de alertas"""
        response = client.get("/api/v2/alerts")
        data = response.json()
        
        # Verifica stats
        stats = data["stats"]
        assert "total_alerts" in stats
        assert "active_alerts" in stats
        assert "triggered_24h" in stats
        
        # Verifica rules
        rules = data["rules"]
        assert isinstance(rules, list)
        
        if rules:  # Se há rules, verifica estrutura
            rule = rules[0]
            assert "id" in rule
            assert "name" in rule
            assert "enabled" in rule
            assert "priority" in rule

class TestDealsAPI:
    """Testes para a API de Deals"""
    
    def test_deals_success(self):
        """Testa se a API de deals retorna dados válidos"""
        response = client.get("/api/v2/deals")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "data" in data
        assert "total" in data
        
    def test_deals_structure(self):
        """Testa a estrutura dos dados de deals"""
        response = client.get("/api/v2/deals")
        data = response.json()
        
        deals = data["data"]
        assert isinstance(deals, list)
        assert isinstance(data["total"], int)
        
        # Se há deals, verifica estrutura básica
        if deals:
            deal = deals[0]
            # Campos esperados em um deal
            expected_fields = ["title", "price", "site", "url"]
            for field in expected_fields:
                assert field in deal or deal.get(field) is not None

class TestSystemStatusAPI:
    """Testes para a API de System Status"""
    
    def test_system_status_success(self):
        """Testa se a API de system status retorna dados válidos"""
        response = client.get("/api/v2/system-status")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "system" in data
        
    def test_system_status_structure(self):
        """Testa a estrutura dos dados de system status"""
        response = client.get("/api/v2/system-status")
        data = response.json()
        
        system = data["system"]
        assert "database" in system
        assert "scrapers" in system
        assert "alerts" in system
        
        # Verifica database
        db = system["database"]
        assert "status" in db
        assert "total_products" in db
        assert "active_deals" in db

class TestDashboardPages:
    """Testes para as páginas do dashboard"""
    
    def test_home_page(self):
        """Testa se a página inicial carrega"""
        response = client.get("/")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]
        
    def test_analytics_test_page(self):
        """Testa se a página de teste de analytics carrega"""
        response = client.get("/test-analytics")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]

class TestErrorHandling:
    """Testes para tratamento de erros"""
    
    def test_nonexistent_endpoint(self):
        """Testa comportamento para endpoint inexistente"""
        response = client.get("/api/v2/nonexistent")
        assert response.status_code == 404
        
    @patch('dashboard_stable.price_tracker.get_recent_deals')
    def test_analytics_error_handling(self, mock_get_deals):
        """Testa tratamento de erro na API de analytics"""
        # Simula erro no price_tracker
        mock_get_deals.side_effect = Exception("Database error")
        
        response = client.get("/api/v2/analytics")
        assert response.status_code == 500

def run_tests():
    """Executa todos os testes"""
    print("Executando testes automatizados do Deal Finder...\n")
    
    # Executa pytest programaticamente
    import subprocess
    result = subprocess.run([
        'python', '-m', 'pytest', __file__, '-v', '--tb=short'
    ], capture_output=True, text=True)
    
    print(result.stdout)
    if result.stderr:
        print("Erros:")
        print(result.stderr)
    
    return result.returncode == 0

if __name__ == "__main__":
    success = run_tests()
    if success:
        print("OK - Todos os testes passaram!")
    else:
        print("ERRO - Alguns testes falharam!")
        exit(1)