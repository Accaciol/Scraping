"""
Dashboard Interativo Avançado - Melhoria 6
Interface web moderna com gráficos em tempo real e controle completo
"""

from fastapi import FastAPI, Request, Query, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict, Any, Optional
import json
import asyncio
from datetime import datetime, timedelta
import sqlite3
from pathlib import Path

from price_monitor.price_tracker import PriceTracker
from utils.logger import get_metrics, log_api_request, deal_finder_logger
from utils.filters import ProductFilter, PresetFilters, FilterBuilder
from notifications.alert_system import AlertSystem
from config.settings import Settings

class ConnectionManager:
    """Gerenciador de conexões WebSocket para atualizações em tempo real"""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
    
    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)
    
    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                pass

def create_advanced_app(settings: Any) -> FastAPI:
    app = FastAPI(
        title="Deal Finder Dashboard v2.0",
        description="Dashboard interativo avançado com gráficos em tempo real",
        version="2.0.0"
    )
    
    # CORS para desenvolvimento
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Configurar arquivos estáticos e templates
    app.mount("/static", StaticFiles(directory="dashboard/static"), name="static")
    templates = Jinja2Templates(directory="dashboard/templates")
    
    # Inicializar componentes
    price_tracker = PriceTracker(settings)
    manager = ConnectionManager()
    
    # Tentar inicializar sistema de alertas
    try:
        alert_system = AlertSystem(db_path="data/deals.db")
    except Exception as e:
        deal_finder_logger.warning(f"Sistema de alertas não disponível: {e}")
        alert_system = None

    @app.get("/", response_class=HTMLResponse)
    async def dashboard_home(request: Request):
        """Página principal do dashboard moderno"""
        return templates.TemplateResponse("dashboard_v2.html", {
            "request": request,
            "title": "Deal Finder Dashboard v2.0"
        })

    @app.get("/api/v2/deals")
    async def get_deals_v2(
        hours: int = Query(24, description="Horas para buscar (padrão: 24)"),
        limit: int = Query(100, description="Limite de resultados (padrão: 100)"),
        site: Optional[str] = Query(None, description="Filtrar por site"),
        category: Optional[str] = Query(None, description="Filtrar por categoria"),
        min_price: Optional[float] = Query(None, description="Preço mínimo"),
        max_price: Optional[float] = Query(None, description="Preço máximo"),
        min_discount: Optional[float] = Query(None, description="Desconto mínimo (%)"),
        search: Optional[str] = Query(None, description="Buscar no título"),
        sort_by: str = Query("discount", description="Ordenar por: discount, price, date")
    ):
        """API v2 para obter ofertas com filtros avançados"""
        try:
            # Buscar deals base
            deals = price_tracker.get_recent_deals(hours)
            
            # Aplicar filtros usando sistema avançado
            if any([site, category, min_price, max_price, min_discount, search]):
                builder = FilterBuilder()
                
                if site:
                    builder.from_sites([site])
                if min_price:
                    builder.min_price(min_price)
                if max_price:
                    builder.max_price(max_price)
                if min_discount:
                    builder.min_discount(min_discount)
                if search:
                    builder.contains_text(search)
                
                product_filter = builder.build()
                deals = product_filter.apply(deals)
            
            # Ordenação
            if sort_by == "discount":
                deals.sort(key=lambda x: x.get('discount_percentage', 0), reverse=True)
            elif sort_by == "price":
                deals.sort(key=lambda x: x.get('price', 0))
            elif sort_by == "date":
                deals.sort(key=lambda x: x.get('detected_at', ''), reverse=True)
            
            # Limitar resultados
            deals = deals[:limit]
            
            return {
                "success": True,
                "data": deals,
                "total": len(deals),
                "filters_applied": {
                    "hours": hours,
                    "site": site,
                    "category": category,
                    "min_price": min_price,
                    "max_price": max_price,
                    "min_discount": min_discount,
                    "search": search,
                    "sort_by": sort_by
                }
            }
            
        except Exception as e:
            deal_finder_logger.error(f"Erro na API v2 deals: {e}")
            raise HTTPException(status_code=500, detail=str(e))

    @app.get("/api/v2/analytics")
    async def get_analytics():
        """Analytics avançadas para dashboard"""
        try:
            # Deals por período
            deals_24h = price_tracker.get_recent_deals(24)
            deals_7d = price_tracker.get_recent_deals(168)
            deals_30d = price_tracker.get_recent_deals(720)
            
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
                    "deals_30d": len(deals_30d),
                    "avg_discount_24h": sum(d.get('discount_percentage', 0) for d in deals_24h) / len(deals_24h) if deals_24h else 0,
                    "best_deal_24h": max(deals_24h, key=lambda x: x.get('discount_percentage', 0)) if deals_24h else None
                },
                "site_stats": site_stats,
                "top_deals": top_deals,
                "daily_trends": daily_trends,
                "categories": categories
            }
            
        except Exception as e:
            deal_finder_logger.error(f"Erro na API analytics: {e}")
            raise HTTPException(status_code=500, detail=str(e))

    @app.get("/api/v2/price-history/{product_id}")
    async def get_price_history(product_id: int):
        """Histórico de preços de um produto específico"""
        try:
            with sqlite3.connect("data/deals.db") as conn:
                # Buscar produto
                cursor = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,))
                product = cursor.fetchone()
                
                if not product:
                    raise HTTPException(status_code=404, detail="Produto não encontrado")
                
                # Buscar histórico de preços
                cursor = conn.execute("""
                    SELECT price, original_price, discount_percentage, recorded_at
                    FROM price_history 
                    WHERE product_id = ? 
                    ORDER BY recorded_at ASC
                """, (product_id,))
                
                history = []
                for row in cursor.fetchall():
                    history.append({
                        'price': row[0],
                        'original_price': row[1],
                        'discount_percentage': row[2],
                        'date': row[3]
                    })
                
                return {
                    "success": True,
                    "product": {
                        'id': product[0],
                        'title': product[1],
                        'site': product[2],
                        'url': product[3]
                    },
                    "history": history
                }
                
        except Exception as e:
            deal_finder_logger.error(f"Erro ao buscar histórico: {e}")
            raise HTTPException(status_code=500, detail=str(e))

    @app.get("/api/v2/alerts")
    async def get_alerts():
        """Gerenciamento de alertas"""
        if not alert_system:
            return {"success": False, "message": "Sistema de alertas não disponível"}
        
        try:
            stats = alert_system.get_alert_stats(hours=24)
            rules = []
            
            for rule in alert_system.rules.values():
                rules.append({
                    'id': rule.id,
                    'name': rule.name,
                    'description': rule.description,
                    'enabled': rule.enabled,
                    'priority': rule.priority.value,
                    'channels': [c.value for c in rule.channels],
                    'trigger_count': rule.trigger_count,
                    'last_triggered': rule.last_triggered
                })
            
            return {
                "success": True,
                "stats": stats,
                "rules": rules
            }
            
        except Exception as e:
            deal_finder_logger.error(f"Erro na API alerts: {e}")
            raise HTTPException(status_code=500, detail=str(e))

    @app.get("/api/v2/system-status")
    async def get_system_status():
        """Status completo do sistema"""
        try:
            # Métricas do sistema
            metrics = get_metrics()
            
            # Status do banco
            with sqlite3.connect("data/deals.db") as conn:
                cursor = conn.execute("SELECT COUNT(*) FROM products")
                total_products = cursor.fetchone()[0]
                
                cursor = conn.execute("SELECT COUNT(*) FROM deals WHERE is_active = 1")
                active_deals = cursor.fetchone()[0]
                
                cursor = conn.execute("SELECT COUNT(*) FROM price_history")
                price_records = cursor.fetchone()[0]
            
            # Status dos alertas
            alert_status = {
                "enabled": alert_system is not None,
                "active_rules": len(alert_system.rules) if alert_system else 0
            }
            
            # Últimas execuções
            import os
            log_file = "logs/deal_finder.log"
            last_execution = None
            if os.path.exists(log_file):
                try:
                    with open(log_file, 'r', encoding='utf-8') as f:
                        lines = f.readlines()
                        for line in reversed(lines[-50:]):  # Últimas 50 linhas
                            if "deals detectadas" in line.lower():
                                last_execution = line.strip()
                                break
                except:
                    pass
            
            return {
                "success": True,
                "system": {
                    "metrics": metrics,
                    "database": {
                        "total_products": total_products,
                        "active_deals": active_deals,
                        "price_records": price_records
                    },
                    "alerts": alert_status,
                    "last_execution": last_execution,
                    "uptime": datetime.now().isoformat()
                }
            }
            
        except Exception as e:
            deal_finder_logger.error(f"Erro no status do sistema: {e}")
            raise HTTPException(status_code=500, detail=str(e))

    @app.websocket("/ws")
    async def websocket_endpoint(websocket: WebSocket):
        """WebSocket para atualizações em tempo real"""
        await manager.connect(websocket)
        try:
            while True:
                # Enviar atualizações a cada 30 segundos
                await asyncio.sleep(30)
                
                # Verificar se a conexão ainda está ativa
                if websocket.client_state.name != 'CONNECTED':
                    break
                
                # Buscar novos deals
                recent_deals = price_tracker.get_recent_deals(1)  # Última hora
                
                update = {
                    "type": "deals_update",
                    "timestamp": datetime.now().isoformat(),
                    "new_deals": len(recent_deals),
                    "data": recent_deals[:5]  # Últimos 5 deals
                }
                
                try:
                    await manager.send_personal_message(json.dumps(update), websocket)
                except Exception as e:
                    print(f"Erro ao enviar mensagem WebSocket: {e}")
                    break
                
        except WebSocketDisconnect:
            pass
        except Exception as e:
            print(f"Erro no WebSocket: {e}")
        finally:
            manager.disconnect(websocket)

    @app.get("/api/v2/search")
    async def search_products(
        q: str = Query(..., description="Termo de busca"),
        limit: int = Query(50, description="Limite de resultados")
    ):
        """Busca avançada de produtos"""
        try:
            # Usar sistema de filtros para busca
            keywords = q.split()
            filter_builder = FilterBuilder()
            
            for keyword in keywords:
                filter_builder.contains_text(keyword)
            
            product_filter = filter_builder.build()
            
            # Buscar em produtos e deals
            all_deals = price_tracker.get_recent_deals(168)  # 7 dias
            results = product_filter.apply(all_deals)
            
            # Limitar resultados
            results = results[:limit]
            
            return {
                "success": True,
                "query": q,
                "results": results,
                "total": len(results)
            }
            
        except Exception as e:
            print(f"Erro na busca: {e}")
            raise HTTPException(status_code=500, detail=str(e))

    return app

# Criar instância da aplicação
try:
    from config.settings import Settings
    settings = Settings()
    app = create_advanced_app(settings)
except Exception as e:
    print(f"Erro ao criar aplicação: {e}")
    # Fallback para configuração mínima
    import tempfile
    from pathlib import Path
    
    class FallbackSettings:
        BASE_DIR = Path(__file__).parent.parent
        DATABASE_PATH = BASE_DIR / 'data' / 'deals.db'
        LOG_LEVEL = 'INFO'
        
        def get_database_path(self):
            return str(self.DATABASE_PATH)
        
        def get(self, key, default=None):
            if key == 'database.path':
                return str(self.DATABASE_PATH)
            return default
        
    app = create_advanced_app(FallbackSettings())