import unittest

from trading_bot_ema9.config import AppConfig, BotConfig, ExchangeConfig, MarketConfig, StrategyConfig


def make_config(exchange: ExchangeConfig, market: MarketConfig) -> AppConfig:
    return AppConfig(
        exchange=exchange,
        market=market,
        strategy=StrategyConfig(),
        bot=BotConfig(),
    )


class ConfigTest(unittest.TestCase):
    def test_live_trading_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            make_config(ExchangeConfig(demo_trading=False), MarketConfig())

    def test_isolated_margin_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            make_config(ExchangeConfig(), MarketConfig(margin_mode="isolated"))


if __name__ == "__main__":
    unittest.main()
