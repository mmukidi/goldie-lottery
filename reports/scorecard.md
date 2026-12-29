# Scorecard

Logged lines compared with the draws that actually happened. This is a record, not evidence that the next draw can be predicted. Every combination of a given game has the same odds. A result is treated as chance unless it clears **z >= 3.2**. That bar is corrected for the 36 z-scores on this card: the best of many scores clears a single-test bar by luck far more often than one score does.

White-ball chance is **25/69** for Powerball and **25/70** for Mega Millions (five picked numbers times five winning numbers, over the pool). The special ball hits with chance **1/26** and **1/24**. z uses the hypergeometric variance for white matches and the binomial variance for the special ball. White ranges are central 95% chance bands from the hypergeometric convolution. Special rates use exact 95% binomial intervals. Small samples are inconclusive.

Base prizes only. Power Play is not part of the $2 Powerball line. The Mega Millions $5 ticket includes a 2x-10x multiplier that is not in the draw feed, so it is not applied. Jackpots have no fixed base amount and are counted separately from the dollar total.

## Data

- **Powerball:** latest draw 2026-12-28, current through the last expected draw 2026-12-28.
- **Mega Millions:** latest draw 2026-12-25, current through the last expected draw 2026-12-25.

## By strategy

| Game | Strategy | Draws | White hits | Special ball | Prize vs cost | Best so far |
|---|---|---:|---|---|---|---|
| Powerball | Pattern match | 6 | 0.17 vs 0.36, z=-0.85, chance band 0.00 to 0.83 | 0/6 (0.0%) CI 0.0%–45.9% vs 3.9%, z=-0.49 | $0 vs $12 | 1 white(s), special miss, $0 on 2026-12-16 |
| Powerball | Consensus vote | 5 | 0.80 vs 0.36, z=+1.74, chance band 0.00 to 1.00 | 0/5 (0.0%) CI 0.0%–52.2% vs 3.9%, z=-0.45 | $0 vs $10 | 2 white(s), special miss, $0 on 2026-12-23 |
| Powerball | Formula (frequency + due + hot) | 11 | 0.18 vs 0.36, z=-1.06, chance band 0.09 to 0.73 | 1/11 (9.1%) CI 0.2%–41.3% vs 3.9%, z=+0.90 | $4 vs $22 | 1 white(s), special miss, $0 on 2026-12-12 |
| Powerball | Balanced profile | 11 | 0.45 vs 0.36, z=+0.54, chance band 0.09 to 0.73 | 0/11 (0.0%) CI 0.0%–28.5% vs 3.9%, z=-0.66 | $0 vs $22 | 1 white(s), special miss, $0 on 2026-12-07 |
| Powerball | Overdue gaps | 11 | 0.18 vs 0.36, z=-1.06, chance band 0.09 to 0.73 | 0/11 (0.0%) CI 0.0%–28.5% vs 3.9%, z=-0.66 | $0 vs $22 | 1 white(s), special miss, $0 on 2026-12-21 |
| Powerball | Hot streak (fast decay) | 11 | 0.27 vs 0.36, z=-0.53, chance band 0.09 to 0.73 | 0/11 (0.0%) CI 0.0%–28.5% vs 3.9%, z=-0.66 | $0 vs $22 | 1 white(s), special miss, $0 on 2026-12-12 |
| Powerball | Pair affinity | 11 | 0.18 vs 0.36, z=-1.06, chance band 0.09 to 0.73 | 1/11 (9.1%) CI 0.2%–41.3% vs 3.9%, z=+0.90 | $4 vs $22 | 1 white(s), special miss, $0 on 2026-12-26 |
| Powerball | Adaptive (self-tuning) | 10 | 0.10 vs 0.36, z=-1.48, chance band 0.10 to 0.70 | 0/10 (0.0%) CI 0.0%–30.8% vs 3.9%, z=-0.63 | $0 vs $20 | 1 white(s), special miss, $0 on 2026-12-19 |
| Powerball | Random quick pick (control) | 6 | 0.33 vs 0.36, z=-0.13, chance band 0.00 to 0.83 | 1/6 (16.7%) CI 0.4%–64.1% vs 3.9%, z=+1.63 | $4 vs $12 | 1 white(s), special miss, $0 on 2026-12-21 |
| Mega Millions | Pattern match | 3 | 0.00 vs 0.36, z=-1.11, chance band 0.00 to 1.00 | 0/3 (0.0%) CI 0.0%–70.8% vs 4.2%, z=-0.36 | $0 vs $15 | 0 white(s), special miss, $0 on 2026-12-18 |
| Mega Millions | Consensus vote | 3 | 0.67 vs 0.36, z=+0.96, chance band 0.00 to 1.00 | 0/3 (0.0%) CI 0.0%–70.8% vs 4.2%, z=-0.36 | $0 vs $15 | 1 white(s), special miss, $0 on 2026-12-22 |
| Mega Millions | Formula (frequency + due + hot) | 7 | 0.29 vs 0.36, z=-0.34, chance band 0.00 to 0.86 | 0/7 (0.0%) CI 0.0%–41.0% vs 4.2%, z=-0.55 | $0 vs $35 | 1 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Balanced profile | 7 | 0.29 vs 0.36, z=-0.34, chance band 0.00 to 0.86 | 0/7 (0.0%) CI 0.0%–41.0% vs 4.2%, z=-0.55 | $0 vs $35 | 1 white(s), special miss, $0 on 2026-12-15 |
| Mega Millions | Overdue gaps | 7 | 0.57 vs 0.36, z=+1.01, chance band 0.00 to 0.86 | 0/7 (0.0%) CI 0.0%–41.0% vs 4.2%, z=-0.55 | $0 vs $35 | 1 white(s), special miss, $0 on 2026-10-20 |
| Mega Millions | Hot streak (fast decay) | 7 | 0.57 vs 0.36, z=+1.01, chance band 0.00 to 0.86 | 0/7 (0.0%) CI 0.0%–41.0% vs 4.2%, z=-0.55 | $0 vs $35 | 2 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Pair affinity | 7 | 0.14 vs 0.36, z=-1.01, chance band 0.00 to 0.86 | 1/7 (14.3%) CI 0.4%–57.9% vs 4.2%, z=+1.34 | $5 vs $35 | 1 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Adaptive (self-tuning) | 6 | 0.50 vs 0.36, z=+0.63, chance band 0.00 to 0.83 | 0/6 (0.0%) CI 0.0%–45.9% vs 4.2%, z=-0.51 | $0 vs $30 | 1 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Random quick pick (control) | 3 | 0.00 vs 0.36, z=-1.11, chance band 0.00 to 1.00 | 0/3 (0.0%) CI 0.0%–70.8% vs 4.2%, z=-0.36 | $0 vs $15 | 0 white(s), special miss, $0 on 2026-12-18 |

