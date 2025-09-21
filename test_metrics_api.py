"""
Script para testar o endpoint de métricas do dashboard
"""

import requests
import json
import subprocess
import time
import threading

def start_dashboard():
    """Inicia o dashboard em background"""
    subprocess.run(["python", "dashboard_standalone.py"], cwd="c:\\Users\\Lucas\\Documents\\Scraping")

def test_metrics_endpoint():
    """Testa o endpoint de métricas"""
    base_url = "http://localhost:8000"
    
    # Espera o servidor iniciar
    for i in range(10):
        try:
            response = requests.get(f"{base_url}/api/metrics", timeout=5)
            if response.status_code == 200:
                metrics = response.json()
                print("✅ Endpoint de métricas funcionando!")
                print(json.dumps(metrics, indent=2, ensure_ascii=False))
                return True
        except requests.exceptions.ConnectionError:
            print(f"Tentativa {i+1}/10: Aguardando servidor iniciar...")
            time.sleep(2)
    
    print("❌ Não foi possível conectar ao servidor")
    return False

if __name__ == "__main__":
    # Inicia o dashboard em thread separada
    dashboard_thread = threading.Thread(target=start_dashboard, daemon=True)
    dashboard_thread.start()
    
    # Testa o endpoint
    test_metrics_endpoint()