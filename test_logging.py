"""
Script de teste para verificar se o sistema de logging está funcionando
"""

import asyncio
import json
from utils.logger import get_metrics, log_request, log_products_found, log_deals_detected, log_error

async def test_logging():
    """Testa o sistema de logging"""
    print("Testando sistema de logging...")
    
    # Simula algumas requisições
    log_request("https://test1.com", "success", "TestSite", duration=1.5, status_code=200)
    log_request("https://test2.com", "failed", "TestSite", status_code=404)
    
    # Simula produtos encontrados
    log_products_found("TestSite", "test_category", 25)
    
    # Simula ofertas detectadas
    fake_deals = [
        {"discount_percentage": 20},
        {"discount_percentage": 35},
        {"discount_percentage": 15}
    ]
    log_deals_detected(fake_deals)
    
    # Simula um erro
    try:
        raise ValueError("Erro de teste")
    except Exception as e:
        log_error(e, "test_function")
    
    # Exibe métricas
    metrics = get_metrics()
    print("\nMétricas atuais:")
    print(json.dumps(metrics, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    asyncio.run(test_logging())