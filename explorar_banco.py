"""
Explorador do banco de dados SQLite
"""

import sqlite3
import pandas as pd
from datetime import datetime

def explorar_banco():
    """Explora todos os dados do banco"""
    db_path = "data/deals.db"
    
    try:
        with sqlite3.connect(db_path) as conn:
            print("=" * 60)
            print("🗄️  EXPLORADOR DO BANCO DE DADOS")
            print("=" * 60)
            
            # 1. Estrutura das tabelas
            print("\n📋 ESTRUTURA DAS TABELAS:")
            cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()
            
            for table in tables:
                table_name = table[0]
                print(f"\n🔸 {table_name.upper()}")
                cursor = conn.execute(f"PRAGMA table_info({table_name})")
                columns = cursor.fetchall()
                for col in columns:
                    print(f"   • {col[1]} ({col[2]})")
            
            # 2. Contadores
            print(f"\n📊 ESTATÍSTICAS:")
            cursor = conn.execute("SELECT COUNT(*) FROM products")
            total_produtos = cursor.fetchone()[0]
            print(f"   📦 Produtos: {total_produtos}")
            
            cursor = conn.execute("SELECT COUNT(*) FROM deals")
            total_ofertas = cursor.fetchone()[0]
            print(f"   🏷️ Ofertas: {total_ofertas}")
            
            cursor = conn.execute("SELECT COUNT(*) FROM price_history")
            total_historico = cursor.fetchone()[0]
            print(f"   📈 Histórico: {total_historico}")
            
            # 3. Ofertas detalhadas
            if total_ofertas > 0:
                print(f"\n🔥 OFERTAS ENCONTRADAS:")
                cursor = conn.execute("""
                    SELECT d.price, d.original_price, d.discount_percentage, 
                           d.deal_type, d.detected_at, p.title, p.site, p.url
                    FROM deals d 
                    JOIN products p ON d.product_id = p.id 
                    ORDER BY d.discount_percentage DESC
                """)
                
                for i, row in enumerate(cursor.fetchall(), 1):
                    price, orig_price, discount, deal_type, detected_at, title, site, url = row
                    print(f"\n   {i}. {title[:60]}...")
                    print(f"      💰 Preço: R$ {price:.2f} (era R$ {orig_price:.2f})")
                    print(f"      📊 Desconto: {discount:.1f}% ({deal_type})")
                    print(f"      🛒 Site: {site}")
                    print(f"      📅 Detectado: {detected_at}")
                    print(f"      🔗 URL: {url[:80]}...")
            
            # 4. Produtos mais caros
            print(f"\n💎 TOP 5 PRODUTOS MAIS CAROS:")
            cursor = conn.execute("""
                SELECT p.title, p.site, ph.price, ph.recorded_at
                FROM price_history ph
                JOIN products p ON ph.product_id = p.id
                ORDER BY ph.price DESC
                LIMIT 5
            """)
            
            for i, row in enumerate(cursor.fetchall(), 1):
                title, site, price, recorded_at = row
                print(f"   {i}. {title[:50]}... - R$ {price:.2f} ({site})")
            
            # 5. Produtos mais baratos
            print(f"\n🏷️ TOP 5 PRODUTOS MAIS BARATOS:")
            cursor = conn.execute("""
                SELECT p.title, p.site, ph.price, ph.recorded_at
                FROM price_history ph
                JOIN products p ON ph.product_id = p.id
                WHERE ph.price > 0
                ORDER BY ph.price ASC
                LIMIT 5
            """)
            
            for i, row in enumerate(cursor.fetchall(), 1):
                title, site, price, recorded_at = row
                print(f"   {i}. {title[:50]}... - R$ {price:.2f} ({site})")
            
            # 6. Resumo por site
            print(f"\n🌐 PRODUTOS POR SITE:")
            cursor = conn.execute("""
                SELECT site, COUNT(*) as total
                FROM products
                GROUP BY site
                ORDER BY total DESC
            """)
            
            for site, total in cursor.fetchall():
                print(f"   • {site}: {total} produtos")
            
            print(f"\n{'=' * 60}")
            
    except Exception as e:
        print(f"❌ Erro: {e}")

def exportar_csv():
    """Exporta dados para CSV"""
    db_path = "data/deals.db"
    
    try:
        with sqlite3.connect(db_path) as conn:
            # Exporta ofertas
            df_deals = pd.read_sql_query("""
                SELECT d.*, p.title, p.site, p.url
                FROM deals d 
                JOIN products p ON d.product_id = p.id
            """, conn)
            
            if not df_deals.empty:
                df_deals.to_csv('data/ofertas.csv', index=False, encoding='utf-8')
                print("📄 Ofertas exportadas para: data/ofertas.csv")
            
            # Exporta produtos
            df_products = pd.read_sql_query("SELECT * FROM products", conn)
            if not df_products.empty:
                df_products.to_csv('data/produtos.csv', index=False, encoding='utf-8')
                print("📄 Produtos exportados para: data/produtos.csv")
                
    except Exception as e:
        print(f"❌ Erro na exportação: {e}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--csv":
        exportar_csv()
    else:
        explorar_banco()
        print("\n💡 Para exportar para CSV: python explorar_banco.py --csv")