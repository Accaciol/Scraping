import sqlite3

conn = sqlite3.connect('data/deals.db')

print('Colunas da tabela products:')
cursor = conn.execute('PRAGMA table_info(products)')
for row in cursor.fetchall():
    print(f'  {row[1]} ({row[2]})')

print('\nColunas da tabela deals:')
cursor = conn.execute('PRAGMA table_info(deals)')
for row in cursor.fetchall():
    print(f'  {row[1]} ({row[2]})')

print('\nColunas da tabela price_history:')
cursor = conn.execute('PRAGMA table_info(price_history)')
for row in cursor.fetchall():
    print(f'  {row[1]} ({row[2]})')

conn.close()