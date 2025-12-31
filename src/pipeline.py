import os
import sys
import pandas as pd
from datetime import datetime
from helius_extractor import fetch_transactions
from transformation import process_data, aggregate_trades

# Configuration
RAW_DIR = "data/raw"
PROCESSED_DIR = "data/processed"

def run_pipeline():
    print("🚀 Starting Web3 Data Pipeline...")
    
    # Extract
    print("\n[Phase 1] Extraction")
    try:
        raw_file = fetch_transactions()
    except Exception as e:
        print(f"❌ Extraction failed: {e}")
        return

    # Transform
    print("\n[Phase 2] Transformation")
    try:
        df_detailed = process_data(raw_file)
        if df_detailed.empty:
            print("⚠️ No data to transform.")
            return
            
        df_trades = aggregate_trades(df_detailed)
        print(f"✅ Transformed {len(df_detailed)} raw events into {len(df_trades)} trades.")
    except Exception as e:
        print(f"❌ Transformation failed: {e}")
        return

    # Load
    print("\n[Phase 3] Loading")
    try:
        os.makedirs(PROCESSED_DIR, exist_ok=True)
        
        # Add date partition column
        df_trades['date'] = pd.to_datetime(df_trades['timestamp'], unit='s').dt.date
        
        # Save to Parquet (Partitioned by Date)
        output_path = f"{PROCESSED_DIR}/trades"
        df_trades.to_parquet(output_path, partition_cols=['date'], engine='pyarrow', index=False)
        
        print(f"✅ Data successfully loaded to {output_path}")
        print("Sample Data:")
        print(df_trades[['signature', 'sold_mint', 'sold_amount', 'bought_mint', 'bought_amount']].head())
        
    except Exception as e:
        print(f"❌ Loading failed: {e}")
        return

    print("\n✨ Pipeline Completed Successfully!")

if __name__ == "__main__":
    run_pipeline()
