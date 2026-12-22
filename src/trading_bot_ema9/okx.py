import os

from .config import AppConfig
from .models import PositionState
from .sizing import calculate_contracts


class OkxDemoExchange:
    def __init__(self, config: AppConfig) -> None:
        self.config = config
        self.symbol = config.market.symbol
        credentials = {}
        if not config.bot.dry_run:
            variables = {
                "apiKey": config.exchange.api_key_env,
                "secret": config.exchange.secret_env,
                "password": config.exchange.passphrase_env,
            }
            values = {name: os.environ.get(variable) for name, variable in variables.items()}
            missing = [variable for variable in variables.values() if not os.environ.get(variable)]
            if missing:
                raise RuntimeError(f"Variables d'environnement manquantes: {', '.join(missing)}")
            credentials = values
        import ccxt

        self.client = ccxt.okx({
            **credentials,
            "enableRateLimit": True,
            "options": {"defaultType": "swap"},
        })
        self.client.set_sandbox_mode(True)
        if self.client.headers.get("x-simulated-trading") != "1":
            raise RuntimeError("Le mode OKX Demo Trading n'a pas pu être activé")

    def configure(self) -> None:
        self.client.load_markets()
        market = self.client.market(self.symbol)
        if not market.get("swap") or not market.get("linear"):
            raise ValueError("Le symbole doit être un swap perpetuel linéaire USDT")
        if self.config.bot.dry_run:
            return
        self.client.set_position_mode(False, self.symbol)
        self.client.set_leverage(
            self.config.strategy.leverage,
            self.symbol,
            {"marginMode": self.config.market.margin_mode},
        )

    def get_closed_candles(self, limit: int) -> list[list[float]]:
        candles = self.client.fetch_ohlcv(
            self.symbol,
            self.config.market.timeframe,
            limit=limit + 1,
        )
        interval_ms = self.client.parse_timeframe(self.config.market.timeframe) * 1000
        now_ms = self.client.milliseconds()
        closed = [candle for candle in candles if candle[0] + interval_ms <= now_ms]
        return closed[-limit:]

    def fetch_position(self) -> PositionState | None:
        if self.config.bot.dry_run:
            return None
        positions = self.client.fetch_positions([self.symbol])
        for position in positions:
            if position.get("symbol") != self.symbol:
                continue
            contracts = abs(float(position.get("contracts") or 0))
            if contracts <= 0:
                continue
            side = position.get("side")
            if side not in {"long", "short"}:
                info = position.get("info") or {}
                pos_side = info.get("posSide")
                raw_pos = info.get("pos")
                if pos_side in {"long", "short"}:
                    side = pos_side
                elif raw_pos is not None and float(raw_pos) != 0:
                    side = "long" if float(raw_pos) > 0 else "short"
            if side in {"long", "short"}:
                return PositionState(side, contracts)
        return None

    def fetch_equity(self) -> float:
        balance = self.client.fetch_balance()
        info = balance.get("info") or {}
        data = info.get("data") or []
        details = (data[0].get("details") or []) if data else []
        for detail in details:
            if detail.get("ccy") == "USDT":
                value = detail.get("eq") or detail.get("cashBal")
                if value not in {None, ""}:
                    return float(str(value).strip())
        total = (balance.get("total") or {}).get("USDT")
        if total is None:
            raise RuntimeError("Impossible de déterminer l'équité USDT du compte")
        return float(total)

    def fetch_price(self) -> float:
        ticker = self.client.fetch_ticker(self.symbol)
        price = ticker.get("last")
        if price is None:
            raise RuntimeError("Le dernier prix du marché est indisponible")
        return float(price)

    def calculate_quantity(self, equity: float, price: float) -> float:
        market = self.client.market(self.symbol)
        contract_size = float(market.get("contractSize") or 1)
        raw_quantity = calculate_contracts(
            equity=equity,
            price=price,
            contract_size=contract_size,
            position_pct=self.config.strategy.position_pct,
            leverage=self.config.strategy.leverage,
        )
        quantity = float(self.client.amount_to_precision(self.symbol, raw_quantity))
        if quantity <= 0:
            raise ValueError("La taille calculée est inférieure à la précision du contrat")
        return quantity

    def _order_params(self, reduce_only: bool = False) -> dict:
        params = {
            "marginMode": self.config.market.margin_mode,
            "positionSide": "net",
            "hedged": False,
        }
        if reduce_only:
            params["reduceOnly"] = True
        return params

    def open_position(self, target: str, quantity: float) -> dict:
        if self.config.bot.dry_run:
            raise RuntimeError("Un ordre ne peut pas être passé en dry_run")
        if target not in {"long", "short"}:
            raise ValueError("Position cible invalide")
        side = "buy" if target == "long" else "sell"
        return self.client.create_order(
            self.symbol,
            "market",
            side,
            quantity,
            params=self._order_params(),
        )

    def close_position(self, position: PositionState) -> dict:
        if self.config.bot.dry_run:
            raise RuntimeError("Un ordre ne peut pas être passé en dry_run")
        if position.side not in {"long", "short"} or position.contracts <= 0:
            raise ValueError("Position à fermer invalide")
        side = "sell" if position.side == "long" else "buy"
        return self.client.create_order(
            self.symbol,
            "market",
            side,
            position.contracts,
            params=self._order_params(reduce_only=True),
        )
