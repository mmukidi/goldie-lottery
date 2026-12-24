# Scorecard

Logged lines compared with the draws that actually happened. This is a record, not evidence that the next draw can be predicted. Every combination of a given game has the same odds. A result is treated as chance unless it clears **z >= 3.2**. That bar is corrected for the 36 z-scores on this card: the best of many scores clears a single-test bar by luck far more often than one score does.

White-ball chance is **25/69** for Powerball and **25/70** for Mega Millions (five picked numbers times five winning numbers, over the pool). The special ball hits with chance **1/26** and **1/24**. z uses the hypergeometric variance for white matches and the binomial variance for the special ball. White ranges are central 95% chance bands from the hypergeometric convolution. Special rates use exact 95% binomial intervals. Small samples are inconclusive.

Base prizes only. Power Play is not part of the $2 Powerball line. The Mega Millions $5 ticket includes a 2x-10x multiplier that is not in the draw feed, so it is not applied. Jackpots have no fixed base amount and are counted separately from the dollar total.

## Data

- **Powerball:** latest draw 2026-12-23, current through the last expected draw 2026-12-23.
- **Mega Millions:** latest draw 2026-12-22, current through the last expected draw 2026-12-22.

## By strategy

| Game | Strategy | Draws | White hits | Special ball | Prize vs cost | Best so far |
|---|---|---:|---|---|---|---|
| Powerball | Pattern match | 4 | 0.25 vs 0.36, z=-0.40, chance band 0.00 to 1.00 | 0/4 (0.0%) CI 0.0%–60.2% vs 3.9%, z=-0.40 | $0 vs $8 | 1 white(s), special miss, $0 on 2026-12-16 |
| Powerball | Consensus vote | 3 | 1.00 vs 0.36, z=+1.96, chance band 0.00 to 1.00 | 0/3 (0.0%) CI 0.0%–70.8% vs 3.9%, z=-0.35 | $0 vs $6 | 2 white(s), special miss, $0 on 2026-12-23 |
| Powerball | Formula (frequency + due + hot) | 9 | 0.22 vs 0.36, z=-0.75, chance band 0.00 to 0.78 | 0/9 (0.0%) CI 0.0%–33.6% vs 3.9%, z=-0.60 | $0 vs $18 | 1 white(s), special miss, $0 on 2026-12-12 |
| Powerball | Balanced profile | 9 | 0.44 vs 0.36, z=+0.44, chance band 0.00 to 0.78 | 0/9 (0.0%) CI 0.0%–33.6% vs 3.9%, z=-0.60 | $0 vs $18 | 1 white(s), special miss, $0 on 2026-12-07 |
| Powerball | Overdue gaps | 9 | 0.11 vs 0.36, z=-1.34, chance band 0.00 to 0.78 | 0/9 (0.0%) CI 0.0%–33.6% vs 3.9%, z=-0.60 | $0 vs $18 | 1 white(s), special miss, $0 on 2026-12-21 |
| Powerball | Hot streak (fast decay) | 9 | 0.33 vs 0.36, z=-0.15, chance band 0.00 to 0.78 | 0/9 (0.0%) CI 0.0%–33.6% vs 3.9%, z=-0.60 | $0 vs $18 | 1 white(s), special miss, $0 on 2026-12-12 |
| Powerball | Pair affinity | 9 | 0.00 vs 0.36, z=-1.93, chance band 0.00 to 0.78 | 1/9 (11.1%) CI 0.3%–48.2% vs 3.9%, z=+1.13 | $4 vs $18 | 0 white(s), special hit, $4 on 2026-12-19 |
| Powerball | Adaptive (self-tuning) | 8 | 0.12 vs 0.36, z=-1.19, chance band 0.00 to 0.75 | 0/8 (0.0%) CI 0.0%–36.9% vs 3.9%, z=-0.57 | $0 vs $16 | 1 white(s), special miss, $0 on 2026-12-19 |
| Powerball | Random quick pick (control) | 4 | 0.50 vs 0.36, z=+0.49, chance band 0.00 to 1.00 | 1/4 (25.0%) CI 0.6%–80.6% vs 3.9%, z=+2.20 | $4 vs $8 | 1 white(s), special miss, $0 on 2026-12-21 |
| Mega Millions | Pattern match | 2 | 0.00 vs 0.36, z=-0.90, chance band 0.00 to 1.00 | 0/2 (0.0%) CI 0.0%–84.2% vs 4.2%, z=-0.29 | $0 vs $10 | 0 white(s), special miss, $0 on 2026-12-18 |
| Mega Millions | Consensus vote | 2 | 0.50 vs 0.36, z=+0.36, chance band 0.00 to 1.00 | 0/2 (0.0%) CI 0.0%–84.2% vs 4.2%, z=-0.29 | $0 vs $10 | 1 white(s), special miss, $0 on 2026-12-22 |
| Mega Millions | Formula (frequency + due + hot) | 6 | 0.17 vs 0.36, z=-0.83, chance band 0.00 to 0.83 | 0/6 (0.0%) CI 0.0%–45.9% vs 4.2%, z=-0.51 | $0 vs $30 | 1 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Balanced profile | 6 | 0.17 vs 0.36, z=-0.83, chance band 0.00 to 0.83 | 0/6 (0.0%) CI 0.0%–45.9% vs 4.2%, z=-0.51 | $0 vs $30 | 1 white(s), special miss, $0 on 2026-12-15 |
| Mega Millions | Overdue gaps | 6 | 0.67 vs 0.36, z=+1.36, chance band 0.00 to 0.83 | 0/6 (0.0%) CI 0.0%–45.9% vs 4.2%, z=-0.51 | $0 vs $30 | 1 white(s), special miss, $0 on 2026-10-20 |
| Mega Millions | Hot streak (fast decay) | 6 | 0.67 vs 0.36, z=+1.36, chance band 0.00 to 0.83 | 0/6 (0.0%) CI 0.0%–45.9% vs 4.2%, z=-0.51 | $0 vs $30 | 2 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Pair affinity | 6 | 0.17 vs 0.36, z=-0.83, chance band 0.00 to 0.83 | 1/6 (16.7%) CI 0.4%–64.1% vs 4.2%, z=+1.53 | $5 vs $30 | 1 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Adaptive (self-tuning) | 5 | 0.60 vs 0.36, z=+0.97, chance band 0.00 to 1.00 | 0/5 (0.0%) CI 0.0%–52.2% vs 4.2%, z=-0.47 | $0 vs $25 | 1 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Random quick pick (control) | 2 | 0.00 vs 0.36, z=-0.90, chance band 0.00 to 1.00 | 0/2 (0.0%) CI 0.0%–84.2% vs 4.2%, z=-0.29 | $0 vs $10 | 0 white(s), special miss, $0 on 2026-12-18 |

