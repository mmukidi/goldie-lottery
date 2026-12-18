# Scorecard

Logged lines compared with the draws that actually happened. This is a record, not evidence that the next draw can be predicted. Every combination of a given game has the same odds. A result is treated as chance unless it clears **z >= 3.12**. That bar is corrected for the 28 z-scores on this card: the best of many scores clears a single-test bar by luck far more often than one score does.

White-ball chance is **25/69** for Powerball and **25/70** for Mega Millions (five picked numbers times five winning numbers, over the pool). The special ball hits with chance **1/26** and **1/24**. z uses the hypergeometric variance for white matches and the binomial variance for the special ball. White ranges are central 95% chance bands from the hypergeometric convolution. Special rates use exact 95% binomial intervals. Small samples are inconclusive.

Base prizes only. Power Play is not part of the $2 Powerball line. The Mega Millions $5 ticket includes a 2x-10x multiplier that is not in the draw feed, so it is not applied. Jackpots have no fixed base amount and are counted separately from the dollar total.

## Data

- **Powerball:** latest draw 2026-12-16, current through the last expected draw 2026-12-16.
- **Mega Millions:** latest draw 2026-12-15, current through the last expected draw 2026-12-15.

## By strategy

| Game | Strategy | Draws | White hits | Special ball | Prize vs cost | Best so far |
|---|---|---:|---|---|---|---|
| Powerball | Pattern match | 1 | 1.00 vs 0.36, z=+1.13, chance band 0.00 to 2.00 | 0/1 (0.0%) CI 0.0%–97.5% vs 3.9%, z=-0.20 | $0 vs $2 | 1 white(s), special miss, $0 on 2026-12-16 |
| Powerball | Formula (frequency + due + hot) | 6 | 0.33 vs 0.36, z=-0.13, chance band 0.00 to 0.83 | 0/6 (0.0%) CI 0.0%–45.9% vs 3.9%, z=-0.49 | $0 vs $12 | 1 white(s), special miss, $0 on 2026-12-12 |
| Powerball | Balanced profile | 6 | 0.17 vs 0.36, z=-0.85, chance band 0.00 to 0.83 | 0/6 (0.0%) CI 0.0%–45.9% vs 3.9%, z=-0.49 | $0 vs $12 | 1 white(s), special miss, $0 on 2026-12-07 |
| Powerball | Overdue gaps | 6 | 0.00 vs 0.36, z=-1.58, chance band 0.00 to 0.83 | 0/6 (0.0%) CI 0.0%–45.9% vs 3.9%, z=-0.49 | $0 vs $12 | 0 white(s), special miss, $0 on 2026-10-17 |
| Powerball | Hot streak (fast decay) | 6 | 0.33 vs 0.36, z=-0.13, chance band 0.00 to 0.83 | 0/6 (0.0%) CI 0.0%–45.9% vs 3.9%, z=-0.49 | $0 vs $12 | 1 white(s), special miss, $0 on 2026-12-12 |
| Powerball | Pair affinity | 6 | 0.00 vs 0.36, z=-1.58, chance band 0.00 to 0.83 | 0/6 (0.0%) CI 0.0%–45.9% vs 3.9%, z=-0.49 | $0 vs $12 | 0 white(s), special miss, $0 on 2026-10-17 |
| Powerball | Adaptive (self-tuning) | 5 | 0.00 vs 0.36, z=-1.44, chance band 0.00 to 1.00 | 0/5 (0.0%) CI 0.0%–52.2% vs 3.9%, z=-0.45 | $0 vs $10 | 0 white(s), special miss, $0 on 2026-12-07 |
| Powerball | Random quick pick (control) | 1 | 0.00 vs 0.36, z=-0.64, chance band 0.00 to 2.00 | 0/1 (0.0%) CI 0.0%–97.5% vs 3.9%, z=-0.20 | $0 vs $2 | 0 white(s), special miss, $0 on 2026-12-16 |
| Mega Millions | Formula (frequency + due + hot) | 4 | 0.25 vs 0.36, z=-0.38, chance band 0.00 to 1.00 | 0/4 (0.0%) CI 0.0%–60.2% vs 4.2%, z=-0.42 | $0 vs $20 | 1 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Balanced profile | 4 | 0.25 vs 0.36, z=-0.38, chance band 0.00 to 1.00 | 0/4 (0.0%) CI 0.0%–60.2% vs 4.2%, z=-0.42 | $0 vs $20 | 1 white(s), special miss, $0 on 2026-12-15 |
| Mega Millions | Overdue gaps | 4 | 0.50 vs 0.36, z=+0.51, chance band 0.00 to 1.00 | 0/4 (0.0%) CI 0.0%–60.2% vs 4.2%, z=-0.42 | $0 vs $20 | 1 white(s), special miss, $0 on 2026-10-20 |
| Mega Millions | Hot streak (fast decay) | 4 | 0.75 vs 0.36, z=+1.41, chance band 0.00 to 1.00 | 0/4 (0.0%) CI 0.0%–60.2% vs 4.2%, z=-0.42 | $0 vs $20 | 2 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Pair affinity | 4 | 0.25 vs 0.36, z=-0.38, chance band 0.00 to 1.00 | 1/4 (25.0%) CI 0.6%–80.6% vs 4.2%, z=+2.09 | $5 vs $20 | 1 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Adaptive (self-tuning) | 3 | 0.33 vs 0.36, z=-0.07, chance band 0.00 to 1.00 | 0/3 (0.0%) CI 0.0%–70.8% vs 4.2%, z=-0.36 | $0 vs $15 | 1 white(s), special miss, $0 on 2026-12-11 |

