# Scorecard

Logged lines compared with the draws that actually happened. This is a record, not evidence that the next draw can be predicted. Every combination of a given game has the same odds. A result is treated as chance unless it clears **z >= 2.5**, the same bar the adaptive tuner uses before it changes a weight.

White-ball chance is **25/69** for Powerball and **25/70** for Mega Millions (five picked numbers times five winning numbers, over the pool). The special ball hits with chance **1/26** and **1/24**. z uses the hypergeometric variance for white matches and the binomial variance for the special ball. The 95% interval is a normal approximation; with only a few scored draws it is wide and can fall outside the possible range.

Base prizes only. Power Play is not part of the $2 Powerball line. The Mega Millions $5 ticket includes a 2x-10x multiplier that is not in the draw feed, so it is not applied. Jackpots have no fixed base amount and are counted separately from the dollar total.

## Data

- **Powerball:** latest draw 2026-12-07, current through the last expected draw 2026-12-07.
- **Mega Millions:** latest draw 2026-12-08, current through the last expected draw 2026-12-08.

## By strategy

| Game | Strategy | Draws | White hits | Special ball | Prize vs cost | Best so far |
|---|---|---:|---|---|---|---|
| Powerball | Formula (frequency + due + hot) | 2 | 0.00 vs 0.36, z=-0.91, CI -0.78 to 0.78 | 0/2 (0.0%) vs 3.9%, z=-0.28 | $0 vs $4 | 0 white(s), special miss, $0 on 2026-10-17 |
| Powerball | Balanced profile | 2 | 0.50 vs 0.36, z=+0.35, CI -0.28 to 1.28 | 0/2 (0.0%) vs 3.9%, z=-0.28 | $0 vs $4 | 1 white(s), special miss, $0 on 2026-12-07 |
| Powerball | Overdue gaps | 2 | 0.00 vs 0.36, z=-0.91, CI -0.78 to 0.78 | 0/2 (0.0%) vs 3.9%, z=-0.28 | $0 vs $4 | 0 white(s), special miss, $0 on 2026-10-17 |
| Powerball | Hot streak (fast decay) | 2 | 0.00 vs 0.36, z=-0.91, CI -0.78 to 0.78 | 0/2 (0.0%) vs 3.9%, z=-0.28 | $0 vs $4 | 0 white(s), special miss, $0 on 2026-10-17 |
| Powerball | Pair affinity | 2 | 0.00 vs 0.36, z=-0.91, CI -0.78 to 0.78 | 0/2 (0.0%) vs 3.9%, z=-0.28 | $0 vs $4 | 0 white(s), special miss, $0 on 2026-10-17 |
| Powerball | Adaptive (self-tuning) | 1 | 0.00 vs 0.36, z=-0.64, CI -1.10 to 1.10 | 0/1 (0.0%) vs 3.9%, z=-0.20 | $0 vs $2 | 0 white(s), special miss, $0 on 2026-12-07 |
| Mega Millions | Formula (frequency + due + hot) | 2 | 0.00 vs 0.36, z=-0.90, CI -0.77 to 0.77 | 0/2 (0.0%) vs 4.2%, z=-0.29 | $0 vs $10 | 0 white(s), special miss, $0 on 2026-10-20 |
| Mega Millions | Balanced profile | 2 | 0.00 vs 0.36, z=-0.90, CI -0.77 to 0.77 | 0/2 (0.0%) vs 4.2%, z=-0.29 | $0 vs $10 | 0 white(s), special miss, $0 on 2026-10-20 |
| Mega Millions | Overdue gaps | 2 | 0.50 vs 0.36, z=+0.36, CI -0.27 to 1.27 | 0/2 (0.0%) vs 4.2%, z=-0.29 | $0 vs $10 | 1 white(s), special miss, $0 on 2026-10-20 |
| Mega Millions | Hot streak (fast decay) | 2 | 0.00 vs 0.36, z=-0.90, CI -0.77 to 0.77 | 0/2 (0.0%) vs 4.2%, z=-0.29 | $0 vs $10 | 0 white(s), special miss, $0 on 2026-10-20 |
| Mega Millions | Pair affinity | 2 | 0.00 vs 0.36, z=-0.90, CI -0.77 to 0.77 | 0/2 (0.0%) vs 4.2%, z=-0.29 | $0 vs $10 | 0 white(s), special miss, $0 on 2026-10-20 |
| Mega Millions | Adaptive (self-tuning) | 1 | 0.00 vs 0.36, z=-0.64, CI -1.10 to 1.10 | 0/1 (0.0%) vs 4.2%, z=-0.21 | $0 vs $5 | 0 white(s), special miss, $0 on 2026-12-08 |

Across every scored line: **$0** in base prizes against **$77** in ticket cost.
The largest |z| on this card is **0.91**, under the 2.5 bar. That is what chance looks like on this sample.

## What we missed

### Powerball 2026-12-07

