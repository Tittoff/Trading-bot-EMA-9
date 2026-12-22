import argparse
import json
import math
import statistics
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path

from .config import AppConfig, load_config
from .strategy import Ema9Strategy

DAY_MS = 86400000


@dataclass
class BacktestResult:
    metrics: dict
    equity_curve: list[float]
    trades: list[dict]


def _date(timestamp: int) -> str:
    return datetime.fromtimestamp(timestamp / 1000, timezone.utc).date().isoformat()


def _max_drawdown(values: list[float], initial_equity: float) -> float:
    peak = initial_equity
    maximum = 0.0
    for value in values:
        peak = max(peak, value)
        if peak > 0:
            maximum = max(maximum, (peak - value) / peak)
    return maximum


def _sharpe(values: list[float]) -> float | None:
    returns = [
        values[index] / values[index - 1] - 1
        for index in range(1, len(values))
        if values[index - 1] > 0
    ]
    if len(returns) < 2 or statistics.pstdev(returns) == 0:
        return None
    return statistics.mean(returns) / statistics.pstdev(returns) * math.sqrt(365)


def _generate_signals(candles: list[list[float]], config: AppConfig):
    strategy = Ema9Strategy(
        config.strategy.ema_period,
        config.strategy.trend_ema_period,
    )
    signals = [None] * len(candles)
    strategy.prime([candles[0]])
    for index in range(1, len(candles)):
        signals[index] = strategy.update(candles[index])
    return signals


def run_backtest(
    candles: list[list[float]],
    config: AppConfig,
    initial_equity: float = 10000.0,
    fee_rate: float = 0.0,
) -> BacktestResult:
    if not candles:
        raise ValueError("Le backtest requiert au moins une candle")
    if initial_equity <= 0:
        raise ValueError("Le capital initial doit être positif")
    if fee_rate < 0:
        raise ValueError("Les frais ne peuvent pas être négatifs")
    ordered = sorted(candles, key=lambda candle: candle[0])
    effective_leverage = config.strategy.leverage * config.strategy.position_pct / 100
    if fee_rate * effective_leverage >= 1:
        raise ValueError("Les frais par ordre sont trop élevés")
    signals = _generate_signals(ordered, config)
    equity = initial_equity
    position = 0
    equity_curve = []
    sides = []
    trades = []
    liquidation_date = None
    for index, candle in enumerate(ordered):
        timestamp, open_price, high, low, close, volume = candle
        open_price = float(open_price)
        close = float(close)
        if index > 0:
            previous_open = float(ordered[index - 1][1])
            if position:
                equity *= 1 + effective_leverage * position * (open_price / previous_open - 1)
            if equity <= 0:
                equity = 0
                position = 0
                liquidation_date = _date(timestamp)
        target = position
        if index > 0 and signals[index - 1] is not None:
            signal_side = 1 if signals[index - 1].side == "long" else -1
            if position == 0:
                target = signal_side
            elif position != signal_side:
                target = 0
        if equity <= 0:
            target = 0
            position = 0
        elif target != position:
            old_position = position
            equity *= 1 - fee_rate * effective_leverage
            position = target
            trades.append({
                "date": _date(timestamp),
                "from": old_position,
                "to": position,
                "kind": "exit" if old_position else "entry",
                "price": open_price,
                "equity": equity,
            })
        if liquidation_date is not None:
            close_equity = 0
            position = 0
        elif position:
            close_equity = equity * (1 + effective_leverage * position * (close / open_price - 1))
            if close_equity <= 0:
                close_equity = 0
                equity = 0
                position = 0
                liquidation_date = _date(timestamp)
        else:
            close_equity = equity
        equity_curve.append(close_equity)
        sides.append(position)
        if liquidation_date is not None:
            break
    processed = ordered[:len(equity_curve)]
    final_equity = equity_curve[-1]
    years = max(
        (processed[-1][0] + DAY_MS - processed[0][0]) / 1000 / (365.25 * 86400),
        1 / 365.25,
    )
    cagr = (final_equity / initial_equity) ** (1 / years) - 1 if final_equity > 0 else -1
    year_end = {}
    for index, candle in enumerate(processed):
        year = datetime.fromtimestamp(candle[0] / 1000, timezone.utc).year
        year_end[year] = equity_curve[index]
    annual_returns = []
    previous_equity = initial_equity
    for year in sorted(year_end):
        value = year_end[year]
        annual_returns.append({
            "year": year,
            "return_pct": (value / previous_equity - 1) * 100,
        })
        previous_equity = value
    metrics = {
        "start": _date(processed[0][0]),
        "end": _date(processed[-1][0]),
        "candles": len(processed),
        "initial_equity": initial_equity,
        "final_equity": final_equity,
        "total_return_pct": (final_equity / initial_equity - 1) * 100,
        "cagr_pct": cagr * 100,
        "max_drawdown_pct": _max_drawdown(equity_curve, initial_equity) * 100,
        "sharpe": _sharpe(equity_curve),
        "entries": sum(trade["kind"] == "entry" for trade in trades),
        "exits": sum(trade["kind"] == "exit" for trade in trades),
        "long_days": sides.count(1),
        "short_days": sides.count(-1),
        "flat_days": sides.count(0),
        "liquidation_date": liquidation_date,
        "annual_returns": annual_returns,
    }
    return BacktestResult(metrics, equity_curve, trades)


