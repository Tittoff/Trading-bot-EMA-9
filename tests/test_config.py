import unittest

from trading_bot_ema9.config import AppConfig, BotConfig, ExchangeConfig, MarketConfig, StrategyConfig


def make_config(
    exchange: ExchangeConfig,
    market: MarketConfig,
    strategy: StrategyConfig | None = None,
    bot: BotConfig | None = None,
) -> AppConfig:
    return AppConfig(
        exchange=exchange,
        market=market,
        strategy=strategy or StrategyConfig(),
        bot=bot or BotConfig(),
    )


class ConfigTest(unittest.TestCase):
    def test_live_trading_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            make_config(ExchangeConfig(demo_trading=False), MarketConfig())

    def test_isolated_margin_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            make_config(ExchangeConfig(), MarketConfig(margin_mode="isolated"))

    def test_invalid_trend_period_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            make_config(
                ExchangeConfig(),
                MarketConfig(),
                strategy=StrategyConfig(trend_ema_period=1),
            )

    def test_trend_period_requires_enough_candles(self) -> None:
        with self.assertRaises(ValueError):
            make_config(
                ExchangeConfig(),
                MarketConfig(),
                strategy=StrategyConfig(trend_ema_period=100),
                bot=BotConfig(max_candles=100),
            )
        make_config(
            ExchangeConfig(),
            MarketConfig(),
            strategy=StrategyConfig(trend_ema_period=100),
            bot=BotConfig(max_candles=102),
        )


if __name__ == "__main__":
    unittest.main()
