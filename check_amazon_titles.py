import sqlite3

conn = sqlite3.connect('data/deals.db')
cursor = conn.cursor()

# Produtos Amazon mais recentes
cursor.execute('''
    SELECT p.title, p.site, ph.price, p.last_updated 
    FROM products p
    LEFT JOIN price_history ph ON p.id = ph.product_id
    WHERE p.site = "Amazon" 
    ORDER BY p.last_updated DESC 
    LIMIT 20
''')

results = cursor.fetchall()

print('📊 Produtos Amazon mais recentes:')
print('title | site | price | last_updated')
print('-' * 80)

for row in results:
    title = row[0][:50] + "..." if len(row[0]) > 50 else row[0]
    print(f'{title} | {row[1]} | {row[2]} | {row[3]}')

# Vamos também contar produtos
cursor.execute('SELECT COUNT(*) FROM products WHERE site = "Amazon"')
amazon_count = cursor.fetchone()[0]

cursor.execute('SELECT COUNT(*) FROM products WHERE site = "Amazon" AND title LIKE "Sem título%"')
sem_titulo_count = cursor.fetchone()[0]

print(f'\n📊 Estatísticas Amazon:')
print(f'Total de produtos Amazon: {amazon_count}')
print(f'Produtos "Sem título": {sem_titulo_count}')
print(f'Produtos com títulos corretos: {amazon_count - sem_titulo_count}')

conn.close()