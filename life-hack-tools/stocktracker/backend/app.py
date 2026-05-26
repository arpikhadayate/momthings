import os
import sqlite3
import json
from flask import Flask, jsonify, request
from flask_cors import CORS
from dotenv import load_dotenv
from datetime import datetime, timedelta
import requests


# Load environment variables
load_dotenv()

# Create Flask app
app = Flask(__name__)
CORS(app, origins="*")

# Configuration
FMP_API_KEY = os.getenv('FMP_API_KEY', '')
CACHE_TTL = int(os.getenv('CACHE_TTL', 86400))  # 24 hours default
DATABASE_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'portfolio.db')
FLASK_ENV = os.getenv('FLASK_ENV', 'development')

# Ensure data directory exists
os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)


def get_db_connection():
    """Get database connection"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize database with tables"""
    conn = get_db_connection()
    c = conn.cursor()
    
    # Users table
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    
    # Stocks table
    c.execute('''CREATE TABLE IF NOT EXISTS stocks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        symbol TEXT NOT NULL,
        company_name TEXT,
        date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id),
        UNIQUE(user_id, symbol)
    )''')
    
    # Event types table
    c.execute('''CREATE TABLE IF NOT EXISTS event_types (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        description TEXT
    )''')
    
    # Events table
    c.execute('''CREATE TABLE IF NOT EXISTS events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        stock_id INTEGER NOT NULL,
        event_type_id INTEGER NOT NULL,
        date TEXT NOT NULL,
        details TEXT,
        cached_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(stock_id) REFERENCES stocks(id),
        FOREIGN KEY(event_type_id) REFERENCES event_types(id)
    )''')
    
    # Insert default event types if they don't exist
    c.execute('INSERT OR IGNORE INTO event_types (name, description) VALUES (?, ?)',
              ('ex-dividend', 'Ex-dividend date'))
    c.execute('INSERT OR IGNORE INTO event_types (name, description) VALUES (?, ?)',
              ('earnings', 'Earnings announcement'))
    
    conn.commit()
    conn.close()
    print("✅ Database initialized successfully!")

