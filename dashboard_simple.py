#!/usr/bin/env python3
"""
Versão Simples do Dashboard para Teste (sem WebSocket)
"""
from fastapi import FastAPI, Request, HTTPException, Query
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import sqlite3
from datetime import datetime, timedelta
import sys
sys.path.append('.')

from price_monitor.price_tracker import PriceTracker
from utils.filters import FilterBuilder

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Arquivos estáticos e templates
app.mount("/static", StaticFiles(directory="dashboard/static"), name="static")
templates = Jinja2Templates(directory="dashboard/templates")

# Configuração básica
class SimpleSettings:
    def get_database_path(self):
        return "data/deals.db"

settings = SimpleSettings()
price_tracker = PriceTracker(settings)

@app.get("/", response_class=HTMLResponse)
async def dashboard_home(request: Request):
    """Página principal do dashboard"""
    return templates.TemplateResponse("dashboard_v2.html", {
        "request": request,
        "title": "Deal Finder Dashboard v2.0"
    })

@app.get("/test-analytics", response_class=HTMLResponse)
async def analytics_test(request: Request):
    """Página de teste para analytics"""
    return templates.TemplateResponse("analytics_test.html", {
        "request": request,
        "title": "Teste de Analytics - Deal Finder"
    })

@app.get("/api/v2/analytics")
async def get_analytics():
    """Analytics para dashboard"""
    try:
        # Deals por período
        deals_24h = price_tracker.get_recent_deals(24)
        deals_7d = price_tracker.get_recent_deals(168)
        
        # Análise por site
        site_stats = {}
        for deal in deals_7d:
            site = deal.get('site', 'unknown')
            if site not in site_stats:
                site_stats[site] = {
                    'count': 0,
                    'avg_discount': 0,
                    'total_discount': 0
                }
            site_stats[site]['count'] += 1
            site_stats[site]['total_discount'] += deal.get('discount_percentage', 0)
        
        # Calcular médias
        for site, stats in site_stats.items():
            if stats['count'] > 0:
                stats['avg_discount'] = stats['total_discount'] / stats['count']
        
        # Top deals
        top_deals = sorted(deals_7d, key=lambda x: x.get('discount_percentage', 0), reverse=True)[:10]
        
        # Trends por dia (últimos 7 dias)
        daily_trends = {}
        for i in range(7):
            date = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
            daily_trends[date] = 0
        
        for deal in deals_7d:
            try:
                deal_date = datetime.fromisoformat(deal.get('detected_at', '')).strftime('%Y-%m-%d')
                if deal_date in daily_trends:
                    daily_trends[deal_date] += 1
            except:
                pass
        
        # Categorias automáticas
        categories = {}
        for deal in deals_7d:
            title = deal.get('title', '').lower()
            category = 'outros'
            
            if any(word in title for word in ['smartphone', 'celular', 'iphone']):
                category = 'smartphones'
            elif any(word in title for word in ['notebook', 'laptop']):
                category = 'notebooks'
            elif any(word in title for word in ['tv', 'televisão']):
                category = 'tv'
            elif any(word in title for word in ['fone', 'headphone']):
                category = 'áudio'
            elif any(word in title for word in ['tênis', 'sapato']):
                category = 'calçados'
            
            categories[category] = categories.get(category, 0) + 1
        
        return {
            "success": True,
            "summary": {
                "deals_24h": len(deals_24h),
                "deals_7d": len(deals_7d),
                "deals_30d": len(deals_7d),  # Simplificado
                "avg_discount_24h": sum(d.get('discount_percentage', 0) for d in deals_24h) / len(deals_24h) if deals_24h else 0,
                "best_deal_24h": max(deals_24h, key=lambda x: x.get('discount_percentage', 0)) if deals_24h else None
            },
            "site_stats": site_stats,
            "top_deals": top_deals,
            "daily_trends": daily_trends,
            "categories": categories
        }
        
    except Exception as e:
        print(f"Erro na API analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v2/alerts")
async def get_alerts():
    """API de alertas para dashboard"""
    try:
        # Simular dados de alertas para demonstração
        return {
            "success": True,
            "stats": {
                "total_alerts": 3,
                "active_alerts": 2,
                "triggered_24h": 5,
                "avg_response_time": "2.3s"
            },
            "rules": [
                {
                    "id": 1,
                    "name": "Smartphones em Promoção",
                    "description": "Alertar quando smartphones tiverem desconto > 30%",
                    "enabled": True,
                    "priority": "high",
                    "channels": ["email"],
                    "trigger_count": 12,
                    "last_triggered": "2025-09-22 10:30:00"
                },
                {
                    "id": 2,
                    "name": "Notebooks Baratos",
                    "description": "Alertar quando notebooks custarem menos de R$ 2000",
                    "enabled": True,
                    "priority": "medium",
                    "channels": ["email", "webhook"],
                    "trigger_count": 8,
                    "last_triggered": "2025-09-22 09:15:00"
                },
                {
                    "id": 3,
                    "name": "Super Ofertas",
                    "description": "Alertar para descontos acima de 50%",
                    "enabled": False,
                    "priority": "high",
                    "channels": ["email", "sms"],
                    "trigger_count": 25,
                    "last_triggered": "2025-09-21 18:45:00"
                }
            ]
        }
    except Exception as e:
        print(f"Erro na API alerts: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v2/deals")
async def get_deals():
    """API de deals para dashboard"""
    try:
        # Buscar deals recentes
        deals = price_tracker.get_recent_deals(24)
        
        return {
            "success": True,
            "data": deals[:50],  # Limitar a 50 deals
            "total": len(deals),
            "filters_applied": {
                "hours": 24,
                "limit": 50
            }
        }
    except Exception as e:
        print(f"Erro na API deals: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v2/system-status")
async def get_system_status():
    """Status do sistema para dashboard"""
    try:
        # Simular status do sistema
        return {
            "success": True,
            "system": {
                "database": {
                    "status": "online",
                    "total_products": 2076,
                    "active_deals": 114,
                    "last_update": "2025-09-22 11:30:00"
                },
                "scrapers": {
                    "amazon": {"status": "active", "last_run": "2025-09-22 11:00:00"},
                    "mercadolivre": {"status": "active", "last_run": "2025-09-22 11:00:00"}
                },
                "alerts": {
                    "enabled": True,
                    "active_rules": 2,
                    "last_triggered": "2025-09-22 10:30:00"
                },
                "uptime": "2 hours 15 minutes"
            }
        }
    except Exception as e:
        print(f"Erro na API system-status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)