Hypothetical cost of all experiments, including controls: **$13** in base prizes against **$333** in ticket cost.
The largest |z| on this card is **2.20**, under the 3.2 bar. That is what chance looks like on this sample.

## Closest strategies

Closeness (0-100) has two parts. **Numbers** (0-60): exact matches, near misses (off by one) and the bonus ball. **Shape** (0-40): the odd/even and low/high split, the sum and the decades of the winning numbers. Only the number part can show a strategy beating luck; shape points come from building typical-looking lines, which every Goldie strategy does.

### Powerball

Random line: numbers 6.62, shape 20.59 for a random line of typical shape (total 27.31).

| Rank | Strategy | Draws | Total | Numbers | Shape | Last 10 | Best | Numbers vs luck |
|---:|---|---:|---:|---:|---:|---:|---|---|
| 1 | Consensus vote | 3 | 30.6 | 14 | 16.6 | 30.6 | 41.6 on 2026-12-23 (6 21 55 57 64 + 14) | fits chance (z +2.07) |
| 2 | Random quick pick (control) | 4 | 28.5 | 11.2 | 17.2 | 28.5 | 39.6 on 2026-12-19 (49 53 56 57 69 + 25) | fits chance (z +1.50) |
| 3 | Balanced profile | 9 | 28.0 | 7 | 21.0 | 28.0 | 40.4 on 2026-12-07 (3 18 36 57 64 + 14) | fits chance (z +0.18) |
| 4 | Hot streak (fast decay) | 9 | 27.9 | 6.4 | 21.5 | 27.9 | 40.5 on 2026-12-12 (1 19 38 60 68 + 19) | fits chance (z -0.09) |
| 5 | Adaptive (self-tuning) | 8 | 25.3 | 4.8 | 20.6 | 25.3 | 38.1 on 2026-12-14 (3 21 42 44 58 + 23) | fits chance (z -0.86) |
| 6 | Overdue gaps | 9 | 23.3 | 5.8 | 17.5 | 23.3 | 38.7 on 2026-12-07 (10 20 30 59 63 + 26) | fits chance (z -0.41) |
| 7 | Formula (frequency + due + hot) | 9 | 22.0 | 4.9 | 17.1 | 22.0 | 36.0 on 2026-12-14 (4 18 51 56 57 + 14) | fits chance (z -0.84) |
| 8 | Pair affinity | 9 | 21.7 | 4.2 | 17.5 | 21.7 | 31.0 on 2026-12-16 (13 14 16 41 65 + 3) | fits chance (z -1.17) |
| 9 | Pattern match | 4 | 20.1 | 3.5 | 16.6 | 20.1 | 28.5 on 2026-12-16 (1 19 44 51 60 + 19) | fits chance (z -1.01) |

