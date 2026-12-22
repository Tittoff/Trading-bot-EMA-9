import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ExchangeConfig:
    id: str = "okx"
    demo_trading: bool = True
    api_key_env: str = "OKX_API_KEY"
    secret_env: str = "OKX_SECRET"
    passphrase_env: str = "OKX_PASSPHRASE"


@dataclass(frozen=True)
class MarketConfig:
    symbol: str = "BTC/USDT:USDT"
    timeframe: str = "1m"
    margin_mode: str = "cross"
    position_mode: str = "one_way"


@dataclass(frozen=True)
class StrategyConfig:
    ema_period: int = 9
    leverage: float = 2
    position_pct: float = 100
    trend_ema_period: int | None = None


@dataclass(frozen=True)
class BotConfig:
    poll_interval_sec: float = 5
    dry_run: bool = True
    max_candles: int = 100
    order_timeout_sec: float = 15


@dataclass(frozen=True)
class AppConfig:
    exchange: ExchangeConfig
    market: MarketConfig
    strategy: StrategyConfig
    bot: BotConfig

    def __post_init__(self) -> None:
        if self.exchange.id != "okx":
            raise ValueError("Seul OKX est supporté")
        if not self.exchange.demo_trading:
            raise ValueError("Le bot est limité à OKX Demo Trading")
        if self.market.position_mode != "one_way":
            raise ValueError("Le mode position doit être one_way")
        if self.market.margin_mode != "cross":
            raise ValueError("Le dimensionnement du portefeuille requiert margin_mode cross")
        if not isinstance(self.strategy.ema_period, int) or self.strategy.ema_period < 2:
            raise ValueError("ema_period doit être un entier supérieur ou égal à 2")
        if self.strategy.trend_ema_period is not None and (
            not isinstance(self.strategy.trend_ema_period, int) or self.strategy.trend_ema_period < 2
        ):
            raise ValueError("trend_ema_period doit être null ou un entier supérieur ou égal à 2")
        if self.strategy.leverage <= 0:
            raise ValueError("leverage doit être positif")
        if not 0 < self.strategy.position_pct <= 100:
            raise ValueError("position_pct doit être compris entre 0 et 100")
        if self.bot.poll_interval_sec <= 0:
            raise ValueError("poll_interval_sec doit être positif")
        if self.bot.order_timeout_sec <= 0:
            raise ValueError("order_timeout_sec doit être positif")
        required_candles = max(
            self.strategy.ema_period,
            self.strategy.trend_ema_period or 0,
        ) + 2
        if self.bot.max_candles < required_candles:
            raise ValueError("max_candles est insuffisant pour les EMA configurées")
        if not isinstance(self.bot.dry_run, bool):
            raise ValueError("dry_run doit être un booléen")


def load_config(path: str | Path) -> AppConfig:
    with Path(path).open(encoding="utf-8") as handle:
        data = json.load(handle)
    return AppConfig(
        exchange=ExchangeConfig(**data.get("exchange", {})),
        market=MarketConfig(**data.get("market", {})),
        strategy=StrategyConfig(**data.get("strategy", {})),
        bot=BotConfig(**data.get("bot", {})),
    )
