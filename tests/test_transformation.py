import unittest
import pandas as pd
from src.transformation import aggregate_trades

class TestTransformation(unittest.TestCase):
    def test_aggregate_trades(self):
        # Create dummy data representing two sides of a trade
        data = {
            'signature': ['sig1', 'sig1'],
            'timestamp': [1700000000, 1700000000],
            'trader': ['user1', 'user1'],
            'direction': ['OUT', 'IN'],
            'mint': ['SOL', 'USDC'],
            'amount': [1.0, 100.0]
        }
        df = pd.DataFrame(data)
        
        # Run aggregation
        result = aggregate_trades(df)
        
        # Assertions
        self.assertEqual(len(result), 1)
        self.assertEqual(result.iloc[0]['signature'], 'sig1')
        self.assertEqual(result.iloc[0]['sold_mint'], 'SOL')
        self.assertEqual(result.iloc[0]['sold_amount'], 1.0)
        self.assertEqual(result.iloc[0]['bought_mint'], 'USDC')
        self.assertEqual(result.iloc[0]['bought_amount'], 100.0)

    def test_incomplete_trade_is_ignored(self):
        # Trade with only one side (e.g. just a transfer)
        data = {
            'signature': ['sig2'],
            'timestamp': [1700000000],
            'trader': ['user2'],
            'direction': ['OUT'],
            'mint': ['SOL'],
            'amount': [1.0]
        }
        df = pd.DataFrame(data)
        
        result = aggregate_trades(df)
        self.assertEqual(len(result), 0)

if __name__ == '__main__':
    unittest.main()
