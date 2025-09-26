#!/usr/bin/env python3
"""
Validador de performance e qualidade do código
"""
import time
import psutil
import asyncio
from typing import Dict, Any
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dashboard_stable import app
from fastapi.testclient import TestClient

class PerformanceValidator:
    """Validador de performance das APIs"""
    
    def __init__(self):
        # Configurar cliente com compatibilidade
        try:
            self.client = TestClient(app=app)
        except TypeError:
            self.client = TestClient(app)
        self.results = {}
    
    def test_api_response_time(self, endpoint: str, max_time: float = 2.0) -> Dict[str, Any]:
        """Testa tempo de resposta de uma API"""
        times = []
        
        for _ in range(5):  # 5 requisições para média
            start_time = time.time()
            response = self.client.get(endpoint)
            end_time = time.time()
            
            response_time = end_time - start_time
            times.append(response_time)
        
        avg_time = sum(times) / len(times)
        max_time_measured = max(times)
        min_time_measured = min(times)
        
        passed = avg_time <= max_time
        
        return {
            "endpoint": endpoint,
            "avg_response_time": round(avg_time, 3),
            "max_response_time": round(max_time_measured, 3),
            "min_response_time": round(min_time_measured, 3),
            "max_allowed": max_time,
            "passed": passed,
            "status": "PASSOU" if passed else "LENTO"
        }
    
    def test_memory_usage(self) -> Dict[str, Any]:
        """Testa uso de memória durante execução"""
        process = psutil.Process()
        
        # Memória inicial
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # Fazer várias requisições
        for _ in range(10):
            self.client.get("/api/v2/analytics")
            self.client.get("/api/v2/alerts")
            self.client.get("/api/v2/deals")
        
        # Memória final
        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_increase = final_memory - initial_memory
        
        # Limite de 50MB de aumento
        passed = memory_increase <= 50
        
        return {
            "initial_memory_mb": round(initial_memory, 2),
            "final_memory_mb": round(final_memory, 2),
            "memory_increase_mb": round(memory_increase, 2),
            "passed": passed,
            "status": "OK" if passed else "VAZAMENTO"
        }
    
    def validate_all(self):
        """Executa todas as validações"""
        print("Validando performance e qualidade...\n")
        
        # Testes de tempo de resposta
        endpoints = [
            ("/api/v2/analytics", 2.0),
            ("/api/v2/alerts", 1.0),
            ("/api/v2/deals", 3.0),
            ("/api/v2/system-status", 1.0)
        ]
        
        print("TESTES DE TEMPO DE RESPOSTA")
        print("-" * 50)
        
        for endpoint, max_time in endpoints:
            result = self.test_api_response_time(endpoint, max_time)
            self.results[f"response_time_{endpoint.replace('/', '_')}"] = result
            
            print(f"{result['status']} {endpoint}")
            print(f"   Tempo médio: {result['avg_response_time']}s (máx: {max_time}s)")
            print(f"   Range: {result['min_response_time']}s - {result['max_response_time']}s")
        
        # Teste de memória
        print("\nTESTE DE USO DE MEMORIA")
        print("-" * 50)
        
        memory_result = self.test_memory_usage()
        self.results["memory_usage"] = memory_result
        
        print(f"{memory_result['status']} Uso de memória")
        print(f"   Inicial: {memory_result['initial_memory_mb']} MB")
        print(f"   Final: {memory_result['final_memory_mb']} MB")
        print(f"   Aumento: {memory_result['memory_increase_mb']} MB")
        
        # Resumo
        print("\nRESUMO DA VALIDACAO")
        print("=" * 50)
        
        passed_tests = sum(1 for r in self.results.values() if r["passed"])
        total_tests = len(self.results)
        
        print(f"OK Testes passaram: {passed_tests}/{total_tests}")
        
        if passed_tests == total_tests:
            print("SUCESSO - SISTEMA COM BOA PERFORMANCE!")
        else:
            print("AVISO - SISTEMA PRECISA DE OTIMIZACAO!")
            
            # Mostrar falhas
            print("\n🔧 Problemas encontrados:")
            for name, result in self.results.items():
                if not result["passed"]:
                    print(f"   - {name}: {result['status']}")
        
        return passed_tests == total_tests

def main():
    """Função principal"""
    validator = PerformanceValidator()
    success = validator.validate_all()
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())