import sys, unittest
sys.path.insert(0, ".")
from slippage_audit import audit_trades

class T(unittest.TestCase):
    def test_buy_slippage(self):
        rows, s = audit_trades([{"ts":"t","dex":"X","side":"buy","qty":10,
            "fill_price_usd":101,"market_price_usd":100,"fee_usd":1}])
        self.assertEqual(rows[0]["slippage_bps"], 100.0)
        self.assertEqual(s["hidden_cost_usd"], 11.0)
    def test_sell_slippage(self):
        rows, s = audit_trades([{"ts":"t","dex":"X","side":"sell","qty":10,
            "fill_price_usd":99,"market_price_usd":100,"fee_usd":0}])
        self.assertEqual(rows[0]["slippage_usd"], 10.0)
    def test_empty(self):
        rows, s = audit_trades([])
        self.assertEqual(s["trades"], 0)
if __name__ == "__main__":
    unittest.main()

from slippage_audit import _normalise, _ref_price
SOL="So11111111111111111111111111111111111111112"; USDC="EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
INFO={"base":SOL,"quote":USDC,"dex":"orca","name":"SOL / USDC"}
CANDLES=[[1000,58.0,58.1,57.9,58.05,10],[1060,58.05,58.2,58.0,58.10,10]]
class LiveMapping(unittest.TestCase):
    def test_buy_fill_is_volume_over_base_qty(self):
        a={"block_timestamp":"1970-01-01T00:18:20Z","kind":"buy","tx_hash":"x",
           "from_token_address":USDC,"to_token_address":SOL,
           "from_token_amount":"116.2","to_token_amount":"2","volume_in_usd":"116.0"}
        t=_normalise(a,INFO,CANDLES)
        self.assertEqual(t["qty"],2); self.assertEqual(t["fill_price_usd"],58.0)
        self.assertEqual(t["market_price_usd"],58.05)  # prior completed candle close
    def test_sell_fill_is_volume_over_base_qty(self):
        a={"block_timestamp":"1970-01-01T00:18:20Z","kind":"sell","tx_hash":"y",
           "from_token_address":SOL,"to_token_address":USDC,
           "from_token_amount":"2","to_token_amount":"115.0","volume_in_usd":"114.8"}
        t=_normalise(a,INFO,CANDLES)
        self.assertEqual(t["qty"],2); self.assertEqual(t["fill_price_usd"],57.4)
    def test_anomalous_and_foreign_skipped(self):
        a={"block_timestamp":"1970-01-01T00:18:20Z","kind":"buy","is_anomalous":True,
           "from_token_address":USDC,"to_token_address":SOL,
           "from_token_amount":"1","to_token_amount":"1","volume_in_usd":"58"}
        self.assertIsNone(_normalise(a,INFO,CANDLES))
    def test_ref_no_lookahead(self):
        self.assertEqual(_ref_price(CANDLES,1100),58.05)
