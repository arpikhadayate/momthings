import sqlite3
import json
from datetime import datetime, timedelta
from config import get_config

config = get_config()

class CacheManager:
    """Manage local caching with 24-hour TTL"""
    
    def __init__(self, db_path='portfolio.db'):
        self.db_path = db_path
        self.ttl = config.CACHE_TTL
        self._init_cache_table()
    
    def _init_cache_table(self):
        """Initialize cache table in database"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS cache 
                     (id INTEGER PRIMARY KEY, 
                      key TEXT UNIQUE, 
                      value TEXT, 
                      cached_at TIMESTAMP)''')
        conn.commit()
        conn.close()
    
    def get(self, key):
        """Retrieve cached value if not expired"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            c.execute('SELECT value, cached_at FROM cache WHERE key = ?', (key,))
            row = c.fetchone()
            conn.close()
            
            if row:
                value, cached_at = row
                cached_time = datetime.fromisoformat(cached_at)
                
                # Check if cache is still valid (within TTL)
                if datetime.now() - cached_time < timedelta(seconds=self.ttl):
                    return json.loads(value)
            
            return None
        except Exception as e:
            print(f"Cache read error: {e}")
            return None
    
    def set(self, key, value):
        """Store value in cache with current timestamp"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            c.execute('INSERT OR REPLACE INTO cache (key, value, cached_at) VALUES (?, ?, ?)',
                      (key, json.dumps(value), datetime.now().isoformat()))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Cache write error: {e}")
    
    def clear_expired(self):
        """Remove expired cache entries"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            cutoff_time = (datetime.now() - timedelta(seconds=self.ttl)).isoformat()
            c.execute('DELETE FROM cache WHERE cached_at < ?', (cutoff_time,))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Cache cleanup error: {e}")

# Initialize cache manager
cache_manager = CacheManager()