Hypothetical cost of all experiments, including controls: **$17** in base prizes against **$414** in ticket cost.
The largest |z| on this card is **1.74**, under the 3.2 bar. That is what chance looks like on this sample.

## Closest strategies

Closeness (0-100) has two parts. **Numbers** (0-60): exact matches, near misses (off by one) and the bonus ball. **Shape** (0-40): the odd/even and low/high split, the sum and the decades of the winning numbers. Only the number part can show a strategy beating luck; shape points come from building typical-looking lines, which every Goldie strategy does.

### Powerball

Random line: numbers 6.62, shape 20.59 for a random line of typical shape (total 27.31).

| Rank | Strategy | Draws | Total | Numbers | Shape | Last 10 | Best | Numbers vs luck |
|---:|---|---:|---:|---:|---:|---:|---|---|
| 1 | Consensus vote | 5 | 30.5 | 12 | 18.5 | 30.5 | 41.6 on 2026-12-23 (6 21 55 57 64 + 14) | fits chance (z +1.95) |
| 2 | Balanced profile | 11 | 27.4 | 6.6 | 20.7 | 28.1 | 40.4 on 2026-12-07 (3 18 36 57 64 + 14) | fits chance (z +0.01) |
| 3 | Hot streak (fast decay) | 11 | 26.5 | 6 | 20.5 | 26.9 | 40.5 on 2026-12-12 (1 19 38 60 68 + 19) | fits chance (z -0.33) |
| 4 | Formula (frequency + due + hot) | 11 | 24.4 | 6 | 18.4 | 25.4 | 39.9 on 2026-12-26 (5 28 36 63 64 + 3) | fits chance (z -0.33) |
| 5 | Overdue gaps | 11 | 24.0 | 6 | 18.0 | 25.2 | 38.7 on 2026-12-07 (10 20 30 59 63 + 26) | fits chance (z -0.33) |
| 6 | Adaptive (self-tuning) | 10 | 23.9 | 3.8 | 20.1 | 23.9 | 38.1 on 2026-12-14 (3 21 42 44 58 + 23) | fits chance (z -1.45) |
| 7 | Random quick pick (control) | 6 | 22.9 | 7.5 | 15.4 | 22.9 | 39.6 on 2026-12-19 (49 53 56 57 69 + 25) | fits chance (z +0.35) |
| 8 | Pair affinity | 11 | 21.7 | 5.3 | 16.5 | 21.7 | 31.0 on 2026-12-16 (13 14 16 41 65 + 3) | fits chance (z -0.72) |
| 9 | Pattern match | 6 | 19.1 | 2.8 | 16.2 | 19.1 | 28.5 on 2026-12-16 (1 19 44 51 60 + 19) | fits chance (z -1.50) |