def buy_and_hold_metrics(candles: list[list[float]], initial_equity: float = 10000.0) -> dict:
    if not candles:
        raise ValueError("Le buy & hold requiert au moins une candle")
    if initial_equity <= 0:
        raise ValueError("Le capital initial doit être positif")
    ordered = sorted(candles, key=lambda candle: candle[0])
    first_open = float(ordered[0][1])
    if first_open <= 0:
        raise ValueError("Le prix d'ouverture initial doit être positif")
    curve = [initial_equity * float(candle[4]) / first_open for candle in ordered]
    return {
        "start": _date(ordered[0][0]),
        "end": _date(ordered[-1][0]),
        "final_equity": curve[-1],
        "total_return_pct": (curve[-1] / initial_equity - 1) * 100,
        "max_drawdown_pct": _max_drawdown(curve, initial_equity) * 100,
    }


def _read_candles(path: str | Path) -> list[list[float]]:
    with Path(path).open(encoding="utf-8") as handle:
        payload = json.load(handle)
    if isinstance(payload, dict):
        payload = payload.get("candles")
    if not isinstance(payload, list):
        raise ValueError("Le fichier doit contenir une liste de candles ou une clé candles")
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description="Backtest de la stratégie EMA 9")
    parser.add_argument("--config", default="config.json", help="Chemin de la configuration JSON")
    parser.add_argument("--input", required=True, help="Fichier JSON de candles CCXT")
    parser.add_argument("--initial-equity", type=float, default=10000.0)
    parser.add_argument("--fee-rate", type=float, default=0.0, help="Frais taker par ordre")
    trend_group = parser.add_mutually_exclusive_group()
    trend_group.add_argument("--trend-ema-period", type=int)
    trend_group.add_argument("--no-trend-filter", action="store_true")
    args = parser.parse_args()
    config = load_config(args.config)
    if args.no_trend_filter:
        config = replace(config, strategy=replace(config.strategy, trend_ema_period=None))
    elif args.trend_ema_period is not None:
        config = replace(
            config,
            strategy=replace(config.strategy, trend_ema_period=args.trend_ema_period),
        )
    candles = _read_candles(args.input)
    result = run_backtest(
        candles,
        config,
        initial_equity=args.initial_equity,
        fee_rate=args.fee_rate,
    )
    output = {
        "strategy": result.metrics,
        "buy_and_hold": buy_and_hold_metrics(candles, args.initial_equity),
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
