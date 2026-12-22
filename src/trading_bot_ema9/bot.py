import logging
import time

from .config import AppConfig
from .models import PositionState, Signal
from .okx import OkxDemoExchange
from .strategy import Ema9Strategy

logger = logging.getLogger(__name__)


class TradingBot:
    def __init__(self, config: AppConfig, exchange: OkxDemoExchange | None = None) -> None:
        self.config = config
        self.exchange = exchange or OkxDemoExchange(config)
        self.strategy = Ema9Strategy(
            config.strategy.ema_period,
            config.strategy.trend_ema_period,
        )
        self.position = PositionState()
        self._primed = False
        self._configured = False

    def configure(self) -> None:
        if not self._configured:
            self.exchange.configure()
            self._configured = True

    def _refresh_position(self) -> None:
        self.position = self.exchange.fetch_position() or PositionState()

    def _wait_for_flat(self) -> None:
        deadline = time.monotonic() + self.config.bot.order_timeout_sec
        while True:
            self._refresh_position()
            if self.position.side is None:
                return
            if time.monotonic() >= deadline:
                raise RuntimeError("La position n'a pas été fermée dans le délai imparti")
            time.sleep(min(0.5, self.config.bot.poll_interval_sec))

    def run_once(self) -> list[Signal]:
        self.configure()
        candles = self.exchange.get_closed_candles(self.config.bot.max_candles)
        if not self._primed:
            self.strategy.prime(candles)
            self._primed = True
            if not self.config.bot.dry_run:
                self._refresh_position()
            logger.info("Stratégie initialisée avec %d candles fermées", len(candles))
            return []
        if not self.config.bot.dry_run:
            self._refresh_position()
        last_timestamp = self.strategy.last_timestamp
        new_candles = [
            candle for candle in candles
            if last_timestamp is None or candle[0] > last_timestamp
        ]
        signals = []
        for candle in new_candles:
            signal = self.strategy.update(candle)
            if signal is not None:
                signals.append(signal)
                self.handle_signal(signal)
        return signals

    def handle_signal(self, signal: Signal) -> None:
        if self.config.bot.dry_run:
            logger.info(
                "[dry-run] signal %s à %s, EMA=%s, position actuelle=%s",
                signal.side,
                signal.close,
                signal.ema,
                self.position.side or "flat",
            )
            return
        if self.position.side == signal.side:
            logger.info("Position %s déjà ouverte, aucun ordre", signal.side)
            return
        if self.position.side is not None:
            logger.info(
                "Signal %s opposé à la position %s : fermeture sans inversion",
                signal.side,
                self.position.side,
            )
            self.exchange.close_position(self.position)
            self._wait_for_flat()
            logger.info("Position fermée, le bot reste flat")
            return
        equity = self.exchange.fetch_equity()
        price = self.exchange.fetch_price()
        quantity = self.exchange.calculate_quantity(equity, price)
        self.exchange.open_position(signal.side, quantity)
        self.position = PositionState(signal.side, quantity)
        logger.info(
            "Position %s ouverte: quantité=%s, équité=%s USDT, prix=%s, levier=%s",
            signal.side,
            quantity,
            equity,
            price,
            self.config.strategy.leverage,
        )

    def run(self) -> None:
        self.configure()
        try:
            while True:
                try:
                    self.run_once()
                except Exception:
                    logger.exception("Erreur pendant le cycle de trading")
                time.sleep(self.config.bot.poll_interval_sec)
        except KeyboardInterrupt:
            logger.info("Arrêt du bot")
