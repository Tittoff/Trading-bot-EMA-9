# Trading Bot EMA 9

Bot de trading long/short pour les swaps perpetuels OKX en mode démo (OKX Demo Trading), basé sur le croisement du prix avec l'EMA 9.

## Stratégie

- Calcul de l'EMA 9 sur les clôtures des candles fermées.
- La clôture passe au-dessus de l'EMA 9 : signal `long`.
- La clôture passe en dessous de l'EMA 9 : signal `short`.
- Au démarrage, l'historique sert uniquement à initialiser l'EMA ; aucun ordre n'est passé pour les signaux passés.
- Si une position opposée est ouverte, le bot la ferme avec un ordre `reduceOnly`, puis ouvre la position cible.
- Une position déjà dans la direction du signal est conservée.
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
    "position_pct": 100
  },
  "bot": {
    "poll_interval_sec": 5,
    "dry_run": true,
    "max_candles": 100,
    "order_timeout_sec": 15
  }
}
```

`order_timeout_sec` limite le temps d'attente de la fermeture d'une position avant une inversion.

Par défaut, `dry_run` est `true` : le bot utilise les données publiques et affiche les signaux sans passer d'ordre ni demander de clé API.

Pour exécuter les ordres sur OKX Demo Trading, passer `dry_run` à `false` et définir les variables d'environnement avec une clé API créée dans l'espace de démonstration OKX :

```bash
export OKX_API_KEY="..."
export OKX_SECRET="..."
export OKX_PASSPHRASE="..."
```

Le bot active alors le mode simulé CCXT (`x-simulated-trading: 1`) et refuse de fonctionner si `demo_trading` est `false`.

## Exécution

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

## Tests

```bash
python -m unittest discover -s tests -v
```
