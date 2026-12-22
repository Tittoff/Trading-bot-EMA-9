def calculate_notional(equity: float, position_pct: float, leverage: float) -> float:
    if equity <= 0:
        raise ValueError("L'équité doit être positive")
    if not 0 < position_pct <= 100:
        raise ValueError("position_pct doit être compris entre 0 et 100")
    if leverage <= 0:
        raise ValueError("leverage doit être positif")
    return equity * (position_pct / 100) * leverage


def calculate_contracts(
    equity: float,
    price: float,
    contract_size: float,
    position_pct: float,
    leverage: float,
) -> float:
    if price <= 0:
        raise ValueError("Le prix doit être positif")
    if contract_size <= 0:
        raise ValueError("La taille de contrat doit être positive")
    notional = calculate_notional(equity, position_pct, leverage)
    return notional / (price * contract_size)
