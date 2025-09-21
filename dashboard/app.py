"""
Dashboard web usando FastAPI
"""

from fastapi import FastAPI, Request, Query
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from typing import List, Dict, Any, Optional
import json
from datetime import datetime

from price_monitor.price_tracker import PriceTracker
from utils.logger import get_metrics, log_api_request

def create_app(settings) -> FastAPI:
    app = FastAPI(title="Deal Finder Dashboard", version="1.0.0")
    
    # Templates
    templates = Jinja2Templates(directory="dashboard/templates")
    
    # Price tracker
    price_tracker = PriceTracker(settings)
    
    @app.get("/", response_class=HTMLResponse)
    async def dashboard(request: Request):
        """Página principal do dashboard"""
        recent_deals = price_tracker.get_recent_deals(24)
        
        return templates.TemplateResponse("dashboard.html", {
            "request": request,
            "deals": recent_deals,
            "total_deals": len(recent_deals)
        })
    
    @app.get("/api/deals")
    async def get_deals(
        hours: int = 24,
        site: Optional[str] = Query(None, description="Filtrar por site (amazon, mercadolivre)"),
        category: Optional[str] = Query(None, description="Filtrar por categoria"),
        min_price: Optional[float] = Query(None, description="Preço mínimo"),
        max_price: Optional[float] = Query(None, description="Preço máximo"),
        min_discount: Optional[float] = Query(None, description="Desconto mínimo (%)"),
        search: Optional[str] = Query(None, description="Buscar no nome do produto")
    ):
        """API endpoint para obter ofertas recentes com filtros"""
        deals = price_tracker.get_recent_deals(hours)
        
        # Aplicar filtros
        if site:
            deals = [d for d in deals if site.lower() in d.get('url', '').lower()]
        
        if category:
            deals = [d for d in deals if category.lower() in d.get('title', '').lower()]
        
        if min_price is not None:
            deals = [d for d in deals if d.get('current_price', 0) >= min_price]
        
        if max_price is not None:
            deals = [d for d in deals if d.get('current_price', float('inf')) <= max_price]
        
        if min_discount is not None:
            deals = [d for d in deals if d.get('discount_percentage', 0) >= min_discount]
        
        if search:
            search_lower = search.lower()
            deals = [d for d in deals if search_lower in d.get('title', '').lower()]
        
        return {"deals": deals, "count": len(deals), "filters_applied": {
            "site": site,
            "category": category,
            "min_price": min_price,
            "max_price": max_price,
            "min_discount": min_discount,
            "search": search
        }}
    
    @app.get("/api/deals/{deal_id}")
    async def get_deal(deal_id: int):
        """API endpoint para obter detalhes de uma oferta específica"""
        # Implementar busca por ID específico
        return {"message": "Deal details endpoint"}
    
    @app.get("/api/filters")
    async def get_filter_options():
        """API endpoint para obter opções de filtros disponíveis"""
        deals = price_tracker.get_recent_deals(168)  # Últimos 7 dias
        
        # Extrair sites únicos
        sites = set()
        categories = set()
        
        for deal in deals:
            url = deal.get('url', '')
            if 'amazon' in url.lower():
                sites.add('amazon')
            elif 'mercadolivre' in url.lower():
                sites.add('mercadolivre')
            elif 'magazineluiza' in url.lower():
                sites.add('magazineluiza')
            elif 'casasbahia' in url.lower():
                sites.add('casasbahia')
            elif 'submarino' in url.lower():
                sites.add('submarino')
            elif 'americanas' in url.lower():
                sites.add('americanas')
            
            # Extrair categorias baseadas em palavras-chave no título
            title = deal.get('title', '').lower()
            if any(word in title for word in ['smartphone', 'celular', 'iphone']):
                categories.add('smartphone')
            elif any(word in title for word in ['notebook', 'laptop']):
                categories.add('notebook')
            elif any(word in title for word in ['fone', 'headphone', 'earphone']):
                categories.add('fones')
            elif any(word in title for word in ['smartwatch', 'relógio']):
                categories.add('smartwatch')
            elif any(word in title for word in ['tablet']):
                categories.add('tablet')
            elif any(word in title for word in ['monitor', 'tela']):
                categories.add('monitor')
            elif any(word in title for word in ['tv', 'televisão']):
                categories.add('tv')
            elif any(word in title for word in ['tênis', 'sapato']):
                categories.add('tênis')
        
        return {
            "sites": sorted(list(sites)),
            "categories": sorted(list(categories))
        }
    
    @app.get("/api/metrics")
    async def get_system_metrics():
        """API endpoint para métricas do sistema de scraping"""
        import time
        start_time = time.time()
        
        try:
            metrics = get_metrics()
            duration = time.time() - start_time
            log_api_request("/api/metrics", "GET", 200, duration=duration)
            return metrics
        except Exception as e:
            duration = time.time() - start_time
            log_api_request("/api/metrics", "GET", 500, duration=duration, error=str(e))
            return {"error": str(e)}
    
    @app.get("/api/stats")
    async def get_stats():
        """API endpoint para estatísticas gerais"""
        import time
        start_time = time.time()
        
        try:
            deals_today = price_tracker.get_recent_deals(24)
            deals_week = price_tracker.get_recent_deals(168)  # 7 dias
            
            stats = {
                "deals_today": len(deals_today),
                "deals_week": len(deals_week),
                "avg_discount_today": sum(d['discount_percentage'] for d in deals_today) / len(deals_today) if deals_today else 0,
                "best_deal_today": max(deals_today, key=lambda x: x['discount_percentage']) if deals_today else None
            }
            
            duration = time.time() - start_time
            log_api_request("/api/stats", "GET", 200, duration=duration)
            return stats
        except Exception as e:
            duration = time.time() - start_time
            log_api_request("/api/stats", "GET", 500, duration=duration, error=str(e))
            return {"error": str(e)}
    
    return app