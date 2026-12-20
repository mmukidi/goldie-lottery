# Scorecard

Logged lines compared with the draws that actually happened. This is a record, not evidence that the next draw can be predicted. Every combination of a given game has the same odds. A result is treated as chance unless it clears **z >= 3.2**. That bar is corrected for the 36 z-scores on this card: the best of many scores clears a single-test bar by luck far more often than one score does.

White-ball chance is **25/69** for Powerball and **25/70** for Mega Millions (five picked numbers times five winning numbers, over the pool). The special ball hits with chance **1/26** and **1/24**. z uses the hypergeometric variance for white matches and the binomial variance for the special ball. White ranges are central 95% chance bands from the hypergeometric convolution. Special rates use exact 95% binomial intervals. Small samples are inconclusive.

Base prizes only. Power Play is not part of the $2 Powerball line. The Mega Millions $5 ticket includes a 2x-10x multiplier that is not in the draw feed, so it is not applied. Jackpots have no fixed base amount and are counted separately from the dollar total.

## Data

- **Powerball:** latest draw 2026-12-19, current through the last expected draw 2026-12-19.
- **Mega Millions:** latest draw 2026-12-18, current through the last expected draw 2026-12-18.

## By strategy

| Game | Strategy | Draws | White hits | Special ball | Prize vs cost | Best so far |
|---|---|---:|---|---|---|---|
| Powerball | Pattern match | 2 | 0.50 vs 0.36, z=+0.35, chance band 0.00 to 1.50 | 0/2 (0.0%) CI 0.0%–84.2% vs 3.9%, z=-0.28 | $0 vs $4 | 1 white(s), special miss, $0 on 2026-12-16 |
| Powerball | Consensus vote | 1 | 0.00 vs 0.36, z=-0.64, chance band 0.00 to 2.00 | 0/1 (0.0%) CI 0.0%–97.5% vs 3.9%, z=-0.20 | $0 vs $2 | 0 white(s), special miss, $0 on 2026-12-19 |
| Powerball | Formula (frequency + due + hot) | 7 | 0.29 vs 0.36, z=-0.36, chance band 0.00 to 0.86 | 0/7 (0.0%) CI 0.0%–41.0% vs 3.9%, z=-0.53 | $0 vs $14 | 1 white(s), special miss, $0 on 2026-12-12 |
| Powerball | Balanced profile | 7 | 0.29 vs 0.36, z=-0.36, chance band 0.00 to 0.86 | 0/7 (0.0%) CI 0.0%–41.0% vs 3.9%, z=-0.53 | $0 vs $14 | 1 white(s), special miss, $0 on 2026-12-07 |
| Powerball | Overdue gaps | 7 | 0.00 vs 0.36, z=-1.70, chance band 0.00 to 0.86 | 0/7 (0.0%) CI 0.0%–41.0% vs 3.9%, z=-0.53 | $0 vs $14 | 0 white(s), special miss, $0 on 2026-10-17 |
| Powerball | Hot streak (fast decay) | 7 | 0.29 vs 0.36, z=-0.36, chance band 0.00 to 0.86 | 0/7 (0.0%) CI 0.0%–41.0% vs 3.9%, z=-0.53 | $0 vs $14 | 1 white(s), special miss, $0 on 2026-12-12 |
| Powerball | Pair affinity | 7 | 0.00 vs 0.36, z=-1.70, chance band 0.00 to 0.86 | 1/7 (14.3%) CI 0.4%–57.9% vs 3.9%, z=+1.44 | $4 vs $14 | 0 white(s), special hit, $4 on 2026-12-19 |
| Powerball | Adaptive (self-tuning) | 6 | 0.17 vs 0.36, z=-0.85, chance band 0.00 to 0.83 | 0/6 (0.0%) CI 0.0%–45.9% vs 3.9%, z=-0.49 | $0 vs $12 | 1 white(s), special miss, $0 on 2026-12-19 |
| Powerball | Random quick pick (control) | 2 | 0.00 vs 0.36, z=-0.91, chance band 0.00 to 1.50 | 1/2 (50.0%) CI 1.3%–98.7% vs 3.9%, z=+3.39 | $4 vs $4 | 0 white(s), special hit, $4 on 2026-12-19 |
| Mega Millions | Pattern match | 1 | 0.00 vs 0.36, z=-0.64, chance band 0.00 to 2.00 | 0/1 (0.0%) CI 0.0%–97.5% vs 4.2%, z=-0.21 | $0 vs $5 | 0 white(s), special miss, $0 on 2026-12-18 |
| Mega Millions | Consensus vote | 1 | 0.00 vs 0.36, z=-0.64, chance band 0.00 to 2.00 | 0/1 (0.0%) CI 0.0%–97.5% vs 4.2%, z=-0.21 | $0 vs $5 | 0 white(s), special miss, $0 on 2026-12-18 |
| Mega Millions | Formula (frequency + due + hot) | 5 | 0.20 vs 0.36, z=-0.63, chance band 0.00 to 1.00 | 0/5 (0.0%) CI 0.0%–52.2% vs 4.2%, z=-0.47 | $0 vs $25 | 1 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Balanced profile | 5 | 0.20 vs 0.36, z=-0.63, chance band 0.00 to 1.00 | 0/5 (0.0%) CI 0.0%–52.2% vs 4.2%, z=-0.47 | $0 vs $25 | 1 white(s), special miss, $0 on 2026-12-15 |
| Mega Millions | Overdue gaps | 5 | 0.60 vs 0.36, z=+0.97, chance band 0.00 to 1.00 | 0/5 (0.0%) CI 0.0%–52.2% vs 4.2%, z=-0.47 | $0 vs $25 | 1 white(s), special miss, $0 on 2026-10-20 |
| Mega Millions | Hot streak (fast decay) | 5 | 0.60 vs 0.36, z=+0.97, chance band 0.00 to 1.00 | 0/5 (0.0%) CI 0.0%–52.2% vs 4.2%, z=-0.47 | $0 vs $25 | 2 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Pair affinity | 5 | 0.20 vs 0.36, z=-0.63, chance band 0.00 to 1.00 | 1/5 (20.0%) CI 0.5%–71.6% vs 4.2%, z=+1.77 | $5 vs $25 | 1 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Adaptive (self-tuning) | 4 | 0.50 vs 0.36, z=+0.51, chance band 0.00 to 1.00 | 0/4 (0.0%) CI 0.0%–60.2% vs 4.2%, z=-0.42 | $0 vs $20 | 1 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Random quick pick (control) | 1 | 0.00 vs 0.36, z=-0.64, chance band 0.00 to 2.00 | 0/1 (0.0%) CI 0.0%–97.5% vs 4.2%, z=-0.21 | $0 vs $5 | 0 white(s), special miss, $0 on 2026-12-18 |

