import requests
import json
from datetime import datetime, timedelta
from config import get_config

config = get_config()

class FMPClient:
    """Financial Modeling Prep API Client with local caching"""
    
    BASE_URL = "https://financialmodelingprep.com/api/v3"
    
    def __init__(self, api_key):
        self.api_key = api_key
    
    def _make_request(self, endpoint, **kwargs):
        """Make API request to FMP"""
        url = f"{self.BASE_URL}{endpoint}"
        kwargs['apikey'] = self.api_key
        
        try:
            response = requests.get(url, params=kwargs, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"API Error: {e}")
            return None
    
    def get_ex_dividend_dates(self, symbol):
        """Fetch ex-dividend dates for a stock"""
        endpoint = f"/historical-price-full/dividend/{symbol}"
        return self._make_request(endpoint)
    
    def get_earnings_dates(self, symbol):
        """Fetch earnings dates for a stock"""
        endpoint = f"/historical/earning_calendar/{symbol}"
        return self._make_request(endpoint)
    
    def get_company_info(self, symbol):
        """Fetch company information"""
        endpoint = f"/profile/{symbol}"
        return self._make_request(endpoint)

# Initialize FMP client
fmp = FMPClient(config.FMP_API_KEY)
