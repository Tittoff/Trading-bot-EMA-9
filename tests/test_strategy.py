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

    def test_trend_filter_rejects_counter_trend_cross(self) -> None:
        closes = [100, 101.3056, 103.5282, 101.4866]
        unfiltered = Ema9Strategy(period=3)
        filtered = Ema9Strategy(period=3, trend_ema_period=5)
        unfiltered.prime([candle(0, closes[0])])
        filtered.prime([candle(0, closes[0])])
        unfiltered_signal = None
        filtered_signal = None
        for index in range(1, len(closes)):
            unfiltered_signal = unfiltered.update(candle(index * 60000, closes[index]))
            filtered_signal = filtered.update(candle(index * 60000, closes[index]))
        self.assertIsNotNone(unfiltered_signal)
        self.assertEqual(unfiltered_signal.side, "short")
        self.assertIsNone(filtered_signal)

    def test_trend_filter_aligns_signals_with_trend(self) -> None:
        closes = [10, 11, 9, 12, 8, 13, 7, 14, 6, 15, 5, 16]
        strategy = Ema9Strategy(period=2, trend_ema_period=3)
        strategy.prime([candle(0, closes[0])])
        signals = []
        for index in range(1, len(closes)):
            signal = strategy.update(candle(index * 60000, closes[index]))
            if signal is not None:
                signals.append(signal)
        self.assertTrue(signals)
        for signal in signals:
            self.assertIsNotNone(signal.trend_ema)
            if signal.side == "long":
                self.assertGreater(signal.close, signal.trend_ema)
            else:
                self.assertLess(signal.close, signal.trend_ema)


if __name__ == "__main__":
    unittest.main()
