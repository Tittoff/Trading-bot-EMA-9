import unittest

from trading_bot_ema9.backtest import buy_and_hold_metrics, run_backtest
from trading_bot_ema9.config import AppConfig, BotConfig, ExchangeConfig, MarketConfig, StrategyConfig

DAY_MS = 86400000


def make_config(period: int = 2, trend_ema_period: int | None = None) -> AppConfig:
    return AppConfig(
        exchange=ExchangeConfig(),
        market=MarketConfig(),
        strategy=StrategyConfig(
            ema_period=period,
            trend_ema_period=trend_ema_period,
        ),
        bot=BotConfig(max_candles=200),
    )


def candle(timestamp: int, open_price: float, close: float) -> list[float]:
    return [timestamp, open_price, max(open_price, close), min(open_price, close), close, 1]


class BacktestTest(unittest.TestCase):
    def test_constant_prices_keep_initial_equity(self) -> None:
        candles = [candle(index * DAY_MS, 100, 100) for index in range(20)]
        result = run_backtest(candles, make_config())
        self.assertEqual(result.metrics["final_equity"], 10000)
        self.assertEqual(result.metrics["total_return_pct"], 0)
        self.assertEqual(result.trades, [])

    def test_signal_is_executed_at_next_open(self) -> None:
        start = 1704067200000
        candles = [
            candle(start, 10, 10),
            candle(start + DAY_MS, 11, 11),
            candle(start + 2 * DAY_MS, 9, 9),
            candle(start + 3 * DAY_MS, 12, 12),
        ]
        result = run_backtest(candles, make_config())
        self.assertEqual(len(result.trades), 1)
        self.assertEqual(result.trades[0]["date"], "2024-01-04")
        self.assertEqual(result.trades[0]["price"], 12)
        self.assertEqual(result.trades[0]["to"], -1)

    def test_opposite_signal_exits_without_inverting(self) -> None:
        start = 1704067200000
        prices = [10, 11, 9, 12, 8]
        candles = [
            candle(start + index * DAY_MS, price, price)
            for index, price in enumerate(prices)
        ]
        result = run_backtest(candles, make_config())
        self.assertEqual([trade["kind"] for trade in result.trades], ["entry", "exit"])
        self.assertEqual(result.trades[-1]["to"], 0)
        self.assertEqual(result.metrics["entries"], 1)
        self.assertEqual(result.metrics["exits"], 1)

    def test_buy_and_hold_uses_first_open_and_last_close(self) -> None:
        start = 1704067200000
        candles = [
            candle(start, 100, 100),
            candle(start + DAY_MS, 110, 110),
            candle(start + 2 * DAY_MS, 121, 121),
        ]
        result = buy_and_hold_metrics(candles)
        self.assertEqual(result["final_equity"], 12100)
        self.assertAlmostEqual(result["total_return_pct"], 21)
        self.assertEqual(result["max_drawdown_pct"], 0)


if __name__ == "__main__":
    unittest.main()