def fetch_stock_events(stock_id, symbol):
    """Fetch ex-dividend dates and earnings dates from FMP API for next 60 days"""
    conn = sqlite3.connect(DATABASE_PATH)
    c = conn.cursor()
    
    # Ensure event types exist
    c.execute('INSERT OR IGNORE INTO event_types (name) VALUES (?)', ('ex-dividend',))
    c.execute('INSERT OR IGNORE INTO event_types (name) VALUES (?)', ('earnings',))
    conn.commit()
    
    # Get event type IDs
    c.execute('SELECT id FROM event_types WHERE name = ?', ('ex-dividend',))
    ex_div_type_id = c.fetchone()[0]
    
    c.execute('SELECT id FROM event_types WHERE name = ?', ('earnings',))
    earnings_type_id = c.fetchone()[0]
    
    # Check if we have recent events for the next 60 days
    today = datetime.now().date()
    future_date = today + timedelta(days=60)
    
    c.execute('''SELECT COUNT(*) FROM events 
                 WHERE stock_id = ? AND date >= ? AND date <= ? AND cached_at >= ?''',
              (stock_id, today.isoformat(), future_date.isoformat(), 
               (datetime.now() - timedelta(hours=24)).isoformat()))
    
    recent_events_count = c.fetchone()[0]
    
    # If we have recent events covering next 60 days, skip API call
    if recent_events_count > 0:
        print(f"Recent events found for {symbol}. Skipping FMP API call.")
        conn.close()
        return
    
    # Fetch ex-dividend dates
    try:
        url = f"https://financialmodelingprep.com/api/v3/historical-price-full/dividend/{symbol}"
        params = {'apikey': os.getenv('FMP_API_KEY')}

        # Debugging - Prepare request without sending it.
        req = requests.Request("GET", url, params=params)
        prepared_req = req.prepare()
        print(f"FMP Request: {prepared_req.url}")



        response = requests.get(url, params=params)

        print(f"FMP Response: {response}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"FMP Response: {data}")
            if 'historical' in data:
                for dividend in data['historical']:
                    dividend_date = datetime.strptime(dividend['date'], '%Y-%m-%d').date()
                    
                    # Only store events within next 60 days
                    if today <= dividend_date <= future_date:
                        c.execute('''INSERT OR IGNORE INTO events 
                                   (stock_id, event_type_id, date, details, cached_at) 
                                   VALUES (?, ?, ?, ?, ?)''',
                                  (stock_id, ex_div_type_id, dividend['date'], 
                                   f"Dividend: ${dividend['dividend']}", 
                                   datetime.now().isoformat()))
        conn.commit()
    except Exception as e:
        print(f"Error fetching ex-dividend dates for {symbol}: {e}")
    
    # Fetch earnings dates
    try:
        url = f"https://financialmodelingprep.com/api/v3/earnings-dates"
        params = {'apikey': os.getenv('FMP_API_KEY'), 'symbol': symbol}
        response = requests.get(url, params=params)
        
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, list):
                for earnings in data:
                    if earnings['symbol'] == symbol:
                        try:
                            earnings_date = datetime.strptime(earnings['date'], '%Y-%m-%d').date()
                            
                            # Only store events within next 60 days
                            if today <= earnings_date <= future_date:
                                c.execute('''INSERT OR IGNORE INTO events 
                                           (stock_id, event_type_id, date, details, cached_at) 
                                           VALUES (?, ?, ?, ?, ?)''',
                                          (stock_id, earnings_type_id, earnings['date'], 
                                           f"EPS: {earnings.get('eps', 'N/A')}", 
                                           datetime.now().isoformat()))
                        except ValueError:
                            continue
        conn.commit()
    except Exception as e:
        print(f"Error fetching earnings dates for {symbol}: {e}")
    
    conn.close()
    print(f"✅ Events fetched for {symbol} (next 60 days)")


# ==================== USERS ENDPOINTS ====================

