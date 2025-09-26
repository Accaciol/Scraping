#!/usr/bin/env python3
"""
Monitor Rápido - Verificações frequentes e automáticas
Sistema leve para monitoramento contínuo
"""

import time
import requests
import sqlite3
import json
from datetime import datetime
from pathlib import Path
import subprocess
import sys

class QuickMonitor:
    """Monitor rápido e eficiente"""
    
    def __init__(self, interval_minutes=5):
        self.interval_seconds = interval_minutes * 60
        self.dashboard_url = "http://localhost:8001"
        self.database_path = Path(__file__).parent / 'data' / 'deals.db'
        self.running = True
        
        print(f"🚀 Monitor Rápido inicializado")
        print(f"⏰ Intervalo: {interval_minutes} minutos")
        print(f"🎯 Dashboard: {self.dashboard_url}")
        print("=" * 50)
    
    def quick_check(self):
        """Verificação rápida do sistema"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"\n🔍 [{timestamp}] Executando verificação rápida...")
        
        results = {
            'timestamp': timestamp,
            'dashboard': self.check_dashboard(),
            'database': self.check_database(),
            'disk_space': self.check_disk_space()
        }
        
        # Resumo da verificação
        status_emoji = "✅" if all(results.values()) else "⚠️"
        print(f"{status_emoji} Verificação concluída - {timestamp}")
        
        return results
    
    def check_dashboard(self):
        """Verifica se dashboard está respondendo"""
        try:
            response = requests.get(f"{self.dashboard_url}/api/v2/system-status", timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                products = data.get('system', {}).get('database', {}).get('total_products', 0)
                print(f"  🖥️ Dashboard OK ({products} produtos)")
                return True
            else:
                print(f"  ❌ Dashboard status: {response.status_code}")
                return False
                
        except requests.RequestException:
            print("  ❌ Dashboard não responde")
            return False
        except Exception as e:
            print(f"  ❌ Erro dashboard: {e}")
            return False
    
    def check_database(self):
        """Verifica status básico do banco"""
        try:
            if not self.database_path.exists():
                print("  ❌ Banco de dados não encontrado")
                return False
            
            conn = sqlite3.connect(self.database_path, timeout=5)
            cursor = conn.cursor()
            
            cursor.execute("SELECT COUNT(*) FROM products")
            total = cursor.fetchone()[0]
            
            cursor.execute("""
                SELECT COUNT(*) FROM products 
                WHERE last_updated >= datetime('now', '-1 hour')
            """)
            recent = cursor.fetchone()[0]
            
            conn.close()
            
            print(f"  🗄️ Database OK ({total} total, {recent} atualizados na última hora)")
            return True
            
        except Exception as e:
            print(f"  ❌ Erro database: {e}")
            return False
    
    def check_disk_space(self):
        """Verifica espaço em disco"""
        try:
            import shutil
            
            total, used, free = shutil.disk_usage(Path(__file__).parent)
            
            # Converter para GB
            free_gb = free // (1024**3)
            total_gb = total // (1024**3)
            used_percent = (used / total) * 100
            
            if free_gb < 1:  # Menos de 1GB livre
                print(f"  ⚠️ Pouco espaço: {free_gb}GB livres ({used_percent:.1f}% usado)")
                return False
            else:
                print(f"  💾 Disco OK ({free_gb}GB livres)")
                return True
                
        except Exception as e:
            print(f"  ❌ Erro disco: {e}")
            return False
    
    def run_continuous(self):
        """Executa monitoramento contínuo"""
        print(f"🔄 Iniciando monitoramento contínuo...")
        print(f"💡 Para parar: Ctrl+C")
        print("=" * 50)
        
        try:
            while self.running:
                self.quick_check()
                
                # Aguardar próxima verificação
                print(f"😴 Aguardando {self.interval_seconds//60} minutos...")
                time.sleep(self.interval_seconds)
                
        except KeyboardInterrupt:
            print(f"\n👋 Monitoramento interrompido pelo usuário")
            self.running = False
        except Exception as e:
            print(f"\n❌ Erro no monitoramento: {e}")
            self.running = False
    
    def run_once(self):
        """Executa uma única verificação"""
        results = self.quick_check()
        return all(v for v in results.values() if isinstance(v, bool))

def main():
    """Função principal"""
    if len(sys.argv) > 1:
        if sys.argv[1] == "--once":
            # Executar uma única vez
            monitor = QuickMonitor()
            success = monitor.run_once()
            sys.exit(0 if success else 1)
        elif sys.argv[1] == "--interval":
            # Intervalo personalizado
            try:
                interval = int(sys.argv[2])
                monitor = QuickMonitor(interval_minutes=interval)
                monitor.run_continuous()
            except (IndexError, ValueError):
                print("❌ Uso: python quick_monitor.py --interval <minutos>")
                sys.exit(1)
        else:
            print("❌ Opções: --once, --interval <minutos>")
            sys.exit(1)
    else:
        # Monitoramento contínuo padrão (5 minutos)
        monitor = QuickMonitor()
        monitor.run_continuous()

if __name__ == "__main__":
    main()