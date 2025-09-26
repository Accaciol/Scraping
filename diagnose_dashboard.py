#!/usr/bin/env python3
"""
Diagnóstico do Dashboard - Identifica problemas
"""

import sys
import traceback
from pathlib import Path

def test_imports():
    """Testa se todas as importações funcionam"""
    try:
        print("🔍 Testando importações...")
        
        import fastapi
        print(f"✅ FastAPI: {fastapi.__version__}")
        
        import uvicorn
        print("✅ Uvicorn: OK")
        
        import sqlite3
        print("✅ SQLite3: OK")
        
        import json
        print("✅ JSON: OK")
        
        from datetime import datetime
        print("✅ DateTime: OK")
        
        from pathlib import Path
        print("✅ Path: OK")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro nas importações: {e}")
        traceback.print_exc()
        return False

def test_database():
    """Testa conectividade com o banco"""
    try:
        print("\n🗄️ Testando banco de dados...")
        
        db_path = Path(__file__).parent / 'data' / 'deals.db'
        
        if not db_path.exists():
            print(f"❌ Banco não encontrado: {db_path}")
            return False
        
        import sqlite3
        conn = sqlite3.connect(db_path, timeout=5)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM products")
        count = cursor.fetchone()[0]
        
        conn.close()
        
        print(f"✅ Banco OK: {count} produtos")
        return True
        
    except Exception as e:
        print(f"❌ Erro no banco: {e}")
        traceback.print_exc()
        return False

def test_settings():
    """Testa configurações"""
    try:
        print("\n⚙️ Testando configurações...")
        
        try:
            from config.settings import Settings
            settings = Settings()
            print("✅ Settings carregadas do config")
        except:
            print("⚠️ Usando fallback settings")
            
            class FallbackSettings:
                BASE_DIR = Path(__file__).parent
                DATABASE_PATH = BASE_DIR / 'data' / 'deals.db'
                LOG_LEVEL = 'INFO'
            
            settings = FallbackSettings()
        
        print(f"✅ Database path: {getattr(settings, 'DATABASE_PATH', 'N/A')}")
        print(f"✅ Log level: {getattr(settings, 'LOG_LEVEL', 'N/A')}")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro nas configurações: {e}")
        traceback.print_exc()
        return False

def test_app_creation():
    """Testa criação da aplicação"""
    try:
        print("\n🚀 Testando criação da aplicação...")
        
        # Tentar importar e criar app
        from dashboard.app_v2 import create_advanced_app
        
        class TestSettings:
            BASE_DIR = Path(__file__).parent
            DATABASE_PATH = BASE_DIR / 'data' / 'deals.db'
            LOG_LEVEL = 'INFO'
            
            def get_database_path(self):
                return str(self.DATABASE_PATH)
            
            def get(self, key, default=None):
                if key == 'database.path':
                    return str(self.DATABASE_PATH)
                return default
        
        app = create_advanced_app(TestSettings())
        print("✅ App criada com sucesso")
        
        # Testar routes
        routes = [getattr(route, 'path', str(route)) for route in app.routes]
        print(f"✅ Routes encontradas: {len(routes)}")
        
        api_routes = [r for r in routes if r.startswith('/api')]
        print(f"✅ API routes: {len(api_routes)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro na criação da app: {e}")
        traceback.print_exc()
        return False

def test_static_files():
    """Testa arquivos estáticos"""
    try:
        print("\n📁 Testando arquivos estáticos...")
        
        static_dir = Path(__file__).parent / 'dashboard' / 'static'
        template_dir = Path(__file__).parent / 'dashboard' / 'templates'
        
        if static_dir.exists():
            files = list(static_dir.glob('*'))
            print(f"✅ Static dir: {len(files)} arquivos")
        else:
            print("❌ Static dir não encontrado")
            return False
        
        if template_dir.exists():
            templates = list(template_dir.glob('*.html'))
            print(f"✅ Templates: {len(templates)} arquivos")
        else:
            print("❌ Templates dir não encontrado")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Erro nos arquivos estáticos: {e}")
        return False

def main():
    """Executa diagnóstico completo"""
    print("🔧 DIAGNÓSTICO DO DASHBOARD")
    print("=" * 40)
    
    tests = [
        test_imports,
        test_database,
        test_settings,
        test_static_files,
        test_app_creation
    ]
    
    results = []
    
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"❌ Erro no teste {test.__name__}: {e}")
            results.append(False)
    
    print("\n" + "=" * 40)
    print("📊 RESUMO DO DIAGNÓSTICO")
    print("=" * 40)
    
    passed = sum(results)
    total = len(results)
    
    print(f"✅ Testes aprovados: {passed}/{total}")
    print(f"❌ Testes falharam: {total - passed}/{total}")
    
    if all(results):
        print("🎉 Todos os testes passaram! Dashboard deve funcionar.")
    else:
        print("⚠️ Alguns testes falharam. Verifique os erros acima.")
    
    return all(results)

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)