### Mega Millions

Random line: numbers 6.59, shape 20.65 for a random line of typical shape (total 27.29).

| Rank | Strategy | Draws | Total | Numbers | Shape | Last 10 | Best | Numbers vs luck |
|---:|---|---:|---:|---:|---:|---:|---|---|
| 1 | Pair affinity | 6 | 31.4 | 6.7 | 24.7 | 31.4 | 47.1 on 2026-12-15 (5 13 25 52 68 + 6) | fits chance (z +0.03) |
| 2 | Balanced profile | 6 | 31.3 | 4.8 | 26.5 | 31.3 | 39.6 on 2026-12-08 (13 30 36 49 51 + 12) | fits chance (z -0.70) |
| 3 | Hot streak (fast decay) | 6 | 31.0 | 8.7 | 22.3 | 31.0 | 49.1 on 2026-12-11 (10 33 42 45 49 + 21) | fits chance (z +0.83) |
| 4 | Overdue gaps | 6 | 30.4 | 9.3 | 21.1 | 30.4 | 37.8 on 2026-12-15 (1 9 47 50 60 + 9) | fits chance (z +1.10) |
| 5 | Consensus vote | 2 | 29.2 | 10.5 | 18.8 | 29.2 | 38.4 on 2026-12-22 (13 26 34 43 49 + 12) | fits chance (z +0.90) |
| 6 | Adaptive (self-tuning) | 5 | 27.4 | 8.4 | 19.0 | 27.4 | 36.3 on 2026-12-11 (20 33 36 39 69 + 12) | fits chance (z +0.66) |
| 7 | Pattern match | 2 | 24.4 | 7.5 | 16.9 | 24.4 | 37.1 on 2026-12-22 (10 19 33 45 48 + 21) | fits chance (z +0.21) |
| 8 | Formula (frequency + due + hot) | 6 | 21.9 | 4.3 | 17.6 | 21.9 | 28.3 on 2026-12-08 (10 30 33 48 49 + 12) | fits chance (z -0.90) |
| 9 | Random quick pick (control) | 2 | 20.9 | 5.5 | 15.3 | 20.9 | 30.9 on 2026-12-22 (2 16 28 39 65 + 13) | fits chance (z -0.25) |

## What we missed

### Powerball 2026-12-23

Winning numbers: **31 41 46 55 64** + Powerball **19**.
Closest logged line: **Consensus vote** with 2 white hit(s) and a special-ball miss.
Winning white balls no logged strategy picked: **46**.
No logged line had Powerball 19.

Where those winning white balls sat in the history *before* this draw (365-day window, current matrix). Buckets are labels for this report, not a change to the picker. Formula rank 1 is the top of the default frequency/due/hot score.

| Ball | Bucket | Half | Decade | Formula rank | z freq | z due | z hot | Picked by any line |
|---:|---|---|---|---:|---:|---:|---:|---|
| 31 | mid-frequency | low | 30s | 43 | -0.10 | +0.16 | -0.76 | yes |
| 41 | mid-frequency | high | 40s | 41 | -0.42 | +0.51 | -0.52 | yes |
| 46 | cold | high | 40s | 63 | -1.06 | -0.65 | -0.63 | no |
| 55 | hot | high | 50s | 12 | +1.19 | -0.83 | +1.36 | yes |
| 64 | overdue | high | 60s | 8 | +1.84 | +0.78 | -0.61 | yes |

### Mega Millions 2026-12-22

