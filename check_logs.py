import psycopg2
from src.core.config import Config

config = Config()
try:
    conn = psycopg2.connect(config.POSTGRES_URL)
    cur = conn.cursor()
    cur.execute("SELECT * FROM system_logs ORDER BY id DESC LIMIT 5")
    rows = cur.fetchall()
    print("Recent Logs:")
    for row in rows:
        print(row)
except Exception as e:
    print(e)
