# Scorecard

Logged lines compared with the draws that actually happened. This is a record, not evidence that the next draw can be predicted. Every combination of a given game has the same odds. A result is treated as chance unless it clears **z >= 3.2**. That bar is corrected for the 36 z-scores on this card: the best of many scores clears a single-test bar by luck far more often than one score does.

White-ball chance is **25/69** for Powerball and **25/70** for Mega Millions (five picked numbers times five winning numbers, over the pool). The special ball hits with chance **1/26** and **1/24**. z uses the hypergeometric variance for white matches and the binomial variance for the special ball. White ranges are central 95% chance bands from the hypergeometric convolution. Special rates use exact 95% binomial intervals. Small samples are inconclusive.

Base prizes only. Power Play is not part of the $2 Powerball line. The Mega Millions $5 ticket includes a 2x-10x multiplier that is not in the draw feed, so it is not applied. Jackpots have no fixed base amount and are counted separately from the dollar total.

## Data

- **Powerball:** latest draw 2026-12-21, current through the last expected draw 2026-12-21.
- **Mega Millions:** latest draw 2026-12-18, current through the last expected draw 2026-12-18.

## By strategy

| Game | Strategy | Draws | White hits | Special ball | Prize vs cost | Best so far |
|---|---|---:|---|---|---|---|
| Powerball | Pattern match | 3 | 0.33 vs 0.36, z=-0.09, chance band 0.00 to 1.00 | 0/3 (0.0%) CI 0.0%–70.8% vs 3.9%, z=-0.35 | $0 vs $6 | 1 white(s), special miss, $0 on 2026-12-16 |
| Powerball | Consensus vote | 2 | 0.50 vs 0.36, z=+0.35, chance band 0.00 to 1.50 | 0/2 (0.0%) CI 0.0%–84.2% vs 3.9%, z=-0.28 | $0 vs $4 | 1 white(s), special miss, $0 on 2026-12-21 |
| Powerball | Formula (frequency + due + hot) | 8 | 0.25 vs 0.36, z=-0.56, chance band 0.00 to 0.75 | 0/8 (0.0%) CI 0.0%–36.9% vs 3.9%, z=-0.57 | $0 vs $16 | 1 white(s), special miss, $0 on 2026-12-12 |
| Powerball | Balanced profile | 8 | 0.38 vs 0.36, z=+0.06, chance band 0.00 to 0.75 | 0/8 (0.0%) CI 0.0%–36.9% vs 3.9%, z=-0.57 | $0 vs $16 | 1 white(s), special miss, $0 on 2026-12-07 |
| Powerball | Overdue gaps | 8 | 0.12 vs 0.36, z=-1.19, chance band 0.00 to 0.75 | 0/8 (0.0%) CI 0.0%–36.9% vs 3.9%, z=-0.57 | $0 vs $16 | 1 white(s), special miss, $0 on 2026-12-21 |
| Powerball | Hot streak (fast decay) | 8 | 0.38 vs 0.36, z=+0.06, chance band 0.00 to 0.75 | 0/8 (0.0%) CI 0.0%–36.9% vs 3.9%, z=-0.57 | $0 vs $16 | 1 white(s), special miss, $0 on 2026-12-12 |
| Powerball | Pair affinity | 8 | 0.00 vs 0.36, z=-1.82, chance band 0.00 to 0.75 | 1/8 (12.5%) CI 0.3%–52.7% vs 3.9%, z=+1.27 | $4 vs $16 | 0 white(s), special hit, $4 on 2026-12-19 |
| Powerball | Adaptive (self-tuning) | 7 | 0.14 vs 0.36, z=-1.03, chance band 0.00 to 0.86 | 0/7 (0.0%) CI 0.0%–41.0% vs 3.9%, z=-0.53 | $0 vs $14 | 1 white(s), special miss, $0 on 2026-12-19 |
| Powerball | Random quick pick (control) | 3 | 0.33 vs 0.36, z=-0.09, chance band 0.00 to 1.00 | 1/3 (33.3%) CI 0.8%–90.6% vs 3.9%, z=+2.66 | $4 vs $6 | 1 white(s), special miss, $0 on 2026-12-21 |
| Mega Millions | Pattern match | 1 | 0.00 vs 0.36, z=-0.64, chance band 0.00 to 2.00 | 0/1 (0.0%) CI 0.0%–97.5% vs 4.2%, z=-0.21 | $0 vs $5 | 0 white(s), special miss, $0 on 2026-12-18 |
| Mega Millions | Consensus vote | 1 | 0.00 vs 0.36, z=-0.64, chance band 0.00 to 2.00 | 0/1 (0.0%) CI 0.0%–97.5% vs 4.2%, z=-0.21 | $0 vs $5 | 0 white(s), special miss, $0 on 2026-12-18 |
| Mega Millions | Formula (frequency + due + hot) | 5 | 0.20 vs 0.36, z=-0.63, chance band 0.00 to 1.00 | 0/5 (0.0%) CI 0.0%–52.2% vs 4.2%, z=-0.47 | $0 vs $25 | 1 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Balanced profile | 5 | 0.20 vs 0.36, z=-0.63, chance band 0.00 to 1.00 | 0/5 (0.0%) CI 0.0%–52.2% vs 4.2%, z=-0.47 | $0 vs $25 | 1 white(s), special miss, $0 on 2026-12-15 |
| Mega Millions | Overdue gaps | 5 | 0.60 vs 0.36, z=+0.97, chance band 0.00 to 1.00 | 0/5 (0.0%) CI 0.0%–52.2% vs 4.2%, z=-0.47 | $0 vs $25 | 1 white(s), special miss, $0 on 2026-10-20 |
| Mega Millions | Hot streak (fast decay) | 5 | 0.60 vs 0.36, z=+0.97, chance band 0.00 to 1.00 | 0/5 (0.0%) CI 0.0%–52.2% vs 4.2%, z=-0.47 | $0 vs $25 | 2 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Pair affinity | 5 | 0.20 vs 0.36, z=-0.63, chance band 0.00 to 1.00 | 1/5 (20.0%) CI 0.5%–71.6% vs 4.2%, z=+1.77 | $5 vs $25 | 1 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Adaptive (self-tuning) | 4 | 0.50 vs 0.36, z=+0.51, chance band 0.00 to 1.00 | 0/4 (0.0%) CI 0.0%–60.2% vs 4.2%, z=-0.42 | $0 vs $20 | 1 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Random quick pick (control) | 1 | 0.00 vs 0.36, z=-0.64, chance band 0.00 to 2.00 | 0/1 (0.0%) CI 0.0%–97.5% vs 4.2%, z=-0.21 | $0 vs $5 | 0 white(s), special miss, $0 on 2026-12-18 |