Winning numbers: **03 06 19 60 69** + Powerball **19**.
Closest logged line: **Balanced profile** with 1 white hit(s) and a special-ball miss.
Winning white balls no logged strategy picked: **06 19 60 69**.
No logged line had Powerball 19.

Where those winning white balls sat in the history *before* this draw (365-day window, current matrix). Buckets are labels for this report, not a change to the picker. Formula rank 1 is the top of the default frequency/due/hot score.

| Ball | Bucket | Half | Decade | Formula rank | z freq | z due | z hot | Picked by any line |
|---:|---|---|---|---:|---:|---:|---:|---|
| 03 | hot | low | 0s | 11 | +1.50 | -1.15 | +1.12 | yes |
| 06 | overdue | low | 0s | 26 | +0.22 | +1.58 | -1.11 | no |
| 19 | mid-frequency | low | 10s | 30 | -0.10 | +0.61 | -0.42 | no |
| 60 | mid-frequency | high | 50s | 35 | +0.22 | -0.37 | -0.32 | no |
| 69 | cold | high | 60s | 61 | -1.06 | -0.37 | -0.32 | no |

### Mega Millions 2026-12-08

Winning numbers: **29 32 42 45 57** + Mega Ball **15**.
Closest logged lines tied at 0 white hit(s) and a special-ball miss: Formula (frequency + due + hot), Balanced profile, Overdue gaps, Hot streak (fast decay), Pair affinity, Adaptive (self-tuning).
Winning white balls no logged strategy picked: **29 32 42 45 57**.
No logged line had Mega Ball 15.

Where those winning white balls sat in the history *before* this draw (365-day window, current matrix). Buckets are labels for this report, not a change to the picker. Formula rank 1 is the top of the default frequency/due/hot score.

| Ball | Bucket | Half | Decade | Formula rank | z freq | z due | z hot | Picked by any line |
|---:|---|---|---|---:|---:|---:|---:|---|
| 29 | cold | low | 20s | 69 | -1.92 | -0.90 | -0.54 | no |
| 32 | cold | low | 30s | 56 | -0.62 | -0.64 | -0.05 | no |
| 42 | frequent | high | 40s | 24 | +0.68 | -0.73 | +0.39 | no |
| 45 | cold | high | 40s | 61 | -1.05 | -0.73 | -0.04 | no |
| 57 | hot | high | 50s | 31 | -0.19 | -0.47 | +0.79 | no |

## What to try next time

Do not retune off the last draw. The adaptive strategy already replays earlier draws, searches a small weight grid, and adopts a change only when it beats the default by **z >= 2.5**. Logged hits and misses are not an extra training set. If the note below keeps the default, that is the result, not a placeholder.

- **Powerball:** white balls: no setting beat the default by a reliable margin (best looked like z=2.3, needs 2.5); winners ranked in top 50.9% on average; random = 50% | bonus ball: no setting beat the default by a reliable margin (best looked like z=1.7, needs 2.5); winners ranked in top 52.5% on average; random = 50%
- **Mega Millions:** white balls: adopted weights freq 0.25/due 0.50/hot 0.25, half-life 8 (winners ranked in top 48.3% vs 51.8% default) | bonus ball: no setting beat the default by a reliable margin (best looked like z=0.8, needs 2.5); winners ranked in top 48.6% on average; random = 50%

On the latest scored draw for each game, the winning balls that nobody picked are spread across the buckets in the table above. One draw's hot or overdue labels are not a reason to add a rule. A cluster would still have to clear the z >= 2.5 bar on the walk-forward tuner before any weight moved.

## Waiting on a draw

| Game | Draw | Strategy | Whites | Special |
|---|---|---|---|---:|
| Powerball | 2026-12-09 | Formula (frequency + due + hot) | 3 21 42 44 58 | 23 |
| Powerball | 2026-12-09 | Balanced profile | 3 18 36 57 64 | 14 |
| Powerball | 2026-12-09 | Overdue gaps | 10 20 30 59 63 | 26 |
| Powerball | 2026-12-09 | Hot streak (fast decay) | 1 3 44 51 68 | 19 |
| Powerball | 2026-12-09 | Pair affinity | 14 18 21 51 56 | 14 |
| Powerball | 2026-12-09 | Adaptive (self-tuning) | 3 21 42 44 58 | 23 |
| Mega Millions | 2026-12-11 | Formula (frequency + due + hot) | 10 30 48 49 51 | 12 |
| Mega Millions | 2026-12-11 | Balanced profile | 13 30 36 49 51 | 12 |
| Mega Millions | 2026-12-11 | Overdue gaps | 1 20 39 60 69 | 9 |
| Mega Millions | 2026-12-11 | Hot streak (fast decay) | 10 33 42 45 49 | 21 |
| Mega Millions | 2026-12-11 | Pair affinity | 10 34 48 49 59 | 12 |
| Mega Millions | 2026-12-11 | Adaptive (self-tuning) | 20 33 36 39 69 | 12 |