Hypothetical cost of all experiments, including controls: **$5** in base prizes against **$189** in ticket cost.
The largest |z| on this card is **2.09**, under the 3.12 bar. That is what chance looks like on this sample.

## Closest strategies

Closeness (0-100) has two parts. **Numbers** (0-60): exact matches, near misses (off by one) and the bonus ball. **Shape** (0-40): the odd/even and low/high split, the sum and the decades of the winning numbers. Only the number part can show a strategy beating luck; shape points come from building typical-looking lines, which every Goldie strategy does.

### Powerball

Random line: numbers 6.62, shape 20.59 for a random line of typical shape (total 27.31).

| Rank | Strategy | Draws | Total | Numbers | Shape | Last 10 | Best | Numbers vs luck |
|---:|---|---:|---:|---:|---:|---:|---|---|
| 1 | Balanced profile | 6 | 29.3 | 4.2 | 25.1 | 29.3 | 40.4 on 2026-12-07 (3 18 36 57 64 + 14) | fits chance (z -0.97) |
| 2 | Hot streak (fast decay) | 6 | 28.9 | 6 | 22.9 | 28.9 | 40.5 on 2026-12-12 (1 19 38 60 68 + 19) | fits chance (z -0.25) |
| 3 | Pattern match | 1 | 28.5 | 10 | 18.5 | 28.5 | 28.5 on 2026-12-16 (1 19 44 51 60 + 19) | fits chance (z +0.55) |
| 4 | Adaptive (self-tuning) | 5 | 27.5 | 2.4 | 25.1 | 27.5 | 38.1 on 2026-12-14 (3 21 42 44 58 + 23) | fits chance (z -1.53) |
| 5 | Pair affinity | 6 | 24.5 | 4 | 20.5 | 24.5 | 31.0 on 2026-12-16 (13 14 16 41 65 + 3) | fits chance (z -1.04) |
| 6 | Overdue gaps | 6 | 24.4 | 4.5 | 19.9 | 24.4 | 38.7 on 2026-12-07 (10 20 30 59 63 + 26) | fits chance (z -0.84) |
| 7 | Formula (frequency + due + hot) | 6 | 24.1 | 5.3 | 18.8 | 24.1 | 36.0 on 2026-12-14 (4 18 51 56 57 + 14) | fits chance (z -0.51) |
| 8 | Random quick pick (control) | 1 | 17.1 | 0 | 17.1 | 17.1 | 17.1 on 2026-12-16 (17 20 35 48 63 + 13) | fits chance (z -1.07) |

### Mega Millions

Random line: numbers 6.59, shape 20.65 for a random line of typical shape (total 27.29).

| Rank | Strategy | Draws | Total | Numbers | Shape | Last 10 | Best | Numbers vs luck |
|---:|---|---:|---:|---:|---:|---:|---|---|
| 1 | Pair affinity | 4 | 36.0 | 9 | 26.9 | 36.0 | 47.1 on 2026-12-15 (5 13 25 52 68 + 6) | fits chance (z +0.79) |
| 2 | Hot streak (fast decay) | 4 | 35.9 | 10.5 | 25.4 | 35.9 | 49.1 on 2026-12-11 (10 33 42 45 49 + 21) | fits chance (z +1.28) |
| 3 | Balanced profile | 4 | 34.4 | 5.2 | 29.2 | 34.4 | 39.6 on 2026-12-08 (13 30 36 49 51 + 12) | fits chance (z -0.44) |
| 4 | Overdue gaps | 4 | 32.0 | 8 | 24.1 | 32.0 | 37.8 on 2026-12-15 (1 9 47 50 60 + 9) | fits chance (z +0.46) |
| 5 | Adaptive (self-tuning) | 3 | 25.6 | 6 | 19.6 | 25.6 | 36.3 on 2026-12-11 (20 33 36 39 69 + 12) | fits chance (z -0.17) |
| 6 | Formula (frequency + due + hot) | 4 | 23.0 | 5.5 | 17.5 | 23.0 | 28.3 on 2026-12-08 (10 30 33 48 49 + 12) | fits chance (z -0.36) |

## What we missed

### Powerball 2026-12-16

Winning numbers: **01 12 15 28 67** + Powerball **16**.
Closest logged line: **Pattern match** with 1 white hit(s) and a special-ball miss.
Winning white balls no logged strategy picked: **12 15 28 67**.
No logged line had Powerball 16.

Where those winning white balls sat in the history *before* this draw (365-day window, current matrix). Buckets are labels for this report, not a change to the picker. Formula rank 1 is the top of the default frequency/due/hot score.