Hypothetical cost of all experiments, including controls: **$13** in base prizes against **$270** in ticket cost.
The largest |z| on this card is **2.66**, under the 3.2 bar. That is what chance looks like on this sample.

## Closest strategies

Closeness (0-100) has two parts. **Numbers** (0-60): exact matches, near misses (off by one) and the bonus ball. **Shape** (0-40): the odd/even and low/high split, the sum and the decades of the winning numbers. Only the number part can show a strategy beating luck; shape points come from building typical-looking lines, which every Goldie strategy does.

### Powerball

Random line: numbers 6.62, shape 20.59 for a random line of typical shape (total 27.31).

| Rank | Strategy | Draws | Total | Numbers | Shape | Last 10 | Best | Numbers vs luck |
|---:|---|---:|---:|---:|---:|---:|---|---|
| 1 | Balanced profile | 8 | 28.3 | 6.6 | 21.7 | 28.3 | 40.4 on 2026-12-07 (3 18 36 57 64 + 14) | fits chance (z +0.00) |
| 2 | Hot streak (fast decay) | 8 | 28.1 | 6.8 | 21.3 | 28.1 | 40.5 on 2026-12-12 (1 19 38 60 68 + 19) | fits chance (z +0.06) |
| 3 | Random quick pick (control) | 3 | 27.5 | 11.7 | 15.8 | 27.5 | 39.6 on 2026-12-19 (49 53 56 57 69 + 25) | fits chance (z +1.42) |
| 4 | Adaptive (self-tuning) | 7 | 25.8 | 4.3 | 21.5 | 25.8 | 38.1 on 2026-12-14 (3 21 42 44 58 + 23) | fits chance (z -1.00) |
| 5 | Consensus vote | 2 | 25.1 | 11 | 14.1 | 25.1 | 26.5 on 2026-12-21 (3 18 42 51 57 + 14) | fits chance (z +1.00) |
| 6 | Overdue gaps | 8 | 24.5 | 6 | 18.5 | 24.5 | 38.7 on 2026-12-07 (10 20 30 59 63 + 26) | fits chance (z -0.28) |
| 7 | Pair affinity | 8 | 22.9 | 4.8 | 18.1 | 22.9 | 31.0 on 2026-12-16 (13 14 16 41 65 + 3) | fits chance (z -0.86) |
| 8 | Formula (frequency + due + hot) | 8 | 21.3 | 4.5 | 16.8 | 21.3 | 36.0 on 2026-12-14 (4 18 51 56 57 + 14) | fits chance (z -0.97) |
| 9 | Pattern match | 3 | 21.0 | 4.7 | 16.4 | 21.0 | 28.5 on 2026-12-16 (1 19 44 51 60 + 19) | fits chance (z -0.55) |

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