Hypothetical cost of all experiments, including controls: **$13** in base prizes against **$252** in ticket cost.
The largest |z| on this card is **3.39**. Read it against the sample size above before treating it as a pattern. The adaptive tuner does not train on these logged lines.

## Closest strategies

Closeness (0-100) has two parts. **Numbers** (0-60): exact matches, near misses (off by one) and the bonus ball. **Shape** (0-40): the odd/even and low/high split, the sum and the decades of the winning numbers. Only the number part can show a strategy beating luck; shape points come from building typical-looking lines, which every Goldie strategy does.

### Powerball

Random line: numbers 6.62, shape 20.59 for a random line of typical shape (total 27.31).

| Rank | Strategy | Draws | Total | Numbers | Shape | Last 10 | Best | Numbers vs luck |
|---:|---|---:|---:|---:|---:|---:|---|---|
| 1 | Balanced profile | 7 | 30.0 | 6.1 | 23.8 | 30.0 | 40.4 on 2026-12-07 (3 18 36 57 64 + 14) | fits chance (z -0.20) |
| 2 | Hot streak (fast decay) | 7 | 29.2 | 6.3 | 22.9 | 29.2 | 40.5 on 2026-12-12 (1 19 38 60 68 + 19) | fits chance (z -0.14) |
| 3 | Random quick pick (control) | 2 | 28.4 | 11 | 17.4 | 28.4 | 39.6 on 2026-12-19 (49 53 56 57 69 + 25) | fits chance (z +1.00) |
| 4 | Adaptive (self-tuning) | 6 | 26.8 | 4.3 | 22.5 | 26.8 | 38.1 on 2026-12-14 (3 21 42 44 58 + 23) | fits chance (z -0.91) |
| 5 | Pattern match | 2 | 25.8 | 7 | 18.8 | 25.8 | 28.5 on 2026-12-16 (1 19 44 51 60 + 19) | fits chance (z +0.09) |
| 6 | Pair affinity | 7 | 23.8 | 4.9 | 18.9 | 23.8 | 31.0 on 2026-12-16 (13 14 16 41 65 + 3) | fits chance (z -0.76) |
| 7 | Consensus vote | 1 | 23.7 | 8 | 15.7 | 23.7 | 23.7 on 2026-12-19 (4 19 42 51 57 + 14) | fits chance (z +0.22) |
| 8 | Overdue gaps | 7 | 23.6 | 4.9 | 18.8 | 23.6 | 38.7 on 2026-12-07 (10 20 30 59 63 + 26) | fits chance (z -0.76) |
| 9 | Formula (frequency + due + hot) | 7 | 22.3 | 4.6 | 17.8 | 22.3 | 36.0 on 2026-12-14 (4 18 51 56 57 + 14) | fits chance (z -0.88) |

