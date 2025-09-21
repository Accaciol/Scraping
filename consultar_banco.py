"""
Console SQL para o banco de dados
"""

import sqlite3
import sys

def console_sql():
    """Console interativo para consultas SQL"""
    db_path = "data/deals.db"
    
    print("🗄️  CONSOLE SQL - Deal Finder Database")
    print("=" * 50)
    print("💡 Comandos úteis:")
    print("   • .tables - Lista todas as tabelas")
    print("   • .schema - Mostra estrutura das tabelas")
    print("   • .quit - Sair")
    print("   • SELECT * FROM products LIMIT 5;")
    print("   • SELECT * FROM deals;")
    print("=" * 50)
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        while True:
            try:
                query = input("\nSQL> ").strip()
                
                if query.lower() in ['.quit', 'exit', 'quit']:
                    break
                elif query == '.tables':
                    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
                    tables = cursor.fetchall()
                    print("Tabelas:")
                    for table in tables:
                        print(f"  • {table[0]}")
                elif query == '.schema':
                    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
                    tables = cursor.fetchall()
                    for table in tables:
                        table_name = table[0]
                        print(f"\n📋 {table_name.upper()}:")
                        cursor.execute(f"PRAGMA table_info({table_name})")
                        columns = cursor.fetchall()
                        for col in columns:
                            print(f"   {col[1]} {col[2]}")
                elif query:
                    cursor.execute(query)
                    
                    if query.upper().startswith('SELECT'):
                        results = cursor.fetchall()
                        if results:
                            # Mostra cabeçalhos
                            columns = [desc[0] for desc in cursor.description]
                            print("\n" + " | ".join(columns))
                            print("-" * (len(" | ".join(columns))))
                            
                            # Mostra dados (limite de 20 linhas)
                            for i, row in enumerate(results[:20]):
                                row_str = " | ".join(str(cell)[:30] for cell in row)
                                print(row_str)
                            
                            if len(results) > 20:
                                print(f"... e mais {len(results) - 20} linhas")
                            
                            print(f"\n✅ {len(results)} linha(s) encontrada(s)")
                        else:
                            print("❌ Nenhum resultado encontrado")
                    else:
                        conn.commit()
                        print("✅ Comando executado com sucesso")
                        
            except sqlite3.Error as e:
                print(f"❌ Erro SQL: {e}")
            except KeyboardInterrupt:
                break
            except EOFError:
                break
                
    except Exception as e:
        print(f"❌ Erro: {e}")
    finally:
        conn.close()
        print("\n👋 Console SQL finalizado")

def consultas_rapidas():
    """Consultas pré-definidas úteis"""
    queries = {
        "1": ("Todos os produtos", "SELECT title, site, price FROM products p JOIN price_history ph ON p.id = ph.product_id ORDER BY ph.price DESC LIMIT 10"),
        "2": ("Ofertas ativas", "SELECT d.discount_percentage, p.title, d.price, d.original_price FROM deals d JOIN products p ON d.product_id = p.id WHERE d.is_active = 1"),
        "3": ("Produtos por site", "SELECT site, COUNT(*) as total FROM products GROUP BY site"),
        "4": ("Histórico de preços", "SELECT p.title, ph.price, ph.recorded_at FROM price_history ph JOIN products p ON ph.product_id = p.id ORDER BY ph.recorded_at DESC LIMIT 10"),
        "5": ("Produtos mais baratos", "SELECT p.title, ph.price, p.site FROM products p JOIN price_history ph ON p.id = ph.product_id WHERE ph.price > 0 ORDER BY ph.price ASC LIMIT 10")
    }
    
    print("🚀 CONSULTAS RÁPIDAS")
    print("=" * 30)
    
    for key, (name, query) in queries.items():
        print(f"{key}. {name}")
    
    print("0. Console SQL personalizado")
    print("=" * 30)
    
    choice = input("\nEscolha (1-5 ou 0): ").strip()
    
    if choice == "0":
        console_sql()
    elif choice in queries:
        name, query = queries[choice]
        print(f"\n📊 {name}")
        print("-" * 30)
        
        try:
            conn = sqlite3.connect("data/deals.db")
            cursor = conn.cursor()
            cursor.execute(query)
            results = cursor.fetchall()
            
            if results:
                columns = [desc[0] for desc in cursor.description]
                print(" | ".join(columns))
                print("-" * 60)
                
                for row in results:
                    row_str = " | ".join(str(cell)[:25] for cell in row)
                    print(row_str)
                    
                print(f"\n✅ {len(results)} resultado(s)")
            else:
                print("❌ Nenhum resultado")
                
            conn.close()
            
        except Exception as e:
            print(f"❌ Erro: {e}")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--console":
        console_sql()
    else:
        consultas_rapidas()