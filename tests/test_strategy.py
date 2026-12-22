import unittest

from trading_bot_ema9.strategy import Ema9Strategy, exponential_moving_average


def candle(timestamp: int, close: float) -> list[float]:
    return [timestamp, close, close, close, close, 1]


class EmaStrategyTest(unittest.TestCase):
    def test_ema_uses_sma_seed_then_ema(self) -> None:
        result = exponential_moving_average([1.0, 2.0, 3.0], 2)
        self.assertAlmostEqual(result, 2.5)

    def test_bullish_and_bearish_crosses(self) -> None:
        strategy = Ema9Strategy()
        strategy.prime([candle(index * 60000, 10) for index in range(9)])
        long_signal = strategy.update(candle(9 * 60000, 11))
        self.assertIsNotNone(long_signal)
        self.assertEqual(long_signal.side, "long")
        short_signal = strategy.update(candle(10 * 60000, 9))
        self.assertIsNotNone(short_signal)
        self.assertEqual(short_signal.side, "short")

    def test_same_candle_is_not_processed_twice(self) -> None:
        strategy = Ema9Strategy()
        strategy.prime([candle(index * 60000, 10) for index in range(9)])
        first = candle(9 * 60000, 11)
        self.assertIsNotNone(strategy.update(first))
        self.assertIsNone(strategy.update(first))

    def test_warmup_does_not_emit_signal(self) -> None:
        strategy = Ema9Strategy()
        for index in range(9):
            self.assertIsNone(strategy.update(candle(index * 60000, 10)))


if __name__ == "__main__":
    unittest.main()