### Mega Millions

Random line: numbers 6.59, shape 20.65 for a random line of typical shape (total 27.29).

| Rank | Strategy | Draws | Total | Numbers | Shape | Last 10 | Best | Numbers vs luck |
|---:|---|---:|---:|---:|---:|---:|---|---|
| 1 | Hot streak (fast decay) | 5 | 32.5 | 8.4 | 24.1 | 32.5 | 49.1 on 2026-12-11 (10 33 42 45 49 + 21) | fits chance (z +0.66) |
| 2 | Balanced profile | 5 | 32.4 | 5 | 27.4 | 32.4 | 39.6 on 2026-12-08 (13 30 36 49 51 + 12) | fits chance (z -0.58) |
| 3 | Pair affinity | 5 | 32.3 | 7.2 | 25.1 | 32.3 | 47.1 on 2026-12-15 (5 13 25 52 68 + 6) | fits chance (z +0.22) |
| 4 | Overdue gaps | 5 | 31.6 | 9.2 | 22.4 | 31.6 | 37.8 on 2026-12-15 (1 9 47 50 60 + 9) | fits chance (z +0.95) |
| 5 | Adaptive (self-tuning) | 4 | 26.3 | 7 | 19.3 | 26.3 | 36.3 on 2026-12-11 (20 33 36 39 69 + 12) | fits chance (z +0.13) |
| 6 | Formula (frequency + due + hot) | 5 | 23.2 | 5.2 | 18.0 | 23.2 | 28.3 on 2026-12-08 (10 30 33 48 49 + 12) | fits chance (z -0.51) |
| 7 | Consensus vote | 1 | 20.1 | 7 | 13.1 | 20.1 | 20.1 on 2026-12-18 (13 26 30 43 51 + 12) | fits chance (z +0.07) |
| 8 | Pattern match | 1 | 11.6 | 4 | 7.6 | 11.6 | 11.6 on 2026-12-18 (10 19 33 42 49 + 21) | fits chance (z -0.42) |
| 9 | Random quick pick (control) | 1 | 10.8 | 7 | 3.8 | 10.8 | 10.8 on 2026-12-18 (18 22 25 28 30 + 14) | fits chance (z +0.07) |

## What we missed

### Powerball 2026-12-19

Winning numbers: **06 50 54 58 66** + Powerball **25**.
Closest logged lines tied at 1 white hit(s) and a special-ball miss: Balanced profile, Adaptive (self-tuning).
Winning white balls no logged strategy picked: **50 54 66**.
At least one logged line had Powerball 25.

Where those winning white balls sat in the history *before* this draw (365-day window, current matrix). Buckets are labels for this report, not a change to the picker. Formula rank 1 is the top of the default frequency/due/hot score.

| Ball | Bucket | Half | Decade | Formula rank | z freq | z due | z hot | Picked by any line |
|---:|---|---|---|---:|---:|---:|---:|---|
| 06 | frequent | low | 0s | 32 | +0.54 | -0.73 | -0.35 | yes |
| 50 | frequent | high | 40s | 20 | +0.54 | +0.65 | +0.08 | no |
| 54 | mid-frequency | high | 50s | 39 | -0.10 | -0.90 | +0.28 | no |
| 58 | hot | high | 50s | 8 | +1.50 | -0.30 | +0.77 | yes |
| 66 | cold | high | 60s | 66 | -1.69 | +0.56 | -1.27 | no |

### Mega Millions 2026-12-18

