
from app import fetch_stock_events
import sys

if len(sys.argv) < 3:
    print("Usage: python test_fetch.py <stock_id> <symbol>")
    print("Example: python test_fetch.py 1 AAPL")
    sys.exit(1)

stock_id = int(sys.argv[1])
symbol = sys.argv[2]

print(f"Testing fetch_stock_events({stock_id}, '{symbol}')...")
fetch_stock_events(stock_id, symbol)
print("✅ Done!")