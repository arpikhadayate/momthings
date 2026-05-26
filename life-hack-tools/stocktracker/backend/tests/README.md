"""
README for testing data providers

This directory contains comprehensive tests for validating provider implementations
before integrating them into the main application.
"""

# Testing Data Providers

## Quick Start

### 1. Test FMP Provider

**Prerequisites:**
- FMP API key (get from https://financialmodelingprep.com/)
- Set `FMP_API_KEY` in your `.env` file

**Run tests:**
```bash
cd stocktracker/backend
python tests/test_fmp_provider.py
```

**What gets tested:**
- ✅ Provider initialization
- ✅ Past dividends (10 most recent)
- ✅ Upcoming earnings (next 30 days)
- ✅ Upcoming dividends (next 30 days)
- ✅ Combined events (earnings + dividends)
- ✅ Multiple symbol queries
- ✅ Factory pattern integration

---

### 2. Test Yahoo Finance Provider

**Prerequisites:**
- Install yfinance: `pip install yfinance`
- No API key required!

**Run tests:**
```bash
cd stocktracker/backend
python tests/test_yahoo_provider.py
```

**What gets tested:**
- ✅ Provider initialization
- ✅ Past dividends (10 most recent)
- ✅ Upcoming earnings (next 30 days, limited)
- ✅ Upcoming dividends (next 30 days)
- ✅ Combined events
- ✅ Multiple symbol queries
- ✅ Factory pattern integration
- ✅ Provider comparison

---

## Provider Comparison

| Feature | FMP | Yahoo Finance |
|---------|-----|------------------|
| **API Key Required** | Yes | No |
| **Free Tier** | 100 req/day | Unlimited* |
| **Earnings Data** | ✅ Excellent | ⚠️ Limited |
| **Dividend Data** | ✅ Good | ✅ Good |
| **Reliability** | ✅ Professional | ⚠️ Community |
| **Setup Complexity** | Medium | Easy |
| **Cost** | Free (limited) | Free |

*Yahoo Finance via yfinance is community-maintained and not officially supported by Yahoo.

---

## API Methods Available

All providers implement these methods:

### `get_past_dividends(symbol: str, limit: int = 10) -> List[StockEvent]`
Returns past ex-dividend dates (most recent first)

**Example:**
```python
provider = ProviderFactory.create('fmp')
events = provider.get_past_dividends('AAPL', limit=5)
# Returns: [StockEvent(event_type='ex-dividend', symbol='AAPL', date=..., details=...), ...]
```

---

### `get_upcoming_earnings(symbol: str, days_ahead: int = 30) -> List[StockEvent]`
Returns upcoming earnings announcements

**Example:**
```python
events = provider.get_upcoming_earnings('AAPL', days_ahead=30)
# Returns earnings dates for AAPL in the next 30 days
```

---

### `get_upcoming_dividends(symbol: str, days_ahead: int = 30) -> List[StockEvent]`
Returns upcoming ex-dividend dates

**Example:**
```python
events = provider.get_upcoming_dividends('JNJ', days_ahead=60)
# Returns dividend dates for JNJ in the next 60 days
```

---

### `get_all_events(symbol: str, days_ahead: int = 30) -> List[StockEvent]`
Returns combined earnings + dividend events (sorted by date)

**Example:**
```python
events = provider.get_all_events('AAPL', days_ahead=30)
# Returns both earnings and dividends, sorted by date
```

---

### `get_events_for_symbols(symbols: List[str], days_ahead: int = 30) -> List[StockEvent]`
Returns events for multiple symbols in one call

**Example:**
```python
events = provider.get_events_for_symbols(['CHPY', 'JEPQ', 'AAPL'], days_ahead=30)
# Returns all events for all three symbols
```

---

## StockEvent Data Structure

All methods return `List[StockEvent]` objects:

```python
class StockEvent:
    event_type: str       # 'ex-dividend' or 'earnings'
    symbol: str           # Stock ticker (e.g., 'AAPL')
    date: date            # Event date
    details: str          # Event details (e.g., "Dividend: $0.25")
    
    def to_dict() -> Dict[str, Any]:
        # Convert to dictionary for JSON serialization
        return {
            'event_type': '...',
            'symbol': '...',
            'date': '2024-06-15',
            'details': '...'
        }
```

---

## Running Specific Tests

### Test Past Dividends Only
```python
from providers.fmp import FMPProvider

provider = FMPProvider()
events = provider.get_past_dividends('AAPL', limit=10)
for event in events:
    print(f"{event.date}: {event.details}")
```

### Test Multiple Symbols
```python
from providers.factory import ProviderFactory

provider = ProviderFactory.create('fmp')
symbols = ['CHPY', 'JEPQ', 'AAPL']
events = provider.get_events_for_symbols(symbols, days_ahead=30)

# Group by symbol
by_symbol = {}
for event in events:
    if event.symbol not in by_symbol:
        by_symbol[event.symbol] = []
    by_symbol[event.symbol].append(event)

for symbol, symbol_events in by_symbol.items():
    print(f"\n{symbol}: {len(symbol_events)} events")
    for event in symbol_events:
        print(f"  - {event.date}: {event.event_type}")
```

### Use Factory to Switch Providers
```python
from providers.factory import ProviderFactory

# Switch easily between providers
for provider_name in ['fmp', 'yahoo']:
    provider = ProviderFactory.create(provider_name)
    events = provider.get_past_dividends('AAPL', limit=5)
    print(f"{provider_name}: {len(events)} dividends found")
```

---

## Troubleshooting

### FMP Provider Issues

**Error: "FMP_API_KEY not provided or found in environment"**
- Solution: Add `FMP_API_KEY=your_key` to `.env` file
- Get free API key: https://financialmodelingprep.com/

**Error: "FMP API request failed: 401 Unauthorized"**
- Solution: Check your API key is correct in `.env`

**Error: "FMP API request failed: 403 Forbidden"**
- Solution: You've exceeded your free tier limit (100 requests/day)

---

### Yahoo Finance Provider Issues

**Error: "yfinance is required for YahooFinanceProvider"**
- Solution: Install with `pip install yfinance`

**Warning: "No dividend data found for {symbol}"**
- This is normal for some stocks (especially newer companies)
- Different providers may have different data availability

---

## Integration Checklist

Before integrating a provider into `app.py`:

- [ ] Run provider tests and verify all endpoints work
- [ ] Check data accuracy for your specific symbols
- [ ] Verify response times are acceptable
- [ ] Review error handling and fallback behavior
- [ ] Test with multiple symbols (CHPY, JEPQ, AAPL)
- [ ] Verify date parsing is correct
- [ ] Check for missing data scenarios

---

## Next Steps

After testing a provider:

1. **Refactor `app.py`** to use the provider factory pattern
2. **Update `fetch_stock_events()`** to use the selected provider
3. **Add configuration** to select provider via `.env`
4. **Update requirements.txt** with new dependencies (e.g., yfinance)
5. **Test the full application** with your selected provider
