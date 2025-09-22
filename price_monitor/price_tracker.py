"""
Sistema de monitoramento e análise de preços
"""

import sqlite3
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import os
from utils.filters import ProductFilter, PresetFilters, FilterBuilder

class PriceTracker:
    def __init__(self, settings):
        self.settings = settings
        self.db_path = settings.get_database_path()
        self.init_database()
    
    def init_database(self):
        """Inicializa banco de dados SQLite"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    site TEXT NOT NULL,
                    url TEXT UNIQUE NOT NULL,
                    first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.execute('''
                CREATE TABLE IF NOT EXISTS price_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_id INTEGER,
                    price REAL NOT NULL,
                    original_price REAL,
                    discount_percentage REAL,
                    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (product_id) REFERENCES products (id)
                )
            ''')
            
            conn.execute('''
                CREATE TABLE IF NOT EXISTS deals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_id INTEGER,
                    price REAL NOT NULL,
                    original_price REAL,
                    discount_percentage REAL,
                    deal_type TEXT,
                    detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_active BOOLEAN DEFAULT 1,
                    FOREIGN KEY (product_id) REFERENCES products (id)
                )
            ''')
    
    def analyze_deals(self, products: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Analisa produtos e detecta ofertas/promoções"""
        deals = []
        min_discount = self.settings.get('scraping.min_discount', 10)
        
        for product in products:
            # Salva produto no banco
            product_id = self._save_product(product)
            
            # Verifica se é uma oferta
            if self._is_deal(product, min_discount):
                deal = self._create_deal(product, product_id)
                deals.append(deal)
        
        return deals
    
    def _save_product(self, product: Dict[str, Any]) -> int:
        """Salva produto no banco de dados"""
        with sqlite3.connect(self.db_path) as conn:
            # Verifica se produto já existe
            cursor = conn.execute(
                'SELECT id FROM products WHERE url = ?',
                (product['url'],)
            )
            existing = cursor.fetchone()
            
            if existing:
                product_id = existing[0]
                # Atualiza timestamp
                conn.execute(
                    'UPDATE products SET last_updated = CURRENT_TIMESTAMP WHERE id = ?',
                    (product_id,)
                )
            else:
                # Insere novo produto
                cursor = conn.execute(
                    'INSERT INTO products (title, site, url) VALUES (?, ?, ?)',
                    (product['title'], product['site'], product['url'])
                )
                product_id = cursor.lastrowid
            
            # Insere histórico de preço
            conn.execute(
                '''INSERT INTO price_history 
                   (product_id, price, original_price, discount_percentage) 
                   VALUES (?, ?, ?, ?)''',
                (product_id, product['price'], product['original_price'], 
                 product['discount_percentage'])
            )
            
            return product_id
    
    def _is_deal(self, product: Dict[str, Any], min_discount: float) -> bool:
        """Verifica se produto é uma oferta válida"""
        # Critérios para considerar oferta:
        # 1. Desconto mínimo
        if product['discount_percentage'] < min_discount:
            return False
        
        # 2. Preço máximo configurado
        max_price = self.settings.get('scraping.max_price', float('inf'))
        if product['price'] > max_price:
            return False
        
        # 3. Produto deve ter título válido
        if len(product['title'].strip()) < 5:
            return False
        
        return True
    
    def _create_deal(self, product: Dict[str, Any], product_id: int) -> Dict[str, Any]:
        """Cria registro de oferta"""
        deal_type = self._classify_deal(product)
        
        # Salva deal no banco
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                '''INSERT INTO deals 
                   (product_id, price, original_price, discount_percentage, deal_type) 
                   VALUES (?, ?, ?, ?, ?)''',
                (product_id, product['price'], product['original_price'], 
                 product['discount_percentage'], deal_type)
            )
        
        # Retorna deal com informações completas
        deal = product.copy()
        deal['product_id'] = product_id
        deal['deal_type'] = deal_type
        deal['detected_at'] = datetime.now().isoformat()
        
        return deal
    
    def _classify_deal(self, product: Dict[str, Any]) -> str:
        """Classifica tipo de oferta"""
        discount = product['discount_percentage']
        
        if discount >= 50:
            return 'super_deal'
        elif discount >= 30:
            return 'great_deal'
        elif discount >= 20:
            return 'good_deal'
        else:
            return 'small_discount'
    
    def get_recent_deals(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Retorna ofertas recentes"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                '''SELECT d.*, p.title, p.site, p.url 
                   FROM deals d 
                   JOIN products p ON d.product_id = p.id 
                   WHERE d.detected_at > datetime('now', '-{} hours')
                   AND d.is_active = 1
                   ORDER BY d.discount_percentage DESC'''.format(hours)
            )
            
            columns = [col[0] for col in cursor.description]
            deals = []
            
            for row in cursor.fetchall():
                deal = dict(zip(columns, row))
                deals.append(deal)
            
            return deals
    
    def get_price_history(self, product_url: str) -> List[Dict[str, Any]]:
        """Retorna histórico de preços de um produto"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                '''SELECT ph.* FROM price_history ph
                   JOIN products p ON ph.product_id = p.id
                   WHERE p.url = ?
                   ORDER BY ph.recorded_at DESC''',
                (product_url,)
            )
            
            columns = [col[0] for col in cursor.description]
            history = []
            
            for row in cursor.fetchall():
                entry = dict(zip(columns, row))
                history.append(entry)
            
            return history
    
    def get_filtered_deals(self, product_filter: ProductFilter) -> List[Dict[str, Any]]:
        """Retorna ofertas filtradas usando o sistema de filtros"""
        deals = self.get_recent_deals(hours=168)  # 7 dias de histórico
        return product_filter.apply(deals)
    
    def get_filtered_products(self, product_filter: ProductFilter) -> List[Dict[str, Any]]:
        """Retorna produtos filtrados"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                '''SELECT p.*, 
                   COALESCE(d.price, ph.price) as price,
                   COALESCE(d.discount_percentage, ph.discount_percentage, 0) as discount_percentage,
                   COALESCE(d.original_price, ph.original_price, COALESCE(d.price, ph.price)) as original_price,
                   CASE WHEN d.id IS NOT NULL THEN 1 ELSE 0 END as has_deal
                   FROM products p 
                   LEFT JOIN deals d ON p.id = d.product_id AND d.is_active = 1
                   LEFT JOIN (
                       SELECT product_id, price, original_price, discount_percentage,
                              ROW_NUMBER() OVER (PARTITION BY product_id ORDER BY recorded_at DESC) as rn
                       FROM price_history
                   ) ph ON p.id = ph.product_id AND ph.rn = 1
                   WHERE COALESCE(d.price, ph.price) IS NOT NULL
                   ORDER BY p.last_updated DESC'''
            )
            
            columns = [col[0] for col in cursor.description]
            products = []
            
            for row in cursor.fetchall():
                product = dict(zip(columns, row))
                products.append(product)
            
            return product_filter.apply(products)
    
    def search_products_by_keywords(self, keywords: List[str], max_price: Optional[float] = None) -> List[Dict[str, Any]]:
        """Busca produtos por palavras-chave com preço máximo opcional"""
        filter_builder = FilterBuilder()
        
        # Adiciona filtro de palavras-chave
        for keyword in keywords:
            filter_builder.contains_text(keyword.lower())
        
        if max_price is not None:
            filter_builder.max_price(max_price)
            
        product_filter = filter_builder.build()
        return self.get_filtered_products(product_filter)
    
    def get_deals_by_site(self, site: str, min_discount: float = 20.0) -> List[Dict[str, Any]]:
        """Retorna ofertas de um site específico com desconto mínimo"""
        filter_builder = FilterBuilder()
        filter_builder.from_sites([site])
        filter_builder.min_discount(min_discount)
        
        product_filter = filter_builder.build()
        return self.get_filtered_deals(product_filter)
    
    def get_high_value_deals(self, min_value: float = 500.0, min_discount: float = 30.0) -> List[Dict[str, Any]]:
        """Retorna ofertas de alto valor com desconto significativo"""
        filter_builder = FilterBuilder()
        filter_builder.min_price(min_value)
        filter_builder.min_discount(min_discount)
        
        product_filter = filter_builder.build()
        return self.get_filtered_deals(product_filter)
    
    def get_category_deals(self, categories: List[str], hours: int = 24) -> List[Dict[str, Any]]:
        """Retorna ofertas de categorias específicas"""
        deals = self.get_recent_deals(hours=hours)
        category_filter = PresetFilters.by_category(categories)
        return category_filter.apply(deals)