Winning numbers: **17 48 50 55 70** + Mega Ball **13**.
Closest logged lines tied at 1 white hit(s) and a special-ball miss: Overdue gaps, Adaptive (self-tuning).
Winning white balls no logged strategy picked: **17 55 70**.
No logged line had Mega Ball 13.

Where those winning white balls sat in the history *before* this draw (365-day window, current matrix). Buckets are labels for this report, not a change to the picker. Formula rank 1 is the top of the default frequency/due/hot score.

| Ball | Bucket | Half | Decade | Formula rank | z freq | z due | z hot | Picked by any line |
|---:|---|---|---|---:|---:|---:|---:|---|
| 17 | mid-frequency | low | 10s | 32 | +0.25 | -0.78 | +0.34 | no |
| 48 | hot | high | 40s | 4 | +1.56 | -0.62 | +1.87 | yes |
| 50 | overdue | high | 40s | 31 | -0.19 | +1.61 | -0.99 | yes |
| 55 | mid-frequency | high | 50s | 25 | +0.25 | +0.70 | -0.42 | no |
| 70 | cold | high | 60s | 52 | -0.63 | -0.04 | -0.18 | no |

## What to try next time

Do not retune off the last draw. The adaptive strategy already replays earlier draws, searches a small weight grid, and adopts a change only when it beats the default by **z >= 3.01** (corrected for the 38 settings it tries). Logged hits and misses are not an extra training set. If the note below keeps the default, that is the result, not a placeholder.

- **Powerball:** white balls: no setting beat the default by a reliable margin (best of 38 settings looked like z=2.26, needs 3.01); winners ranked in top 51.6% on average; random = 50% | bonus ball: no setting beat the default by a reliable margin (best of 38 settings looked like z=1.49, needs 3.01); winners ranked in top 54.7% on average; random = 50%
- **Mega Millions:** white balls: no setting beat the default by a reliable margin (best of 38 settings looked like z=2.60, needs 3.01); winners ranked in top 51.1% on average; random = 50% | bonus ball: no setting beat the default by a reliable margin (best of 38 settings looked like z=0.78, needs 3.01); winners ranked in top 48.6% on average; random = 50%

On the latest scored draw for each game, the winning balls that nobody picked are spread across the buckets in the table above. One draw's hot or overdue labels are not a reason to add a rule. A cluster would still have to clear the z >= 3.01 bar on the walk-forward tuner before any weight moved.

## Waiting on a draw

| Game | Draw | Strategy | Whites | Special |
|---|---|---|---|---:|
| Mega Millions | 2026-12-22 | Pattern match | 10 19 33 45 48 | 21 |
| Mega Millions | 2026-12-22 | Consensus vote | 13 26 34 43 49 | 12 |
| Mega Millions | 2026-12-22 | Formula (frequency + due + hot) | 2 5 42 47 63 | 3 |
| Mega Millions | 2026-12-22 | Balanced profile | 3 18 40 55 62 | 17 |
| Mega Millions | 2026-12-22 | Overdue gaps | 6 20 39 59 69 | 9 |
| Mega Millions | 2026-12-22 | Hot streak (fast decay) | 22 29 32 57 58 | 13 |
| Mega Millions | 2026-12-22 | Pair affinity | 15 16 37 41 64 | 23 |
| Mega Millions | 2026-12-22 | Adaptive (self-tuning) | 17 30 36 51 68 | 16 |
| Mega Millions | 2026-12-22 | Random quick pick (control) | 2 16 28 39 65 | 13 |
| Powerball | 2026-12-21 | Pattern match | 1 19 44 55 58 | 16 |
| Powerball | 2026-12-21 | Consensus vote | 3 18 42 51 57 | 14 |
| Powerball | 2026-12-21 | Formula (frequency + due + hot) | 5 14 59 60 64 | 25 |
| Powerball | 2026-12-21 | Balanced profile | 6 17 37 50 65 | 12 |
| Powerball | 2026-12-21 | Overdue gaps | 10 20 30 53 61 | 26 |
| Powerball | 2026-12-21 | Hot streak (fast decay) | 15 28 33 54 67 | 19 |
| Powerball | 2026-12-21 | Pair affinity | 8 27 41 45 48 | 4 |
| Powerball | 2026-12-21 | Adaptive (self-tuning) | 4 21 36 56 63 | 23 |
| Powerball | 2026-12-21 | Random quick pick (control) | 1 6 41 60 61 | 9 |
