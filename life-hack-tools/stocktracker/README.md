# 📈 Stock Investment Tracker

A web-based application to track stock market events, including ex-dividend dates and earnings announcement dates. Built with Python (Flask) backend and vanilla JavaScript frontend.

## 🎯 Features

- **Track Multiple Stocks** - Monitor up to 100 stocks per user
- **Event Management** - Track ex-dividend dates, earnings calls, and custom events
- **Daily Summary** - Get a snapshot of upcoming events
- **Calendar View** - Visualize events with filtering capabilities
- **Multi-User Support** - Track different stocks for different family members
- **Family View** - Union of all stocks across family members
- **Mobile-Friendly UI** - Responsive design, no unnecessary scrolling
- **24-Hour Caching** - Efficient FMP API usage with local caching
- **Free API Tier** - Uses Financial Modeling Prep (FMP) free tier only

## 🛠️ Tech Stack

- **Backend:** Python 3.8+, Flask
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **Database:** SQLite3
- **API:** Financial Modeling Prep (FMP) - Free Tier
- **Caching:** Local SQLite with 24-hour TTL
- **Hosting:** Render (for production)

---

## 📋 Prerequisites

### Local Development

- Python 3.8 or higher
- pip (Python package manager)
- Git
- A web browser

### For Render Deployment

