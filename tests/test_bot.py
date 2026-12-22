import unittest
from dataclasses import replace

from trading_bot_ema9.bot import TradingBot
from trading_bot_ema9.config import AppConfig, BotConfig, ExchangeConfig, MarketConfig, StrategyConfig
from trading_bot_ema9.models import PositionState, Signal


def make_config(dry_run: bool = False) -> AppConfig:
    return AppConfig(
        exchange=ExchangeConfig(),
        market=MarketConfig(),
        strategy=StrategyConfig(),
        bot=BotConfig(dry_run=dry_run),
    )


def candle(timestamp: int, close: float) -> list[float]:
    return [timestamp, close, close, close, close, 1]


class FakeExchange:
    def __init__(self) -> None:
        self.position = None
        self.orders = []
        self.candles = []
        self.configure_calls = 0

    def configure(self) -> None:
        self.configure_calls += 1

    def get_closed_candles(self, limit: int):
        return self.candles[-limit:]

    def fetch_position(self):
        return self.position

    def fetch_equity(self) -> float:
        return 1000.0

    def fetch_price(self) -> float:
        return 100.0

    def calculate_quantity(self, equity: float, price: float) -> float:
        return 20.0

    def close_position(self, position: PositionState) -> None:
        self.orders.append(("close", position.side, position.contracts))
        self.position = None

    def open_position(self, target: str, quantity: float) -> None:
        self.orders.append(("open", target, quantity))
        self.position = PositionState(target, quantity)


class StuckCloseExchange(FakeExchange):
    def close_position(self, position: PositionState) -> None:
        self.orders.append(("close", position.side, position.contracts))
        self.position = position


class TradingBotTest(unittest.TestCase):
    def test_opposite_signal_closes_then_opens(self) -> None:
        exchange = FakeExchange()
        bot = TradingBot(make_config(), exchange=exchange)
        bot.position = PositionState("long", 5)
        bot.handle_signal(Signal("short", 600000, 9, 9.5))
        self.assertEqual(
            exchange.orders,
            [("close", "long", 5), ("open", "short", 20)],
        )
        self.assertEqual(bot.position, PositionState("short", 20))

    def test_same_direction_does_not_reorder(self) -> None:
        exchange = FakeExchange()
        bot = TradingBot(make_config(), exchange=exchange)
        bot.position = PositionState("long", 5)
        bot.handle_signal(Signal("long", 600000, 11, 10))
        self.assertEqual(exchange.orders, [])

    def test_dry_run_never_orders(self) -> None:
        exchange = FakeExchange()
        bot = TradingBot(make_config(dry_run=True), exchange=exchange)
        bot.handle_signal(Signal("long", 600000, 11, 10))
        self.assertEqual(exchange.orders, [])

    def test_inversion_waits_for_flat_before_opening(self) -> None:
        exchange = StuckCloseExchange()
        exchange.position = PositionState("long", 5)
        config = make_config()
        config = replace(
            config,
            bot=replace(config.bot, order_timeout_sec=0.001, poll_interval_sec=0.001),
        )
        bot = TradingBot(config, exchange=exchange)
        bot.position = PositionState("long", 5)
        with self.assertRaises(RuntimeError):
            bot.handle_signal(Signal("short", 600000, 9, 9.5))
        self.assertEqual(exchange.orders, [("close", "long", 5)])

    def test_run_once_primes_then_trades_new_cross(self) -> None:
        exchange = FakeExchange()
        exchange.candles = [candle(index * 60000, 10) for index in range(9)]
        bot = TradingBot(make_config(), exchange=exchange)
        self.assertEqual(bot.run_once(), [])
        exchange.candles.append(candle(9 * 60000, 11))
        signals = bot.run_once()
        self.assertEqual(len(signals), 1)
        self.assertEqual(signals[0].side, "long")
        self.assertEqual(exchange.orders, [("open", "long", 20)])


if __name__ == "__main__":
    unittest.main()