### Mega Millions

Random line: numbers 6.59, shape 20.65 for a random line of typical shape (total 27.29).

| Rank | Strategy | Draws | Total | Numbers | Shape | Last 10 | Best | Numbers vs luck |
|---:|---|---:|---:|---:|---:|---:|---|---|
| 1 | Consensus vote | 3 | 37.5 | 13 | 24.5 | 37.5 | 54.0 on 2026-12-25 (2 26 30 43 63 + 12) | fits chance (z +1.81) |
| 2 | Balanced profile | 7 | 32.6 | 6.1 | 26.4 | 32.6 | 39.9 on 2026-12-25 (3 19 40 52 62 + 17) | fits chance (z -0.19) |
| 3 | Pair affinity | 7 | 32.3 | 6.9 | 25.4 | 32.3 | 47.1 on 2026-12-15 (5 13 25 52 68 + 6) | fits chance (z +0.12) |
| 4 | Hot streak (fast decay) | 7 | 30.8 | 8 | 22.8 | 30.8 | 49.1 on 2026-12-11 (10 33 42 45 49 + 21) | fits chance (z +0.61) |
| 5 | Pattern match | 3 | 28.9 | 6.3 | 22.6 | 28.9 | 38.0 on 2026-12-25 (10 17 33 48 50 + 13) | fits chance (z -0.07) |
| 6 | Overdue gaps | 7 | 28.8 | 8 | 20.8 | 28.8 | 37.8 on 2026-12-15 (1 9 47 50 60 + 9) | fits chance (z +0.61) |
| 7 | Adaptive (self-tuning) | 6 | 26.1 | 7 | 19.1 | 26.1 | 36.3 on 2026-12-11 (20 33 36 39 69 + 12) | fits chance (z +0.16) |
| 8 | Formula (frequency + due + hot) | 7 | 23.8 | 5.1 | 18.6 | 23.8 | 35.0 on 2026-12-25 (5 34 36 42 47 + 3) | fits chance (z -0.62) |
| 9 | Random quick pick (control) | 3 | 21.9 | 5 | 16.9 | 21.9 | 30.9 on 2026-12-22 (2 16 28 39 65 + 13) | fits chance (z -0.45) |

## What we missed

### Powerball 2026-12-28

Winning numbers: **12 39 40 43 53** + Powerball **18**.
Closest logged lines tied at 1 white hit(s) and a special-ball miss: Overdue gaps, Pair affinity.
Winning white balls no logged strategy picked: **12 39 43**.
No logged line had Powerball 18.

Where those winning white balls sat in the history *before* this draw (365-day window, current matrix). Buckets are labels for this report, not a change to the picker. Formula rank 1 is the top of the default frequency/due/hot score.

| Ball | Bucket | Half | Decade | Formula rank | z freq | z due | z hot | Picked by any line |
|---:|---|---|---|---:|---:|---:|---:|---|
| 12 | cold | low | 10s | 66 | -1.35 | -0.72 | -0.63 | no |
| 39 | cold | high | 30s | 69 | -1.97 | -0.20 | -1.23 | no |
| 40 | mid-frequency | high | 30s | 34 | +0.22 | -1.06 | +0.45 | yes |
| 43 | cold | high | 40s | 56 | -0.72 | +0.06 | -0.77 | no |
| 53 | overdue | high | 50s | 48 | -0.41 | +0.83 | -1.27 | yes |

### Mega Millions 2026-12-25