- Render account ([https://render.com](https://render.com))
- GitHub account with access to the momthings repository
- FMP API key (Free tier)

---

## 🚀 Local Development Setup

### 1. Get Your FMP API Key

1. Visit [https://financialmodelingprep.com/](https://financialmodelingprep.com/)
2. Sign up for a free account
3. Copy your API key from the dashboard

### 2. Clone and Setup

```bash
# Clone the repository
git clone https://github.com/arpikhadayate/momthings.git
cd momthings

# Checkout the stock-tracker branch
git checkout stock-tracker

# Navigate to backend directory
cd stocktracker/backend

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Environment Variables

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your FMP API key
# macOS/Linux:
nano .env

# Windows:
notepad .env
```

**Add this to your `.env` file:**

```
FLASK_ENV=development
FLASK_DEBUG=True
FMP_API_KEY=your_actual_fmp_api_key_here
DATABASE_URL=sqlite:///portfolio.db
CACHE_TTL=86400
PORT=5001
```

### 4. Initialize Database

```bash
# From stocktracker/backend directory
python -c "from app import app, init_db; init_db()"
```

### 5. Start the Application

**Terminal 1 - Backend (Flask API):**

```bash
cd stocktracker/backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
python app.py
```

Output should show:

```
 * Running on http://127.0.0.1:5001
 * Debug mode: on
```

**Terminal 2 - Frontend (Static Server):**

```bash
cd stocktracker/frontend

# Python 3.7+
python -m http.server 8000

# Or use Node.js http-server (if installed)
npx http-server -p 8000
```

### 6. Access the Application

Open your browser and navigate to:

```
http://localhost:8000
```

---

## 🌐 Render Deployment Setup

### 1. Prepare Repository

Ensure your changes are committed and pushed to the `stock-tracker` branch:

```bash
git add .
git commit -m "Initial stock tracker setup"
git push origin stock-tracker
```

### 2. Create Render Web Service

1. Go to [https://render.com/dashboard](https://render.com/dashboard)
2. Click **New** → **Web Service**
3. Select **Connect a repository**
4. Choose **arpikhadayate/momthings**
5. Fill in the following:


| Field             | Value                                                  |
| ----------------- | ------------------------------------------------------ |
| **Name**          | `momthings-stock-tracker`                              |
| **Environment**   | `Python 3`                                             |
| **Region**        | Choose nearest to you                                  |
| **Branch**        | `stock-tracker`                                        |
| **Build Command** | `pip install -r stocktracker/backend/requirements.txt` |
| **Start Command** | `cd stocktracker/backend && python app.py`             |


### 3. Add Environment Variables

In the **Environment** tab, add:


| Key            | Value                    |
| -------------- | ------------------------ |
| `FLASK_ENV`    | `production`             |
| `FMP_API_KEY`  | Your actual FMP API key  |
| `DATABASE_URL` | `sqlite:///portfolio.db` |
| `CACHE_TTL`    | `86400`                  |


**⚠️ Important:** Never commit your API key to GitHub. Always add it in Render's dashboard.

### 4. Deploy Static Frontend

1. In Render dashboard, click **New** → **Static Site**
2. Connect to the same repository
3. Fill in:


| Field              | Value                              |
| ------------------ | ---------------------------------- |
| **Name**           | `momthings-stock-tracker-frontend` |
| **Branch**         | `stock-tracker`                    |
| **Root Directory** | `stocktracker/frontend`            |
| **Build Command**  | (leave empty)                      |


### 5. Link Frontend to Backend API

In `stocktracker/frontend/api.js`, update the API URL:

```javascript
// During development
const API_URL = 'http://localhost:5001/api';

// For Render production (update after deployment)
const API_URL = 'https://your-backend-url.onrender.com/api';
```

After backend deploys, update this URL to your Render backend service URL.

### 6. Access Your Deployed Application

After both services deploy:

- **Frontend URL:** `https://momthings-stock-tracker-frontend.onrender.com`
- **Backend API URL:** `https://momthings-stock-tracker.onrender.com/api`

---

## 📝 Commands Summary

### Local Development

```bash
# Navigate to backend
cd stocktracker/backend

# Activate virtual environment
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Run Flask backend
python app.py
```

```bash
# In another terminal, navigate to frontend
cd stocktracker/frontend

# Start static server
python -m http.server 8000
```

### Database Management

```bash
# Initialize database
python -c "from app import app, init_db; init_db()"

# Backup database
cp ../data/portfolio.db ../data/portfolio.db.backup

# View database (requires sqlite3)
sqlite3 ../data/portfolio.db
```

### Render Deployment

```bash
# Push changes to trigger deployment
git push origin stock-tracker

# View logs in Render dashboard
# Settings → Logs
```

---

## 🌍 Application URLs

### Local Development

- **Frontend:** `http://localhost:8000`
- **Backend API:** `http://localhost:5001/api`
- **API Endpoints:**
  - `GET /api/users` - List all users
  - `GET /api/stocks?user_id=1` - Get user's stocks
  - `POST /api/stocks` - Add new stock
  - `GET /api/calendar?user_id=1` - Get calendar events
  - `GET /api/daily-summary?user_id=1` - Get today's events

### Render Production

- **Frontend:** `https://momthings-stock-tracker-frontend.onrender.com`
- **Backend API:** `https://momthings-stock-tracker.onrender.com/api`

---

## 🔐 Environment Variables

### Local (.env file)

```
FLASK_ENV=development
FLASK_DEBUG=True
FMP_API_KEY=your_fmp_api_key_here
DATABASE_URL=sqlite:///portfolio.db
CACHE_TTL=86400
PORT=5001
```

### Render (Dashboard)

```
FLASK_ENV=production
FMP_API_KEY=your_fmp_api_key_here
DATABASE_URL=sqlite:///portfolio.db
CACHE_TTL=86400
```

**Never commit your `.env` file to GitHub!** It's included in `.gitignore`.

---

## 📱 Features & Usage

### Adding a Stock

1. Select a user from the dropdown
2. Enter stock symbol (e.g., AAPL)
3. Click "Add Stock"
4. Stock appears in the Tracked Stocks table

### Viewing Events

- **Daily Summary** - Shows today's events at a glance
- **Calendar View** - See all upcoming events
- **Filter** - Filter calendar by event type (ex-dividend, earnings)

### Family View

1. Click "Family View" button
2. See union of all family members' stocks
3. All events combined in one dashboard

---

## 🐛 Troubleshooting

### Backend won't start

```bash
# Check if port 5001 is in use
lsof -i :5001  # macOS/Linux

# If port is busy, change PORT in .env and restart
```

### Database errors

```bash
# Remove old database and reinitialize
rm data/portfolio.db
python3 -c "from app import app, init_db; init_db()"
```

### FMP API errors

- Verify API key in `.env` file
- Check FMP API status at [https://financialmodelingprep.com/](https://financialmodelingprep.com/)
- Ensure you have a free tier account (100 requests/day limit)

### CORS errors

- Ensure both frontend and backend are running
- Check backend is on `http://localhost:5001`
- Update `API_URL` in frontend `api.js` if needed

---

## 📊 Database Schema

### Users Table

```sql
id (PRIMARY KEY)
name (TEXT)
email (TEXT)
```

### Stocks Table

```sql
id (PRIMARY KEY)
user_id (FOREIGN KEY → users.id)
symbol (TEXT)
company_name (TEXT)
date_added (TIMESTAMP)
```

### Event Types Table

```sql
id (PRIMARY KEY)
name (TEXT UNIQUE)
description (TEXT)
```

### Events Table

```sql
id (PRIMARY KEY)
stock_id (FOREIGN KEY → stocks.id)
event_type_id (FOREIGN KEY → event_types.id)
date (TEXT)
details (TEXT)
cached_at (TIMESTAMP)
```

---

## 📈 Performance Notes

- **Caching:** API responses cached for 24 hours to minimize FMP API calls
- **Max Stocks:** 100 stocks per user (per requirements)
- **Mobile Optimized:** Responsive design, minimal scrolling
- **Database:** SQLite suitable for up to 10,000+ events

---

## 🤝 Contributing

To contribute to this project:

1. Create a feature branch from `stock-tracker`
2. Make your changes
3. Test locally
4. Push and create a pull request

---

## 📄 License

This project is part of the momthings repository.

---

## 📧 Support

For issues or questions:

1. Check the Troubleshooting section above
2. Review FMP API documentation: [https://financialmodelingprep.com/](https://financialmodelingprep.com/)
3. Check Render logs in the dashboard

---

**Last Updated:** May 22, 2026
**Version:** 1.0.0