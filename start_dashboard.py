#!/usr/bin/env python3
"""
Script para iniciar o Dashboard Interativo v2.0
Sistema completo de monitoramento e controle
"""

import sys
import os
import uvicorn
from pathlib import Path

# Adicionar o diretório raiz ao Python path
root_dir = Path(__file__).parent
sys.path.insert(0, str(root_dir))

# Configurar ambiente
os.environ.setdefault('PYTHONPATH', str(root_dir))

def main():
    """Função principal para iniciar o dashboard"""
    print("🚀 Iniciando Dashboard Interativo v2.0...")
    print("=" * 50)
    
    try:
        # Verificar se os módulos necessários estão disponíveis
        print("📦 Verificando dependências...")
        
        try:
            import dashboard.app_v2
            print("✅ Dashboard backend carregado")
        except ImportError:
            print("❌ Erro ao importar dashboard backend")
            raise
        
        # Verificar se arquivos estáticos existem
        static_dir = root_dir / 'dashboard' / 'static'
        template_dir = root_dir / 'dashboard' / 'templates'
        
        if not static_dir.exists():
            print("⚠️  Diretório static não encontrado")
        else:
            print("✅ Arquivos estáticos encontrados")
            
        if not template_dir.exists():
            print("⚠️  Diretório templates não encontrado")
        else:
            print("✅ Templates encontrados")
        
        print("=" * 50)
        print("🌐 Dashboard será acessível em:")
        print("   http://localhost:8001")
        print("   http://127.0.0.1:8001")
        print("=" * 50)
        print("💡 Para parar o servidor: Ctrl+C")
        print("=" * 50)
        
        # Iniciar servidor
        uvicorn.run(
            "dashboard.app_v2:app",
            host="0.0.0.0",
            port=8001,
            reload=True,
            reload_dirs=[str(root_dir)],
            log_level="info"
        )
        
    except ImportError as e:
        print(f"❌ Erro ao importar módulos: {e}")
        print("💡 Execute: pip install fastapi uvicorn jinja2 python-multipart")
        sys.exit(1)
        
    except KeyboardInterrupt:
        print("\n\n👋 Dashboard finalizado pelo usuário")
        
    except (OSError, RuntimeError) as e:
        print(f"❌ Erro ao iniciar servidor: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()