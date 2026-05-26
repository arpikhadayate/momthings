// Main app logic for Stock Tracker
let currentUser = null;

/**
 * Initialize app on page load
 */
document.addEventListener('DOMContentLoaded', async () => {
    // Check backend health
    const healthy = await api.healthCheck();
    if (!healthy) {
        alert('Backend server is not running. Please start the Flask server.');
    }
    
    await loadUsers();
});

function toggleView() {
    isFamilyView = !isFamilyView;
    loadDashboard();
}

function toggleMenu() {
    const menu = document.getElementById('menu');
    menu.classList.toggle('active');
}



/**
 * Clear all dashboard data
 */
function clearDashboard() {
    document.getElementById('dailySummary').querySelector('tbody').innerHTML = '';
    document.getElementById('calendar').querySelector('tbody').innerHTML = '';
    document.getElementById('stocksList').querySelector('tbody').innerHTML = '';
}

/**
 * Load all dashboard data
 */
async function loadDashboard() {
    if (!currentUser) return;
    
    await Promise.all([
        loadDailySummary(),
        loadCalendar(),
        loadStocks()
    ]);
}

/**
 * Load and display today's events summary
 */
async function loadDailySummary() {
    try {
        const events = await api.getDailySummary(currentUser);
        const tbody = document.getElementById('dailySummary').querySelector('tbody');
        const noData = document.getElementById('noDaily');
        
        tbody.innerHTML = '';
        
        if (events.length === 0) {
            noData.style.display = 'block';
        } else {
            noData.style.display = 'none';
            events.forEach(e => {
                const row = tbody.insertRow();
                row.innerHTML = `
                    <td>${e.symbol}</td>
                    <td>${e.type}</td>
                    <td>${e.details || '-'}</td>
                `;
            });
        }
    } catch (err) {
        console.error('Error loading daily summary:', err);
    }
}

/**
 * Load and display calendar view
 */
async function loadCalendar() {
    try {
        const eventFilter = document.getElementById('eventFilter').value;
        const events = await api.getCalendar(currentUser, eventFilter || null);
        const tbody = document.getElementById('calendar').querySelector('tbody');
        const noData = document.getElementById('noCalendar');
        
        tbody.innerHTML = '';
        
        if (events.length === 0) {
            noData.style.display = 'block';
        } else {
            noData.style.display = 'none';
            events.forEach(e => {
                const row = tbody.insertRow();
                const date = new Date(e.date).toLocaleDateString();
                row.innerHTML = `
                    <td>${date}</td>
                    <td><strong>${e.symbol}</strong></td>
                    <td>${e.type}</td>
                    <td>${e.details || '-'}</td>
                `;
            });
        }
    } catch (err) {
        console.error('Error loading calendar:', err);
    }
}

/**
 * Filter calendar by event type
 */
async function filterCalendar() {
    await loadCalendar();
}

/**
 * Load and display tracked stocks
 */
async function loadStocks() {
    try {
        const stocks = await api.getStocks(currentUser);
        const tbody = document.getElementById('stocksList').querySelector('tbody');
        const noData = document.getElementById('noStocks');
        
        tbody.innerHTML = '';
        
        if (stocks.length === 0) {
            noData.style.display = 'block';
        } else {
            noData.style.display = 'none';
            stocks.forEach(s => {
                const row = tbody.insertRow();
                const date = new Date(s.date_added).toLocaleDateString();
                row.innerHTML = `
                    <td>${s.symbol}</td>
                    <td>${s.company_name || s.symbol}</td>
                    <td>${date}</td>
                    <td>
                        <button class="btn-remove" onclick="removeStock(${s.id})">
                            Remove
                        </button>
                    </td>
                `;
            });
        }
    } catch (err) {
        console.error('Error loading stocks:', err);
    }
}

/**
 * Add a new stock
 */
async function addStock() {
    const symbol = document.getElementById('stockSymbol').value.toUpperCase();
    if (!symbol) {
        alert('Please enter a stock symbol');
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/stocks`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ user_id: currentUser, symbol, company_name: symbol })
        });

        if (response.status === 400) {
            const error = await response.json();
            alert(error.error);
            return;
        }

        if (!response.ok) {
            throw new Error('Failed to add stock');
        }

        const result = await response.json();
        alert('Stock added! Fetching event data...');
        document.getElementById('stockSymbol').value = '';
        await loadStocks();
        await loadCalendar();
    } catch (err) {
        alert('Failed to add stock: ' + err.message);
    }
}

/**
 * Remove a stock
 */
async function removeStock(stockId) {
    if (confirm('Are you sure you want to remove this stock?')) {
        try {
            await api.removeStock(stockId);
            await loadStocks();
        } catch (err) {
            alert('Failed to remove stock: ' + err.message);
        }
    }
}

/**
 * 
 * Sync all events for all stocks for the current user
 */
async function syncAllEvents() {
    if (!confirm('This will fetch events for all your stocks. Continue?')) {
        return;
    }

    const syncBtn = event.target;
    syncBtn.disabled = true;
    syncBtn.textContent = '⏳ Syncing...';

    try {
        const response = await fetch(`${API_URL}/stocks/sync-events`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ user_id: currentUser })
        });

        const result = await response.json();
        alert(`✅ Sync complete!\n${result.message}`);
        
        await loadCalendar();
        await loadDailySummary();
    } catch (err) {
        alert('❌ Sync failed: ' + err.message);
    } finally {
        syncBtn.disabled = false;
        syncBtn.textContent = '🔄 Sync Events';
    }
}

// Cookie management
function setCookie(name, value, days = 365) {
    const date = new Date();
    date.setTime(date.getTime() + (days * 24 * 60 * 60 * 1000));
    const expires = "expires=" + date.toUTCString();
    document.cookie = name + "=" + value + ";" + expires + ";path=/";
}

function getCookie(name) {
    const nameEQ = name + "=";
    const cookies = document.cookie.split(';');
    for(let i = 0; i < cookies.length; i++) {
        let cookie = cookies[i].trim();
        if (cookie.indexOf(nameEQ) === 0) return cookie.substring(nameEQ.length);
    }
    return null;
}

async function loadUsers() {
    console.log('Loading users...');
    try {
        const res = await fetch(`${API_URL}/users`);
        const users = await res.json();
        const select = document.getElementById('userSelect');
        select.innerHTML = '<option value="">Select User</option>';
        
        users.forEach(user => {
            const option = document.createElement('option');
            option.value = user["id"]; 
            option.textContent = user["name"]; 
            select.appendChild(option);
        });

        // Set default user from cookie
        const defaultUser = getCookie('defaultUser');
        if (defaultUser) {
            select.value = defaultUser;
            currentUser = defaultUser;
            await loadDashboard();
        }
    } catch (err) {
        console.error('Failed to load users:', err);
    }
}

async function switchUser() {
    currentUser = document.getElementById('userSelect').value;
    if (currentUser) {
        setCookie('defaultUser', currentUser); // Save to cookie
        await loadDashboard();
    }
}

// Close modal when clicking outside
window.onclick = function(event) {
    const modal = document.getElementById('addUserModal');
    if (event.target == modal) {
        modal.style.display = 'none';
    }
}
