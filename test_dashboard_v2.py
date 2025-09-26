#!/usr/bin/env python3
"""
Teste do Dashboard Interativo v2.0
Verifica todas as funcionalidades e APIs
"""

import requests
import json
import time
from pathlib import Path

class DashboardTester:
    def __init__(self, base_url="http://localhost:8001"):
        self.base_url = base_url
        self.session = requests.Session()
        self.test_results = []
        
    def log_test(self, test_name, success, message="", response_time=None):
        """Log do resultado do teste"""
        status = "✅ PASS" if success else "❌ FAIL"
        time_info = f" ({response_time:.3f}s)" if response_time else ""
        
        result = {
            'test': test_name,
            'success': success,
            'message': message,
            'response_time': response_time
        }
        
        self.test_results.append(result)
        print(f"{status} {test_name}{time_info}")
        if message:
            print(f"    {message}")
    
    def test_dashboard_home(self):
        """Testa se a página principal carrega"""
        try:
            start_time = time.time()
            response = self.session.get(f"{self.base_url}/")
            end_time = time.time()
            
            success = response.status_code == 200 and "Dashboard Interativo" in response.text
            self.log_test(
                "Dashboard Home Page",
                success,
                f"Status: {response.status_code}, Tamanho: {len(response.content)} bytes",
                end_time - start_time
            )
            return success
            
        except Exception as e:
            self.log_test("Dashboard Home Page", False, f"Erro: {e}")
            return False
    
    def test_api_analytics(self):
        """Testa endpoint de analytics"""
        try:
            start_time = time.time()
            response = self.session.get(f"{self.base_url}/api/v2/analytics")
            end_time = time.time()
            
            success = response.status_code == 200
            data = {}
            if success:
                data = response.json()
                required_keys = ['summary', 'daily_trends', 'site_stats']
                success = all(key in data for key in required_keys)
                
            self.log_test(
                "API Analytics",
                success,
                f"Status: {response.status_code}, Chaves: {list(data.keys()) if data else 'N/A'}",
                end_time - start_time
            )
            return success
            
        except Exception as e:
            self.log_test("API Analytics", False, f"Erro: {e}")
            return False
    
    def test_api_deals(self):
        """Testa endpoint de deals"""
        try:
            start_time = time.time()
            response = self.session.get(f"{self.base_url}/api/v2/deals?limit=5")
            end_time = time.time()
            
            success = response.status_code == 200
            data = {}
            if success:
                data = response.json()
                success = 'data' in data and isinstance(data['data'], list)
                
            self.log_test(
                "API Deals",
                success,
                f"Status: {response.status_code}, Deals: {len(data.get('data', [])) if data else 0}",
                end_time - start_time
            )
            return success
            
        except Exception as e:
            self.log_test("API Deals", False, f"Erro: {e}")
            return False
    
    def test_api_system_status(self):
        """Testa endpoint de status do sistema"""
        try:
            start_time = time.time()
            response = self.session.get(f"{self.base_url}/api/v2/system-status")
            end_time = time.time()
            
            success = response.status_code == 200
            data = {}
            if success:
                data = response.json()
                success = 'system' in data and 'database' in data['system']
                
            self.log_test(
                "API System Status",
                success,
                f"Status: {response.status_code}, DB produtos: {data.get('system', {}).get('database', {}).get('total_products', 'N/A') if data else 'N/A'}",
                end_time - start_time
            )
            return success
            
        except Exception as e:
            self.log_test("API System Status", False, f"Erro: {e}")
            return False
    
    def test_api_search(self):
        """Testa endpoint de busca"""
        try:
            start_time = time.time()
            response = self.session.get(f"{self.base_url}/api/v2/search?q=notebook&limit=3")
            end_time = time.time()
            
            success = response.status_code == 200
            data = {}
            if success:
                data = response.json()
                success = 'results' in data
                
            self.log_test(
                "API Search",
                success,
                f"Status: {response.status_code}, Resultados: {len(data.get('results', [])) if data else 0}",
                end_time - start_time
            )
            return success
            
        except Exception as e:
            self.log_test("API Search", False, f"Erro: {e}")
            return False
    
    def test_static_files(self):
        """Testa se arquivos estáticos carregam"""
        static_files = [
            "/static/dashboard.css",
            "/static/dashboard.js"
        ]
        
        all_success = True
        for file_path in static_files:
            try:
                start_time = time.time()
                response = self.session.get(f"{self.base_url}{file_path}")
                end_time = time.time()
                
                success = response.status_code == 200
                self.log_test(
                    f"Static File: {file_path}",
                    success,
                    f"Status: {response.status_code}, Tamanho: {len(response.content)} bytes",
                    end_time - start_time
                )
                all_success = all_success and success
                
            except Exception as e:
                self.log_test(f"Static File: {file_path}", False, f"Erro: {e}")
                all_success = False
        
        return all_success
    
    def test_websocket_endpoint(self):
        """Testa se endpoint WebSocket está disponível"""
        try:
            # Não vamos conectar ao WebSocket, apenas verificar se responde
            response = self.session.get(f"{self.base_url}/ws")
            
            # WebSocket deve retornar erro 403 ou similar (não GET)
            success = response.status_code in [403, 405, 426]  # 426 = Upgrade Required
            
            self.log_test(
                "WebSocket Endpoint",
                success,
                f"Status: {response.status_code} (esperado 403/405/426 para GET)"
            )
            return success
            
        except Exception as e:
            self.log_test("WebSocket Endpoint", False, f"Erro: {e}")
            return False
    
    def run_all_tests(self):
        """Executa todos os testes"""
        print("🧪 INICIANDO TESTES DO DASHBOARD v2.0")
        print("=" * 50)
        
        # Lista de testes
        tests = [
            self.test_dashboard_home,
            self.test_static_files,
            self.test_api_analytics,
            self.test_api_deals,
            self.test_api_system_status,
            self.test_api_search,
            self.test_websocket_endpoint
        ]
        
        # Executar testes
        start_time = time.time()
        
        for test in tests:
            try:
                test()
            except Exception as e:
                self.log_test(test.__name__, False, f"Erro inesperado: {e}")
        
        end_time = time.time()
        
        # Resumo dos resultados
        print("\n" + "=" * 50)
        print("📊 RESUMO DOS TESTES")
        print("=" * 50)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result['success'])
        failed_tests = total_tests - passed_tests
        
        print(f"Total de testes: {total_tests}")
        print(f"✅ Aprovados: {passed_tests}")
        print(f"❌ Falharam: {failed_tests}")
        print(f"📈 Taxa de sucesso: {(passed_tests/total_tests)*100:.1f}%")
        print(f"⏱️  Tempo total: {end_time - start_time:.2f}s")
        
        # Estatísticas de performance
        response_times = [r['response_time'] for r in self.test_results if r['response_time']]
        if response_times:
            avg_time = sum(response_times) / len(response_times)
            print(f"⚡ Tempo médio de resposta: {avg_time:.3f}s")
        
        print("\n🎯 STATUS GERAL:")
        if failed_tests == 0:
            print("🟢 TODOS OS TESTES PASSARAM! Dashboard funcionando perfeitamente.")
        elif failed_tests <= 2:
            print("🟡 MAIORIA DOS TESTES PASSOU. Pequenos ajustes podem ser necessários.")
        else:
            print("🔴 VÁRIOS TESTES FALHARAM. Verificar configuração do dashboard.")
        
        return failed_tests == 0

def main():
    """Função principal"""
    print("🚀 Testador do Dashboard Interativo v2.0")
    print("📍 Testando: http://localhost:8001")
    print()
    
    tester = DashboardTester()
    success = tester.run_all_tests()
    
    return 0 if success else 1

if __name__ == "__main__":
    import sys
    sys.exit(main())