### Powerball 2026-12-21

Winning numbers: **03 06 10 28 52** + Powerball **08**.
Closest logged lines tied at 1 white hit(s) and a special-ball miss: Consensus vote, Balanced profile, Overdue gaps, Hot streak (fast decay), Random quick pick (control).
Winning white balls no logged strategy picked: **52**.
No logged line had Powerball 08.

Where those winning white balls sat in the history *before* this draw (365-day window, current matrix). Buckets are labels for this report, not a change to the picker. Formula rank 1 is the top of the default frequency/due/hot score.

| Ball | Bucket | Half | Decade | Formula rank | z freq | z due | z hot | Picked by any line |
|---:|---|---|---|---:|---:|---:|---:|---|
| 03 | hot | low | 0s | 2 | +1.82 | -0.64 | +1.34 | yes |
| 06 | frequent | low | 0s | 23 | +0.86 | -1.05 | +0.61 | yes |
| 10 | overdue | low | 0s | 50 | -1.37 | +2.79 | -1.54 | yes |
| 28 | frequent | low | 20s | 29 | +0.54 | -0.97 | +0.42 | yes |
| 52 | overdue | high | 50s | 30 | +0.22 | +1.96 | -1.62 | no |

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

- **Powerball:** white balls: no setting beat the default by a reliable margin (best of 38 settings looked like z=2.35, needs 3.01); winners ranked in top 51.4% on average; random = 50% | bonus ball: no setting beat the default by a reliable margin (best of 38 settings looked like z=1.58, needs 3.01); winners ranked in top 55.5% on average; random = 50%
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
| Powerball | 2026-12-23 | Pattern match | 3 19 44 51 60 | 25 |
| Powerball | 2026-12-23 | Consensus vote | 6 21 55 57 64 | 14 |
| Powerball | 2026-12-23 | Formula (frequency + due + hot) | 14 18 42 59 65 | 3 |
| Powerball | 2026-12-23 | Balanced profile | 17 28 31 48 52 | 12 |
| Powerball | 2026-12-23 | Overdue gaps | 20 22 30 37 53 | 26 |
| Powerball | 2026-12-23 | Hot streak (fast decay) | 1 15 50 54 67 | 16 |
| Powerball | 2026-12-23 | Pair affinity | 8 27 29 36 49 | 13 |
| Powerball | 2026-12-23 | Adaptive (self-tuning) | 4 5 56 58 63 | 23 |
| Powerball | 2026-12-23 | Random quick pick (control) | 8 13 41 51 68 | 26 |
