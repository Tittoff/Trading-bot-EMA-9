# Graphiques des backtests BTC daily

Période analysée : **31/03/2013 au 21/12/2026**, 5 014 candles daily clôturées. Source Bitfinex, avec 7 jours d'août 2016 complétés par Bitstamp.

Les graphiques du haut affichent la valeur du portefeuille en **échelle logarithmique**. Les graphiques du bas affichent le drawdown :

```text
drawdown = (plus haut historique du portefeuille - valeur courante) / plus haut historique × 100
```

Hypothèses : capital initial de 10 000 $, levier 2, signal à la clôture exécuté à l'ouverture de J+1, aucune inversion automatique. Les résultats excluent le funding et le slippage.

## EMA 50

![Valeur du portefeuille EMA 50 et drawdown](ema50_portfolio_drawdown.png)

- Capital final : **290 679 $**
- Rendement total : **+2 806,8 %**
- CAGR : **27,8 %**
- Drawdown maximal : **99,2 %**

## EMA 100

![Valeur du portefeuille EMA 100 et drawdown](ema100_portfolio_drawdown.png)

- Capital final : **40 877 $**
- Rendement total : **+308,8 %**
- CAGR : **10,8 %**
- Drawdown maximal : **98,6 %**

## Comparaison EMA 50 / EMA 100

![Comparaison des valeurs des portefeuilles et des drawdowns](ema50_ema100_comparison.png)

Avec 0,10 % de frais taker par ordre, les capitales finales deviennent **219 190 $** pour EMA 50 et **34 757 $** pour EMA 100.
