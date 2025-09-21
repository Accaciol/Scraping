"""
Sistema de monitoramento e análise de preços
"""

import sqlite3
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any
import os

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