Winning numbers: **13 17 20 32 50** + Mega Ball **20**.
Closest logged lines tied at 1 white hit(s) and a special-ball miss: Consensus vote, Overdue gaps, Hot streak (fast decay), Adaptive (self-tuning).
Winning white balls no logged strategy picked: **50**.
No logged line had Mega Ball 20.

Where those winning white balls sat in the history *before* this draw (365-day window, current matrix). Buckets are labels for this report, not a change to the picker. Formula rank 1 is the top of the default frequency/due/hot score.

| Ball | Bucket | Half | Decade | Formula rank | z freq | z due | z hot | Picked by any line |
|---:|---|---|---|---:|---:|---:|---:|---|
| 13 | frequent | low | 10s | 19 | +0.67 | +0.38 | -0.36 | yes |
| 17 | hot | low | 10s | 15 | +0.67 | -1.01 | +1.25 | yes |
| 20 | overdue | low | 10s | 51 | -1.04 | +2.01 | -1.22 | yes |
| 32 | cold | low | 30s | 48 | -0.61 | -0.77 | +0.57 | yes |
| 50 | mid-frequency | high | 40s | 40 | +0.24 | -1.01 | -0.02 | no |

## What to try next time

Do not retune off the last draw. The adaptive strategy already replays earlier draws, searches a small weight grid, and adopts a change only when it beats the default by **z >= 3.01** (corrected for the 38 settings it tries). Logged hits and misses are not an extra training set. If the note below keeps the default, that is the result, not a placeholder.

- **Powerball:** white balls: no setting beat the default by a reliable margin (best of 38 settings looked like z=2.34, needs 3.01); winners ranked in top 51.6% on average; random = 50% | bonus ball: no setting beat the default by a reliable margin (best of 38 settings looked like z=1.76, needs 3.01); winners ranked in top 55.1% on average; random = 50%
- **Mega Millions:** white balls: no setting beat the default by a reliable margin (best of 38 settings looked like z=2.55, needs 3.01); winners ranked in top 50.9% on average; random = 50% | bonus ball: no setting beat the default by a reliable margin (best of 38 settings looked like z=0.85, needs 3.01); winners ranked in top 49.9% on average; random = 50%

On the latest scored draw for each game, the winning balls that nobody picked are spread across the buckets in the table above. One draw's hot or overdue labels are not a reason to add a rule. A cluster would still have to clear the z >= 3.01 bar on the walk-forward tuner before any weight moved.

## Waiting on a draw

| Game | Draw | Strategy | Whites | Special |
|---|---|---|---|---:|
| Mega Millions | 2026-12-25 | Pattern match | 10 17 33 48 50 | 13 |
| Mega Millions | 2026-12-25 | Consensus vote | 2 26 30 43 63 | 12 |
| Mega Millions | 2026-12-25 | Formula (frequency + due + hot) | 5 34 36 42 47 | 3 |
| Mega Millions | 2026-12-25 | Balanced profile | 3 19 40 52 62 | 17 |
| Mega Millions | 2026-12-25 | Overdue gaps | 1 6 39 56 69 | 9 |
| Mega Millions | 2026-12-25 | Hot streak (fast decay) | 24 29 32 45 58 | 1 |
| Mega Millions | 2026-12-25 | Pair affinity | 16 21 27 41 66 | 24 |
| Mega Millions | 2026-12-25 | Adaptive (self-tuning) | 13 22 49 51 68 | 16 |
| Mega Millions | 2026-12-25 | Random quick pick (control) | 1 32 37 47 64 | 13 |
| Powerball | 2026-12-26 | Pattern match | 1 19 44 55 60 | 25 |
| Powerball | 2026-12-26 | Consensus vote | 3 18 51 56 65 | 14 |
| Powerball | 2026-12-26 | Formula (frequency + due + hot) | 5 28 36 63 64 | 3 |
| Powerball | 2026-12-26 | Balanced profile | 4 27 38 48 59 | 12 |
| Powerball | 2026-12-26 | Overdue gaps | 14 20 30 53 61 | 26 |
| Powerball | 2026-12-26 | Hot streak (fast decay) | 15 31 41 46 54 | 19 |
| Powerball | 2026-12-26 | Pair affinity | 9 17 49 50 52 | 20 |
| Powerball | 2026-12-26 | Adaptive (self-tuning) | 6 21 42 57 58 | 23 |
| Powerball | 2026-12-26 | Random quick pick (control) | 5 15 36 47 60 | 10 |