@app.route('/api/users', methods=['GET'])
def get_users():
    """Get all users"""
    try:
        conn = get_db_connection()
        c = conn.cursor()
        c.execute('SELECT * FROM users ORDER BY name')
        users = c.fetchall()
        conn.close()
        return jsonify([dict(u) for u in users])
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/users', methods=['POST'])
def create_user():
    """Create a new user"""
    try:
        data = request.json
        if not data.get('name'):
            return jsonify({'error': 'Name is required'}), 400
        
        conn = get_db_connection()
        c = conn.cursor()
        c.execute('INSERT INTO users (name, email) VALUES (?, ?)',
                  (data['name'], data.get('email', '')))
        conn.commit()
        user_id = c.lastrowid
        conn.close()
        
        return jsonify({'id': user_id, 'name': data['name']}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ==================== STOCKS ENDPOINTS ====================

@app.route('/api/stocks', methods=['GET'])
def get_stocks():
    """Get stocks for a user"""
    try:
        user_id = request.args.get('user_id')
        if not user_id:
            return jsonify({'error': 'user_id is required'}), 400
        
        conn = get_db_connection()
        c = conn.cursor()
        c.execute('''SELECT * FROM stocks WHERE user_id = ? ORDER BY symbol''', (user_id,))
        stocks = c.fetchall()
        conn.close()
        
        return jsonify([dict(s) for s in stocks])
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/stocks', methods=['POST'])
def manage_stocks():
    if request.method == 'POST':
        data = request.json
        user_id = data['user_id']
        symbol = data['symbol'].upper()
        
        conn = sqlite3.connect(DATABASE_PATH)
        c = conn.cursor()
        
        # Check if stock already exists for this user
        c.execute('SELECT id FROM stocks WHERE user_id = ? AND symbol = ?', 
                  (user_id, symbol))
        existing = c.fetchone()
        
        if existing:
            conn.close()
            return {'error': f'Stock {symbol} already added for this user'}, 400
        
        # Add stock
        c.execute('INSERT INTO stocks (user_id, symbol, company_name, date_added) VALUES (?, ?, ?, ?)',
                  (user_id, symbol, symbol, datetime.now().isoformat()))
        conn.commit()
        
        stock_id = c.lastrowid
        
        # Fetch events from FMP API
        try:
            fetch_stock_events(stock_id, symbol)
        except Exception as e:
            print(f"Error fetching events for {symbol}: {e}")
        
        conn.close()
        return {'status': 'added', 'stock_id': stock_id}, 201


@app.route('/api/stocks/<int:stock_id>', methods=['DELETE'])
def remove_stock(stock_id):
    """Remove a stock from portfolio"""
    try:
        conn = get_db_connection()
        c = conn.cursor()
        
        # Delete associated events first
        c.execute('DELETE FROM events WHERE stock_id = ?', (stock_id,))
        c.execute('DELETE FROM stocks WHERE id = ?', (stock_id,))
        
        conn.commit()
        conn.close()
        
        return jsonify({'status': 'deleted'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ==================== EVENTS ENDPOINTS ====================

@app.route('/api/events', methods=['GET'])
def get_events():
    """Get events for a user"""
    try:
        user_id = request.args.get('user_id')
        event_type = request.args.get('event_type', '')
        
        if not user_id:
            return jsonify({'error': 'user_id is required'}), 400
        
        conn = get_db_connection()
        c = conn.cursor()
        
        query = '''SELECT e.*, s.symbol, et.name as event_type_name
                   FROM events e
                   JOIN stocks s ON e.stock_id = s.id
                   JOIN event_types et ON e.event_type_id = et.id
                   WHERE s.user_id = ?'''
        
        params = [user_id]
        
        if event_type:
            query += ' AND et.name = ?'
            params.append(event_type)
        
        query += ' ORDER BY e.date ASC'
        c.execute(query, params)
        events = c.fetchall()
        conn.close()
        
        return jsonify([dict(e) for e in events])
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/events', methods=['POST'])
def add_event():
    """Add an event for a stock"""
    try:
        data = request.json
        required = ['stock_id', 'event_type_id', 'date']
        if not all(k in data for k in required):
            return jsonify({'error': f'Required fields: {required}'}), 400
        
        conn = get_db_connection()
        c = conn.cursor()
        c.execute('''INSERT INTO events (stock_id, event_type_id, date, details)
                     VALUES (?, ?, ?, ?)''',
                  (data['stock_id'], data['event_type_id'], data['date'], 
                   data.get('details', '')))
        conn.commit()
        event_id = c.lastrowid
        conn.close()
        
        return jsonify({'id': event_id}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/daily-summary', methods=['GET'])
def get_daily_summary():
    """Get today's events for a user"""
    try:
        user_id = request.args.get('user_id')
        if not user_id:
            return jsonify({'error': 'user_id is required'}), 400
        
        today = datetime.now().strftime('%Y-%m-%d')
        
        conn = get_db_connection()
        c = conn.cursor()
        c.execute('''SELECT e.*, s.symbol, et.name as event_type_name
                     FROM events e
                     JOIN stocks s ON e.stock_id = s.id
                     JOIN event_types et ON e.event_type_id = et.id
                     WHERE s.user_id = ? AND date(e.date) = ?
                     ORDER BY e.date ASC''', (user_id, today))
        events = c.fetchall()
        conn.close()
        
        return jsonify([dict(e) for e in events])
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/calendar', methods=['GET'])
def get_calendar():
    """Get calendar view of upcoming events"""
    try:
        user_id = request.args.get('user_id')
        event_type = request.args.get('event_type', '')
        
        if not user_id:
            return jsonify({'error': 'user_id is required'}), 400
        
        conn = get_db_connection()
        c = conn.cursor()
        
        query = '''SELECT e.*, s.symbol, et.name as event_type_name
                   FROM events e
                   JOIN stocks s ON e.stock_id = s.id
                   JOIN event_types et ON e.event_type_id = et.id
                   WHERE s.user_id = ? AND e.date >= date('now')'''
        
        params = [user_id]
        
        if event_type:
            query += ' AND et.name = ?'
            params.append(event_type)
        
        query += ' ORDER BY e.date ASC'
        c.execute(query, params)
        events = c.fetchall()
        conn.close()
        
        return jsonify([dict(e) for e in events])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stocks/sync-events', methods=['POST'])
def sync_events():
    """Sync events for all stocks of a user"""
    data = request.json
    user_id = data.get('user_id')
    
    if not user_id:
        return {'error': 'user_id required'}, 400
    
    conn = sqlite3.connect(DATABASE_PATH)
    c = conn.cursor()
    
    # Get all stocks for this user
    c.execute('SELECT id, symbol FROM stocks WHERE user_id = ?', (user_id,))
    stocks = c.fetchall()
    conn.close()
    
    if not stocks:
        return {'message': 'No stocks to sync', 'count': 0}, 200
    
    synced_count = 0
    for stock_id, symbol in stocks:
        try:
            fetch_stock_events(stock_id, symbol)
            synced_count += 1
        except Exception as e:
            print(f"Error syncing {symbol}: {e}")
    
    return {
        'message': f'Synced {synced_count}/{len(stocks)} stocks',
        'count': synced_count
    }, 200

# ==================== FAMILY VIEW ====================

@app.route('/api/family-stocks', methods=['GET'])
def get_family_stocks():
    """Get all stocks for all family members (union)"""
    try:
        conn = get_db_connection()
        c = conn.cursor()
        c.execute('''SELECT DISTINCT s.symbol, s.company_name, COUNT(DISTINCT s.user_id) as user_count
                     FROM stocks s
                     GROUP BY s.symbol, s.company_name
                     ORDER BY s.symbol''')
        stocks = c.fetchall()
        conn.close()
        
        return jsonify([dict(s) for s in stocks])
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/family-calendar', methods=['GET'])
def get_family_calendar():
    """Get calendar view for all family members"""
    try:
        event_type = request.args.get('event_type', '')
        
        conn = get_db_connection()
        c = conn.cursor()
        
        query = '''SELECT e.*, s.symbol, et.name as event_type_name, 
                          GROUP_CONCAT(DISTINCT u.name) as users
                   FROM events e
                   JOIN stocks s ON e.stock_id = s.id
                   JOIN event_types et ON e.event_type_id = et.id
                   JOIN users u ON s.user_id = u.id
                   WHERE e.date >= date('now')'''
        
        params = []
        
        if event_type:
            query += ' AND et.name = ?'
            params.append(event_type)
        
        query += ' GROUP BY e.id ORDER BY e.date ASC'
        c.execute(query, params)
        events = c.fetchall()
        conn.close()
        
        return jsonify([dict(e) for e in events])
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500


# ==================== HEALTH CHECK ====================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'environment': FLASK_ENV,
        'timestamp': datetime.now().isoformat()
    }), 200


# ==================== MAIN ====================

if __name__ == '__main__':
    # Initialize database on startup
    init_db()
    
    # Determine debug mode based on environment
    debug_mode = FLASK_ENV == 'development'
    port = int(os.getenv('PORT', 5001))
    
    print(f"🚀 Starting Stock Tracker API")
    print(f"📊 Environment: {FLASK_ENV}")
    print(f"🔧 Debug: {debug_mode}")
    print(f"📍 Running on http://localhost:{port}")
    
    app.run(debug=debug_mode, port=port, host='0.0.0.0')
