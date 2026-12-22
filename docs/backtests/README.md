# Graphiques des backtests BTC daily

Période analysée : **01/01/2021 au 21/12/2026**, **2 181 candles daily clôturées**. Source Bitfinex BTC/USD via CCXT.

Les graphiques du haut affichent la valeur du portefeuille en **échelle logarithmique**. Les graphiques du bas affichent le drawdown :

```text
drawdown = (plus haut historique du portefeuille - valeur courante) / plus haut historique × 100
```

Hypothèses : capital initial de 10 000 $, levier 2, signal à la clôture exécuté à l'ouverture de J+1, aucune inversion automatique. Les résultats excluent le funding et le slippage.

## EMA 50

![Valeur du portefeuille EMA 50 et drawdown depuis 2021](ema50_portfolio_drawdown.png)

- Capital final : **3 759 $**
- Rendement total : **−62,4 %**
- CAGR : **−15,1 %**
- Drawdown maximal : **93,9 %**
- Entrées / sorties : **34 / 33**

## EMA 100

![Valeur du portefeuille EMA 100 et drawdown depuis 2021](ema100_portfolio_drawdown.png)

- Capital final : **647 $**
- Rendement total : **−93,5 %**
- CAGR : **−36,8 %**
- Drawdown maximal : **95,4 %**
- Entrées / sorties : **21 / 20**

## Sans filtre de tendance

- Capital final : **753 $**
- Rendement total : **−92,5 %**
- CAGR : **−35,1 %**
- Drawdown maximal : **96,6 %**
- Entrées / sorties : **207 / 207**

## Comparaison EMA 50 / EMA 100

![Comparaison des valeurs des portefeuilles et des drawdowns depuis 2021](ema50_ema100_comparison.png)

Avec 0,10 % de frais taker par ordre :

- EMA 50 : **3 288 $**, soit **−67,1 %**
- EMA 100 : **596 $**, soit **−94,0 %**
- Sans filtre : **329 $**, soit **−96,7 %**

Le buy & hold BTC sur la même période termine à **15 570 $**, soit **+55,7 %**, avec un drawdown maximal de **76,7 %**.
