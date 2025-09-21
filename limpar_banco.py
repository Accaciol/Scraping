"""
Script para limpar a base de dados
"""

import sqlite3
import os

def limpar_banco():
    """Limpa todas as tabelas do banco de dados"""
    db_path = "data/deals.db"
    
    if not os.path.exists(db_path):
        print("Banco de dados não existe ainda.")
        return
    
    try:
        with sqlite3.connect(db_path) as conn:
            # Limpa todas as tabelas
            conn.execute("DELETE FROM deals")
            conn.execute("DELETE FROM price_history")
            conn.execute("DELETE FROM products")
            
            # Reset dos IDs auto incrementais
            conn.execute("DELETE FROM sqlite_sequence WHERE name='deals'")
            conn.execute("DELETE FROM sqlite_sequence WHERE name='price_history'")
            conn.execute("DELETE FROM sqlite_sequence WHERE name='products'")
            
            conn.commit()
            print("✅ Base de dados limpa com sucesso!")
            
            # Mostra estatísticas
            cursor = conn.execute("SELECT COUNT(*) FROM products")
            produtos = cursor.fetchone()[0]
            
            cursor = conn.execute("SELECT COUNT(*) FROM deals")
            ofertas = cursor.fetchone()[0]
            
            print(f"📊 Produtos: {produtos}")
            print(f"🏷️ Ofertas: {ofertas}")
            
    except Exception as e:
        print(f"❌ Erro ao limpar banco: {e}")

if __name__ == "__main__":
    limpar_banco()