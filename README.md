# Trading Bot EMA 9

Bot de trading long/short pour les swaps perpetuels OKX en mode démo (OKX Demo Trading), basé sur le croisement du prix avec l'EMA 9 et un filtre de tendance EMA 50 ou EMA 100.

## Stratégie

- Calcul de l'EMA 9 sur les clôtures des candles fermées.
- Signal `long` uniquement si la clôture croise au-dessus de l'EMA 9 **et** si le prix est au-dessus de l'EMA de tendance.
- Signal `short` uniquement si la clôture croise en dessous de l'EMA 9 **et** si le prix est en dessous de l'EMA de tendance.
- L'EMA de tendance est configurable avec `trend_ema_period` : `50`, `100`, ou `null` pour désactiver le filtre.
- Il n'y a **pas d'inversion automatique** : si le signal est opposé à la position ouverte, le bot ferme la position avec `reduceOnly` et reste flat.
- Une nouvelle position ne s'ouvre que lorsque le bot est flat et qu'un signal valide apparaît.
- Au démarrage, l'historique sert uniquement à initialiser les EMA ; aucun ordre n'est passé pour les signaux passés.
- Le mode de position OKX est `one_way` (`net`) et le margin mode est `cross`.
- Le leverage est configuré à 2 par défaut.

## Dimensionnement

La configuration utilise 100 % de l'équité USDT comme marge :

```text
notionnel = équité USDT × position_pct / 100 × leverage
quantité de contrats = notionnel / (prix × taille du contrat)
```

Avec les valeurs par défaut (`position_pct = 100`, `leverage = 2`), l'exposition notionnelle est donc deux fois l'équité USDT. La quantité est arrondie selon la précision du contrat OKX.

> Avec 100 % de l'équité comme marge et un leverage de 2, le risque de liquidation est élevé. Ce projet est prévu pour OKX Demo Trading, pas pour un compte réel.

## Configuration

Copier `config.example.json` vers `config.json` puis adapter les valeurs. Le fichier `config.json` est ignoré par Git.

```json
{
  "exchange": {
    "id": "okx",
    "demo_trading": true
  },
  "market": {
    "symbol": "BTC/USDT:USDT",
    "timeframe": "1m",
    "margin_mode": "cross",
    "position_mode": "one_way"
  },
  "strategy": {
    "ema_period": 9,
    "leverage": 2,
    "position_pct": 100,
    "trend_ema_period": 50
  },
  "bot": {
    "poll_interval_sec": 5,
    "dry_run": true,
    "max_candles": 200,
    "order_timeout_sec": 15
  }
}
```

`order_timeout_sec` limite le temps d'attente de la fermeture d'une position avant de rester flat. `max_candles` doit être suffisant pour initialiser l'EMA 9 et l'EMA de tendance.

Par défaut, `dry_run` est `true` : le bot utilise les données publiques et affiche les signaux sans passer d'ordre ni demander de clé API.

Pour exécuter les ordres sur OKX Demo Trading, passer `dry_run` à `false` et définir les variables d'environnement avec une clé API créée dans l'espace de démonstration OKX :

```bash
export OKX_API_KEY="..."
export OKX_SECRET="..."
export OKX_PASSPHRASE="..."
```

Le bot active alors le mode simulé CCXT (`x-simulated-trading: 1`) et refuse de fonctionner si `demo_trading` est `false`.

## Exécution du bot

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e .
cp config.example.json config.json
python -m trading_bot_ema9 --config config.json
```

Pour exécuter un seul cycle :

```bash
python -m trading_bot_ema9 --config config.json --once
```

## Backtest

Le backtest accepte un fichier JSON contenant une liste de candles au format CCXT :

```json
[[1704067200000, 42000, 42500, 41800, 42300, 12.5]]
```

Il accepte aussi un objet avec une clé `candles`. Le signal est calculé sur la clôture J et exécuté à l'ouverture de J+1. Le résultat inclut les performances, le drawdown, le Sharpe, les entrées/sorties, les rendements annuels et une comparaison buy & hold.

```bash
python -m trading_bot_ema9.backtest --config config.json --input candles.json --trend-ema-period 50
python -m trading_bot_ema9.backtest --config config.json --input candles.json --trend-ema-period 100
python -m trading_bot_ema9.backtest --config config.json --input candles.json --no-trend-filter --fee-rate 0.001
```

`--fee-rate` représente des frais taker hypothétiques par ordre. Sans option, les frais sont nuls.

Les graphiques de valeur des portefeuilles et de drawdowns EMA 50/EMA 100 sont disponibles dans [docs/backtests](docs/backtests/README.md).

## Tests

```bash
python -m unittest discover -s tests -v
```
