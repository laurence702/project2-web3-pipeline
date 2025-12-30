import json
import pandas as pd
import sys

def process_data(file_path):
    print(f"Processing {file_path}...")
    with open(file_path, 'r') as f:
        data = json.load(f)

    rows = []
    
    for tx in data:
        # We only care about SWAPS for now
        if tx.get('type') != 'SWAP':
            continue
            
        signature = tx.get('signature')
        timestamp = tx.get('timestamp')
        slot = tx.get('slot')
        # The user who paid the fee is usually the one initiating the swap
        trader = tx.get('feePayer') 

        # 1. Process Token Transfers (ERC20s, SPL tokens)
        if 'tokenTransfers' in tx:
            for t in tx['tokenTransfers']:
                amount = t.get('tokenAmount')
                mint = t.get('mint')
                
                direction = 'UNKNOWN'
                if t.get('toUserAccount') == trader:
                    direction = 'IN' # Received (Bought)
                elif t.get('fromUserAccount') == trader:
                    direction = 'OUT' # Sent (Sold)
                
                rows.append({
                    'signature': signature,
                    'timestamp': timestamp,
                    'type': 'TOKEN',
                    'mint': mint,
                    'amount': amount,
                    'direction': direction,
                    'trader': trader
                })

        # 2. Process Native Transfers (SOL)
        if 'nativeTransfers' in tx:
            for t in tx['nativeTransfers']:
                # Native amount is in Lamports (1 SOL = 10^9 Lamports)
                amount = t.get('amount', 0) / 1_000_000_000
                mint = 'SOL' # Represents Native SOL
                
                direction = 'UNKNOWN'
                if t.get('toUserAccount') == trader:
                    direction = 'IN'
                elif t.get('fromUserAccount') == trader:
                    direction = 'OUT'
                
                rows.append({
                    'signature': signature,
                    'timestamp': timestamp,
                    'type': 'NATIVE',
                    'mint': mint,
                    'amount': amount,
                    'direction': direction,
                    'trader': trader
                })

    df = pd.DataFrame(rows)
    return df

def aggregate_trades(df):
    trades = []
    # Group by signature to process each trade transaction individually
    print(f"the type of signature is: {type(df.groupby('signature'))}")
    for signature, group in df.groupby('signature'):
        timestamp = group['timestamp'].iloc[0]
        trader = group['trader'].iloc[0]
        
        sold_asset = None
        sold_amount = 0.0
        bought_asset = None
        bought_amount = 0.0
        
        for _, row in group.iterrows():
            if row['direction'] == 'OUT':
                sold_asset = row['mint']
                sold_amount += row['amount']
            elif row['direction'] == 'IN':
                bought_asset = row['mint']
                bought_amount += row['amount']
                
        # Only add valid trades that have both sides (approximate check)
        if sold_amount > 0 and bought_amount > 0:
            trades.append({
                'signature': signature,
                'timestamp': timestamp,
                'trader': trader,
                'sold_mint': sold_asset,
                'sold_amount': sold_amount,
                'bought_mint': bought_asset,
                'bought_amount': bought_amount
            })
            
    return pd.DataFrame(trades)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python transformation.py <path_to_json_file>")
        sys.exit(1)

    file_path = sys.argv[1]
    
    try:
        df = process_data(file_path)
        print("--- Detailed Rows (First 3) ---")
        print(df.head(5))
        
        print("\n--- Aggregating Trades ---")
        trades_df = aggregate_trades(df)
        print(trades_df.head())
        print(f"\nTotal Trades Found: {len(trades_df)}")
        
    except FileNotFoundError:
        print(f"Error: File {file_path} not found. Please run the extractor first.")
