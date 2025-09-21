import sqlite3

conn = sqlite3.connect('data/deals.db')
cursor = conn.cursor()

cursor.execute('SELECT title, url FROM products WHERE site = "Amazon" LIMIT 5')
results = cursor.fetchall()

print('URLs da Amazon no banco:')
for row in results:
    print(f'{row[0][:50]}... -> {row[1]}')

conn.close()