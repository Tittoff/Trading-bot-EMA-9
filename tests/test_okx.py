import unittest

from trading_bot_ema9.config import AppConfig, BotConfig, ExchangeConfig, MarketConfig, StrategyConfig
from trading_bot_ema9.models import PositionState
from trading_bot_ema9.okx import OkxDemoExchange


class FakeClient:
    def __init__(self) -> None:
        self.orders = []

    def market(self, symbol: str) -> dict:
        return {"contractSize": 1}

    def amount_to_precision(self, symbol: str, amount: float) -> str:
        return str(amount)

    def create_order(self, symbol: str, type: str, side: str, amount: float, params: dict) -> dict:
        self.orders.append((symbol, type, side, amount, params))
        return {"id": "test"}

    def parse_timeframe(self, timeframe: str) -> int:
        return 60

    def milliseconds(self) -> int:
        return 120000

    def fetch_ohlcv(self, symbol: str, timeframe: str, limit: int) -> list[list[float]]:
        return [
            [0, 1, 1, 1, 1, 1],
            [60000, 1, 1, 1, 1, 1],
            [120000, 1, 1, 1, 1, 1],
        ]


def make_adapter() -> OkxDemoExchange:
    config = AppConfig(
        exchange=ExchangeConfig(),
        market=MarketConfig(),
        strategy=StrategyConfig(),
        bot=BotConfig(dry_run=False),
    )
    adapter = OkxDemoExchange.__new__(OkxDemoExchange)
    adapter.config = config
    adapter.symbol = config.market.symbol
    adapter.client = FakeClient()
    return adapter


class OkxAdapterTest(unittest.TestCase):
    def test_quantity_uses_leverage_and_contract_size(self) -> None:
        adapter = make_adapter()
        self.assertEqual(adapter.calculate_quantity(1000, 100), 20)

    def test_open_uses_net_mode(self) -> None:
        adapter = make_adapter()
        adapter.open_position("short", 2)
        order = adapter.client.orders[0]
        self.assertEqual(order[2], "sell")
        self.assertEqual(order[4]["positionSide"], "net")
        self.assertNotIn("reduceOnly", order[4])

    def test_close_uses_reduce_only(self) -> None:
        adapter = make_adapter()
        adapter.close_position(PositionState("long", 2))
        order = adapter.client.orders[0]
        self.assertEqual(order[2], "sell")
        self.assertTrue(order[4]["reduceOnly"])

    def test_only_closed_candles_are_returned(self) -> None:
        adapter = make_adapter()
        candles = adapter.get_closed_candles(10)
        self.assertEqual([candle[0] for candle in candles], [0, 60000])


if __name__ == "__main__":
    unittest.main()