| Ball | Bucket | Half | Decade | Formula rank | z freq | z due | z hot | Picked by any line |
|---:|---|---|---|---:|---:|---:|---:|---|
| 01 | hot | low | 0s | 42 | -1.37 | -1.09 | +2.24 | yes |
| 12 | overdue | low | 10s | 65 | -1.69 | +1.12 | -1.33 | no |
| 15 | cold | low | 10s | 52 | -1.05 | +0.41 | -0.13 | no |
| 28 | frequent | low | 20s | 31 | +0.54 | -0.65 | -0.45 | no |
| 67 | cold | high | 60s | 66 | -1.37 | -0.47 | -0.56 | no |

### Mega Millions 2026-12-15

Winning numbers: **10 22 24 58 60** + Mega Ball **06**.
Closest logged lines tied at 1 white hit(s) and a special-ball miss: Balanced profile, Overdue gaps, Hot streak (fast decay).
Winning white balls no logged strategy picked: **24 58**.
At least one logged line had Mega Ball 06.

Where those winning white balls sat in the history *before* this draw (365-day window, current matrix). Buckets are labels for this report, not a change to the picker. Formula rank 1 is the top of the default frequency/due/hot score.

| Ball | Bucket | Half | Decade | Formula rank | z freq | z due | z hot | Picked by any line |
|---:|---|---|---|---:|---:|---:|---:|---|
| 10 | hot | low | 0s | 6 | +0.70 | -1.03 | +3.37 | yes |
| 22 | mid-frequency | low | 20s | 36 | +0.26 | -0.37 | -0.27 | yes |
| 24 | cold | low | 20s | 58 | -0.64 | -0.12 | -0.51 | no |
| 58 | mid-frequency | high | 50s | 26 | +0.26 | -0.53 | +0.37 | no |
| 60 | overdue | high | 50s | 55 | -1.09 | +1.80 | -1.10 | yes |

## What to try next time

Do not retune off the last draw. The adaptive strategy already replays earlier draws, searches a small weight grid, and adopts a change only when it beats the default by **z >= 3.01** (corrected for the 38 settings it tries). Logged hits and misses are not an extra training set. If the note below keeps the default, that is the result, not a placeholder.

- **Powerball:** white balls: no setting beat the default by a reliable margin (best of 38 settings looked like z=2.11, needs 3.01); winners ranked in top 51.3% on average; random = 50% | bonus ball: no setting beat the default by a reliable margin (best of 38 settings looked like z=1.56, needs 3.01); winners ranked in top 54.6% on average; random = 50%
- **Mega Millions:** white balls: no setting beat the default by a reliable margin (best of 38 settings looked like z=2.59, needs 3.01); winners ranked in top 51.6% on average; random = 50% | bonus ball: no setting beat the default by a reliable margin (best of 38 settings looked like z=0.78, needs 3.01); winners ranked in top 48.2% on average; random = 50%

On the latest scored draw for each game, the winning balls that nobody picked are spread across the buckets in the table above. One draw's hot or overdue labels are not a reason to add a rule. A cluster would still have to clear the z >= 3.01 bar on the walk-forward tuner before any weight moved.

## Waiting on a draw

| Game | Draw | Strategy | Whites | Special |
|---|---|---|---|---:|
| Powerball | 2026-12-19 | Pattern match | 1 3 44 55 68 | 19 |
| Powerball | 2026-12-19 | Consensus vote | 4 19 42 51 57 | 14 |
| Powerball | 2026-12-19 | Formula (frequency + due + hot) | 14 17 36 63 64 | 20 |
| Powerball | 2026-12-19 | Balanced profile | 6 16 28 59 65 | 12 |
| Powerball | 2026-12-19 | Overdue gaps | 10 20 37 52 53 | 26 |
| Powerball | 2026-12-19 | Hot streak (fast decay) | 2 15 49 60 67 | 16 |
| Powerball | 2026-12-19 | Pair affinity | 13 34 41 45 48 | 25 |
| Powerball | 2026-12-19 | Adaptive (self-tuning) | 5 18 21 56 58 | 23 |
| Powerball | 2026-12-19 | Random quick pick (control) | 49 53 56 57 69 | 25 |
| Mega Millions | 2026-12-18 | Pattern match | 10 19 33 42 49 | 21 |
| Mega Millions | 2026-12-18 | Consensus vote | 13 26 30 43 51 | 12 |
| Mega Millions | 2026-12-18 | Formula (frequency + due + hot) | 22 34 36 47 57 | 3 |
| Mega Millions | 2026-12-18 | Balanced profile | 16 21 40 41 58 | 17 |
| Mega Millions | 2026-12-18 | Overdue gaps | 1 20 39 50 69 | 9 |
| Mega Millions | 2026-12-18 | Hot streak (fast decay) | 24 29 32 45 60 | 1 |
| Mega Millions | 2026-12-18 | Pair affinity | 3 27 44 53 62 | 22 |
| Mega Millions | 2026-12-18 | Adaptive (self-tuning) | 2 5 48 63 68 | 16 |
| Mega Millions | 2026-12-18 | Random quick pick (control) | 18 22 25 28 30 | 14 |
