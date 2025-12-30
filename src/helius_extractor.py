import os
import requests
import json
import time
from datetime import datetime
from dotenv import load_dotenv

# --- Step 1: Load environment variables ---
load_dotenv()
HELIUS_API_KEY = os.getenv('HELIUS_API_KEY')

if not HELIUS_API_KEY:
    print("Error: Helius API key not found. Make sure it's set in your .env file.")
    exit(1)

# --- Configuration ---
# Target Wallet Address (Tracking a specific trader)
ADDRESS = "DwAYhRq7K5Yt9WQa6Lv7eLtQDuWEaMrmYJSudR4YrR1F" 
BASE_URL = f"https://api.helius.xyz/v0/addresses/{ADDRESS}/transactions"
BATCH_LIMIT = 3
RAW_DATA_DIR = "data/raw"

def fetch_transactions():
    os.makedirs(RAW_DATA_DIR, exist_ok=True)
    all_transactions = []
    last_signature = None
    
    print(f"Starting extraction for address: {ADDRESS}")
    
    for i in range(BATCH_LIMIT):
        print(f"Fetching batch {i+1}/{BATCH_LIMIT}...")
        
        params = {
            "api-key": HELIUS_API_KEY,
            "limit": 50
        }
        
        if last_signature:
            params["before"] = last_signature
            
        try:
            response = requests.get(BASE_URL, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            if not data:
                print("No more data found.")
                break
                
            # data is a list of transactions
            all_transactions.extend(data)
            
            # Update last_signature for next page
            last_signature = data[-1]['signature']
            
            print(f"Fetched {len(data)} transactions. Last signature: {last_signature}")
            
            # Simple rate limiting
            time.sleep(1)
            
        except requests.exceptions.RequestException as e:
            print(f"Error occurred: {e}")
            if response is not None:
                print(f"Response text: {response.text}")
            break
            
    # Save raw data
    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{RAW_DATA_DIR}/jupiter_trades_{timestamp_str}.json"
    
    with open(filename, 'w') as f:
        json.dump(all_transactions, f, indent=2)
        
    print(f"Success! Saved {len(all_transactions)} raw transactions to {filename}")
    return filename

if __name__ == "__main__":
    fetch_transactions()
