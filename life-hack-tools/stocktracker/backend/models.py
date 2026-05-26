import sqlite3
from datetime import datetime

class Database:
    """SQLite database models for stock tracker"""
    
    def __init__(self, db_path='portfolio.db'):
        self.db_path = db_path
        self._init_tables()
    
    def _init_tables(self):
        """Initialize all database tables"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        # Users table
        c.execute('''CREATE TABLE IF NOT EXISTS users 
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      name TEXT NOT NULL,
                      email TEXT UNIQUE,
                      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
        
        # Stocks table
        c.execute('''CREATE TABLE IF NOT EXISTS stocks 
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      user_id INTEGER NOT NULL,
                      symbol TEXT NOT NULL,
                      company_name TEXT,
                      date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                      FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
                      UNIQUE(user_id, symbol))''')
        
        # Event types table
        c.execute('''CREATE TABLE IF NOT EXISTS event_types 
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      name TEXT UNIQUE NOT NULL)''')
        
        # Events table
        c.execute('''CREATE TABLE IF NOT EXISTS events 
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      stock_id INTEGER NOT NULL,
                      event_type_id INTEGER NOT NULL,
                      event_date TEXT NOT NULL,
                      details TEXT,
                      cached_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                      FOREIGN KEY(stock_id) REFERENCES stocks(id) ON DELETE CASCADE,
                      FOREIGN KEY(event_type_id) REFERENCES event_types(id))''')
        
        # Insert default event types
        default_types = ['ex-dividend', 'earnings', 'split', 'dividend']
        for event_type in default_types:
            c.execute('INSERT OR IGNORE INTO event_types (name) VALUES (?)', (event_type,))
        
        conn.commit()
        conn.close()
    
    def add_user(self, name, email=None):
        """Add a new user"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('INSERT INTO users (name, email) VALUES (?, ?)', (name, email))
        conn.commit()
        user_id = c.lastrowid
        conn.close()
        return user_id
    
    def get_users(self):
        """Get all users"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('SELECT id, name, email FROM users ORDER BY name')
        users = [{'id': row[0], 'name': row[1], 'email': row[2]} for row in c.fetchall()]
        conn.close()
        return users
    
    def add_stock(self, user_id, symbol, company_name=None):
        """Add stock for a user"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        try:
            c.execute('INSERT INTO stocks (user_id, symbol, company_name) VALUES (?, ?, ?)',
                      (user_id, symbol.upper(), company_name))
            conn.commit()
            stock_id = c.lastrowid
            conn.close()
            return stock_id
        except sqlite3.IntegrityError:
            conn.close()
            return None
    
    def get_stocks(self, user_id):
        """Get all stocks for a user"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('''SELECT id, symbol, company_name, date_added FROM stocks 
                     WHERE user_id = ? ORDER BY symbol''', (user_id,))
        stocks = [{'id': row[0], 'symbol': row[1], 'company_name': row[2], 'date_added': row[3]} 
                  for row in c.fetchall()]
        conn.close()
        return stocks
    
    def remove_stock(self, stock_id):
        """Remove a stock"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('DELETE FROM stocks WHERE id = ?', (stock_id,))
        conn.commit()
        conn.close()
    
    def add_event(self, stock_id, event_type_id, event_date, details=None):
        """Add an event for a stock"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('INSERT INTO events (stock_id, event_type_id, event_date, details) VALUES (?, ?, ?, ?)',
                  (stock_id, event_type_id, event_date, details))
        conn.commit()
        conn.close()
    
    def get_events(self, user_id, event_type=None, include_past=False):
        """Get upcoming events for user's stocks"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        query = '''SELECT s.symbol, et.name, e.event_date, e.details 
                   FROM events e
                   JOIN stocks s ON e.stock_id = s.id
                   JOIN event_types et ON e.event_type_id = et.id
                   WHERE s.user_id = ?'''
        
        params = [user_id]
        
        if not include_past:
            query += ' AND e.event_date >= date("now")'
        
        if event_type:
            query += ' AND et.name = ?'
            params.append(event_type)
        
        query += ' ORDER BY e.event_date'
        
        c.execute(query, params)
        events = [{'symbol': row[0], 'type': row[1], 'date': row[2], 'details': row[3]} 
                  for row in c.fetchall()]
        conn.close()
        return events
    
    def get_daily_summary(self, user_id):
        """Get today's events"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('''SELECT s.symbol, et.name, e.details 
                     FROM events e
                     JOIN stocks s ON e.stock_id = s.id
                     JOIN event_types et ON e.event_type_id = et.id
                     WHERE s.user_id = ? AND date(e.event_date) = date("now")
                     ORDER BY s.symbol''', (user_id,))
        events = [{'symbol': row[0], 'type': row[1], 'details': row[2]} 
                  for row in c.fetchall()]
        conn.close()
        return events

# Initialize database
db = Database()
