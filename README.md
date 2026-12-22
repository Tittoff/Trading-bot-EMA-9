# Trading Bot EMA 9

Bot de trading long/short pour les swaps perpetuels OKX en mode démo (Trading de démonstration), basé sur le croisement du prix avec l'EMA 9.

## Stratégie

- Calcul de l'EMA 9 sur les clôtures de candles fermées.
- Croisement haussier de l'EMA 9 : signal `long`.
- Croisement baissier de l'EMA 9 : signal `short`.
- Si une position opposée est ouverte, le bot la ferme avec `reduceOnly`, puis ouvre la position cible.
- Une position déjà dans la direction du signal est conservée.
- Le leverage est configuré à 2 par défaut.
- La taille utilise 100 % de l'équité USDT comme marge : exposition notionnelle = équité USDT × leverage.

> Avec 100 % de l'équité comme marge et un leverage de 2, l'exposition est double et le risque de liquidation est élevé. Ce projet est prévu pour OKX Demo Trading, pas pour un compte réel.

## Configuration

Copier `config.example.json` vers `config.json` puis adapter les valeurs. Les identifiants ne sont jamais stockés dans le fichier :

```bash
export OKX_API_KEY="..."
export OKX_SECRET="..."
export OKX_PASSPHRASE="..."
```

Utiliser une clé API créée dans l'espace OKX Demo Trading. Le bot active le mode simulé CCXT (`x-simulated-trading: 1`).

Par défaut, `dry_run` est `true` : le bot calcule et affiche les signaux sans passer d'ordre. Passer `dry_run` à `false` pour exécuter les ordres sur le compte de démonstration.

## Exécution

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e .
cp config.example.json config.json
python -m trading_bot_ema9 --config config.json
```

## Tests

```bash
python -m unittest discover -s tests -v
```
