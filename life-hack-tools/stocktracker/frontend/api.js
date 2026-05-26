// API client for Stock Tracker backend
const API_URL = 'http://localhost:5001/api';

const api = {
    /**
     * Get all users
     */
    async getUsers() {
        try {
            const res = await fetch(`${API_URL}/users`);
            if (!res.ok) throw new Error('Failed to fetch users');
            return await res.json();
        } catch (err) {
            console.error('Error fetching users:', err);
            return [];
        }
    },

    /**
     * Create a new user
     */
    async createUser(name, email = null) {
        try {
            const res = await fetch(`${API_URL}/users`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ name, email })
            });
            if (!res.ok) throw new Error('Failed to create user');
            return await res.json();
        } catch (err) {
            console.error('Error creating user:', err);
            return null;
        }
    },

    /**
     * Get stocks for a user
     */
    async getStocks(userId) {
        try {
            const res = await fetch(`${API_URL}/stocks?user_id=${userId}`);
            if (!res.ok) throw new Error('Failed to fetch stocks');
            return await res.json();
        } catch (err) {
            console.error('Error fetching stocks:', err);
            return [];
        }
    },

    /**
     * Add a stock for a user
     */
    async addStock(userId, symbol, companyName = null) {
        try {
            const res = await fetch(`${API_URL}/stocks`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    user_id: userId,
                    symbol: symbol.toUpperCase(),
                    company_name: companyName
                })
            });
            if (!res.ok) {
                const err = await res.json();
                throw new Error(err.error || 'Failed to add stock');
            }
            return await res.json();
        } catch (err) {
            console.error('Error adding stock:', err);
            throw err;
        }
    },

    /**
     * Remove a stock
     */
    async removeStock(stockId) {
        try {
            const res = await fetch(`${API_URL}/stocks?stock_id=${stockId}`, {
                method: 'DELETE'
            });
            if (!res.ok) throw new Error('Failed to remove stock');
            return await res.json();
        } catch (err) {
            console.error('Error removing stock:', err);
            return null;
        }
    },

    /**
     * Get calendar view of events
     */
    async getCalendar(userId, eventType = null) {
        try {
            let url = `${API_URL}/calendar?user_id=${userId}`;
            if (eventType) url += `&event_type=${eventType}`;
            
            const res = await fetch(url);
            if (!res.ok) throw new Error('Failed to fetch calendar');
            return await res.json();
        } catch (err) {
            console.error('Error fetching calendar:', err);
            return [];
        }
    },

    /**
     * Get daily summary
     */
    async getDailySummary(userId) {
        try {
            const res = await fetch(`${API_URL}/daily-summary?user_id=${userId}`);
            if (!res.ok) throw new Error('Failed to fetch daily summary');
            return await res.json();
        } catch (err) {
            console.error('Error fetching daily summary:', err);
            return [];
        }
    },

    /**
     * Sync events from FMP API
     */
    async syncEvents(userId) {
        try {
            const res = await fetch(`${API_URL}/sync-events`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ user_id: userId })
            });
            if (!res.ok) throw new Error('Failed to sync events');
            return await res.json();
        } catch (err) {
            console.error('Error syncing events:', err);
            return null;
        }
    },

    /**
     * Health check
     */
    async healthCheck() {
        try {
            console.log('Health check URL:', `${API_URL}/health`);
            const res = await fetch(`${API_URL}/health`);
            return res.ok;
        } catch (err) {
            console.error('Health check failed:', err);
            return false;
        }
    }
};
