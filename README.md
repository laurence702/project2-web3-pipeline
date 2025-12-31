# 🚀 Solana Web3 Data Engineering Pipeline

## Project Overview
This project is a robust **Extract, Transform, Load (ETL)** pipeline designed to ingest, clean, and analyze cryptocurrency trade data from the **Solana** blockchain. It solves a critical challenge in Web3 data analytics: taking raw, unstructured blockchain transaction logs and converting them into a structured "Trade" dataset suitable for financial analysis (e.g., calculating volume, price tracking, and whale watching).

By identifying complex "Swap" events and parsing both Token and Native SOL transfers, this pipeline reconstructs the full story of a trade—what was sold, what was bought, and when.

## 🛠️ Tech Stack
- **Language**: Python 3.10+
- **Source**: Helius API (RPC & Parsed History)
- **Transformation**: Pandas (DataFrames)
- **Storage**: Parquet (Columnar Storage via PyArrow)
- **Containerization**: Docker

## 🏗️ Architecture
1.  **Extract**: Idempotent fetcher pulls raw JSON transaction history from the Helius API.
2.  **Transform**:
    - validation of transaction types (`SWAP`).
    - identifying trade direction (`IN` vs `OUT`) relative to the trader.
    - normalizing atomic units (Lamports) to human-readable decimals.
    - aggregating detailed transfer rows into consolidated Trade records.
3.  **Load**: Saves the final dataset as partitioned **Parquet** files (`data/processed/trades/date=YYYY-MM-DD/`).

## ⚡ Quick Start

### 1. Prerequisites
- Docker installed OR Python 3.10+
- A Helius API Key (free tier works)

### 2. Environment Setup
Create a `.env` file in the root directory:
```bash
HELIUS_API_KEY=your_api_key_here
```

### 3. Run via Docker (Recommended)
Build and run the entire pipeline with a single command:

```bash
# Build the image
docker build -t web3-pipeline .

# Run the pipeline (mounting data volume to persist output)
docker run --env-file .env -v "$(pwd)/data":/app/data web3-pipeline
```

### 4. Run Locally
```bash
# Install dependencies
pip install -r requirements.txt

# Run the pipeline
python src/pipeline.py
```

## 📊 Output
Processed data will be available in `data/processed/trades`. The schema includes:
- `signature`: Transaction ID
- `timestamp`: Unix timestamp
- `trader`: Wallet address
- `sold_mint`: Asset address sold
- `sold_amount`: Quantity sold
- `bought_mint`: Asset address bought
- `bought_amount`: Quantity bought

## 🧪 Testing
Run the unit test suite to verify transformation logic:
```bash
python -m unittest tests/test_transformation.py
```
