"""
Inicia o dashboard como aplicação standalone
"""

import uvicorn
from dashboard.app import create_app
from config.settings import Settings

if __name__ == "__main__":
    settings = Settings()
    app = create_app(settings)
    
    print("🚀 Iniciando Dashboard Deal Finder...")
    print("📊 Endpoint de métricas: http://localhost:8000/api/metrics")
    print("📈 Dashboard principal: http://localhost:8000/")
    
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")