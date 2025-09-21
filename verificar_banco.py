"""
Script para verificar os dados no banco
"""

import sqlite3
import json

def verificar_banco():
    """Verifica os dados salvos no banco"""
    db_path = "data/deals.db"
    
    try:
        with sqlite3.connect(db_path) as conn:
            # Produtos
            cursor = conn.execute("SELECT COUNT(*) FROM products")
            total_produtos = cursor.fetchone()[0]
            print(f"📦 Total de produtos: {total_produtos}")
            
            # Ofertas
            cursor = conn.execute("SELECT COUNT(*) FROM deals")
            total_ofertas = cursor.fetchone()[0]
            print(f"🏷️ Total de ofertas: {total_ofertas}")
            
            # Mostra algumas ofertas
            if total_ofertas > 0:
                cursor = conn.execute("""
                    SELECT d.*, p.title, p.site, p.url 
                    FROM deals d 
                    JOIN products p ON d.product_id = p.id 
                    ORDER BY d.discount_percentage DESC
                    LIMIT 5
                """)
                
                print("\n🔥 Ofertas encontradas:")
                for row in cursor.fetchall():
                    deal_id, product_id, price, original_price, discount, deal_type, detected_at, is_active, title, site, url = row
                    print(f"   • {title[:50]}...")
                    print(f"     💰 R$ {price} (era R$ {original_price}) - {discount:.0f}% OFF")
                    print(f"     🛒 {site}")
                    print(f"     🔗 {url[:80]}...")
                    print()
            
            # Mostra alguns produtos sem oferta
            cursor = conn.execute("""
                SELECT title, site FROM products 
                WHERE id NOT IN (SELECT product_id FROM deals)
                LIMIT 3
            """)
            
            produtos_sem_oferta = cursor.fetchall()
            if produtos_sem_oferta:
                print("📋 Alguns produtos sem oferta:")
                for title, site in produtos_sem_oferta:
                    print(f"   • {title[:50]}... ({site})")
            
    except Exception as e:
        print(f"❌ Erro: {e}")

if __name__ == "__main__":
    verificar_banco()