Winning numbers: **03 18 30 42 65** + Mega Ball **06**.
Closest logged lines tied at 1 white hit(s) and a special-ball miss: Consensus vote, Formula (frequency + due + hot), Balanced profile.
Winning white balls no logged strategy picked: **18 65**.
No logged line had Mega Ball 06.

Where those winning white balls sat in the history *before* this draw (365-day window, current matrix). Buckets are labels for this report, not a change to the picker. Formula rank 1 is the top of the default frequency/due/hot score.

| Ball | Bucket | Half | Decade | Formula rank | z freq | z due | z hot | Picked by any line |
|---:|---|---|---|---:|---:|---:|---:|---|
| 03 | mid-frequency | low | 0s | 37 | -0.18 | -0.21 | +0.11 | yes |
| 18 | mid-frequency | low | 10s | 35 | +0.24 | -0.45 | -0.06 | no |
| 30 | frequent | low | 20s | 6 | +1.92 | -0.04 | +0.51 | yes |
| 42 | hot | high | 40s | 12 | +1.08 | -0.70 | +0.83 | yes |
| 65 | cold | high | 60s | 62 | -1.02 | -0.04 | -0.86 | no |

## What to try next time

Do not retune off the last draw. The adaptive strategy already replays earlier draws, searches a small weight grid, and adopts a change only when it beats the default by **z >= 3.01** (corrected for the 38 settings it tries). Logged hits and misses are not an extra training set. If the note below keeps the default, that is the result, not a placeholder.

- **Powerball:** white balls: no setting beat the default by a reliable margin (best of 38 settings looked like z=2.53, needs 3.01); winners ranked in top 51.9% on average; random = 50% | bonus ball: no setting beat the default by a reliable margin (best of 38 settings looked like z=1.96, needs 3.01); winners ranked in top 53.7% on average; random = 50%
- **Mega Millions:** white balls: no setting beat the default by a reliable margin (best of 38 settings looked like z=2.60, needs 3.01); winners ranked in top 51.0% on average; random = 50% | bonus ball: no setting beat the default by a reliable margin (best of 38 settings looked like z=0.65, needs 3.01); winners ranked in top 50.4% on average; random = 50%

On the latest scored draw for each game, the winning balls that nobody picked are spread across the buckets in the table above. One draw's hot or overdue labels are not a reason to add a rule. A cluster would still have to clear the z >= 3.01 bar on the walk-forward tuner before any weight moved.

## Waiting on a draw

| Game | Draw | Strategy | Whites | Special |
|---|---|---|---|---:|
| Mega Millions | 2026-12-29 | Pattern match | 10 29 33 40 48 | 13 |
| Mega Millions | 2026-12-29 | Consensus vote | 17 26 34 36 43 | 12 |
| Mega Millions | 2026-12-29 | Formula (frequency + due + hot) | 2 18 47 51 63 | 6 |
| Mega Millions | 2026-12-29 | Balanced profile | 3 16 38 55 62 | 17 |
| Mega Millions | 2026-12-29 | Overdue gaps | 1 12 39 54 69 | 9 |
| Mega Millions | 2026-12-29 | Hot streak (fast decay) | 19 32 45 50 58 | 1 |
| Mega Millions | 2026-12-29 | Pair affinity | 5 22 25 52 57 | 21 |
| Mega Millions | 2026-12-29 | Adaptive (self-tuning) | 13 30 42 49 68 | 16 |
| Mega Millions | 2026-12-29 | Random quick pick (control) | 16 18 26 41 52 | 8 |
| Powerball | 2026-12-30 | Pattern match | 1 19 40 55 60 | 19 |
| Powerball | 2026-12-30 | Consensus vote | 3 21 42 44 51 | 14 |
| Powerball | 2026-12-30 | Formula (frequency + due + hot) | 5 18 56 59 64 | 3 |
| Powerball | 2026-12-30 | Balanced profile | 8 17 36 50 65 | 12 |
| Powerball | 2026-12-30 | Overdue gaps | 14 20 30 37 61 | 26 |
| Powerball | 2026-12-30 | Hot streak (fast decay) | 12 28 39 43 66 | 25 |
| Powerball | 2026-12-30 | Pair affinity | 13 16 41 45 48 | 13 |
| Powerball | 2026-12-30 | Adaptive (self-tuning) | 4 6 57 58 63 | 23 |
| Powerball | 2026-12-30 | Random quick pick (control) | 8 22 32 46 49 | 18 |
