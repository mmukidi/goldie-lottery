# Scorecard

Logged lines compared with the draws that actually happened. This is a record, not evidence that the next draw can be predicted. Every combination of a given game has the same odds. A result is treated as chance unless it clears **z >= 3.2**. That bar is corrected for the 36 z-scores on this card: the best of many scores clears a single-test bar by luck far more often than one score does.

White-ball chance is **25/69** for Powerball and **25/70** for Mega Millions (five picked numbers times five winning numbers, over the pool). The special ball hits with chance **1/26** and **1/24**. z uses the hypergeometric variance for white matches and the binomial variance for the special ball. White ranges are central 95% chance bands from the hypergeometric convolution. Special rates use exact 95% binomial intervals. Small samples are inconclusive.

Base prizes only. Power Play is not part of the $2 Powerball line. The Mega Millions $5 ticket includes a 2x-10x multiplier that is not in the draw feed, so it is not applied. Jackpots have no fixed base amount and are counted separately from the dollar total.

## Data

- **Powerball:** latest draw 2026-12-30, current through the last expected draw 2026-12-30.
- **Mega Millions:** latest draw 2026-12-29, current through the last expected draw 2026-12-29.

## By strategy

| Game | Strategy | Draws | White hits | Special ball | Prize vs cost | Best so far |
|---|---|---:|---|---|---|---|
| Powerball | Pattern match | 7 | 0.14 vs 0.36, z=-1.03, chance band 0.00 to 0.86 | 0/7 (0.0%) CI 0.0%–41.0% vs 3.9%, z=-0.53 | $0 vs $14 | 1 white(s), special miss, $0 on 2026-12-16 |
| Powerball | Consensus vote | 6 | 0.67 vs 0.36, z=+1.33, chance band 0.00 to 0.83 | 0/6 (0.0%) CI 0.0%–45.9% vs 3.9%, z=-0.49 | $0 vs $12 | 2 white(s), special miss, $0 on 2026-12-23 |
| Powerball | Formula (frequency + due + hot) | 12 | 0.17 vs 0.36, z=-1.21, chance band 0.08 to 0.67 | 1/12 (8.3%) CI 0.2%–38.5% vs 3.9%, z=+0.81 | $4 vs $24 | 1 white(s), special miss, $0 on 2026-12-12 |
| Powerball | Balanced profile | 12 | 0.50 vs 0.36, z=+0.85, chance band 0.08 to 0.67 | 0/12 (0.0%) CI 0.0%–26.5% vs 3.9%, z=-0.69 | $0 vs $24 | 1 white(s), special miss, $0 on 2026-12-07 |
| Powerball | Overdue gaps | 12 | 0.25 vs 0.36, z=-0.69, chance band 0.08 to 0.67 | 0/12 (0.0%) CI 0.0%–26.5% vs 3.9%, z=-0.69 | $0 vs $24 | 1 white(s), special miss, $0 on 2026-12-21 |
| Powerball | Hot streak (fast decay) | 12 | 0.25 vs 0.36, z=-0.69, chance band 0.08 to 0.67 | 0/12 (0.0%) CI 0.0%–26.5% vs 3.9%, z=-0.69 | $0 vs $24 | 1 white(s), special miss, $0 on 2026-12-12 |
| Powerball | Pair affinity | 12 | 0.17 vs 0.36, z=-1.21, chance band 0.08 to 0.67 | 1/12 (8.3%) CI 0.2%–38.5% vs 3.9%, z=+0.81 | $4 vs $24 | 1 white(s), special miss, $0 on 2026-12-26 |
| Powerball | Adaptive (self-tuning) | 11 | 0.18 vs 0.36, z=-1.06, chance band 0.09 to 0.73 | 0/11 (0.0%) CI 0.0%–28.5% vs 3.9%, z=-0.66 | $0 vs $22 | 1 white(s), special miss, $0 on 2026-12-19 |
| Powerball | Random quick pick (control) | 7 | 0.57 vs 0.36, z=+0.98, chance band 0.00 to 0.86 | 1/7 (14.3%) CI 0.4%–57.9% vs 3.9%, z=+1.44 | $4 vs $14 | 2 white(s), special miss, $0 on 2026-12-30 |
| Mega Millions | Pattern match | 4 | 0.00 vs 0.36, z=-1.28, chance band 0.00 to 1.00 | 0/4 (0.0%) CI 0.0%–60.2% vs 4.2%, z=-0.42 | $0 vs $20 | 0 white(s), special miss, $0 on 2026-12-18 |
| Mega Millions | Consensus vote | 4 | 0.50 vs 0.36, z=+0.51, chance band 0.00 to 1.00 | 0/4 (0.0%) CI 0.0%–60.2% vs 4.2%, z=-0.42 | $0 vs $20 | 1 white(s), special miss, $0 on 2026-12-22 |
| Mega Millions | Formula (frequency + due + hot) | 8 | 0.38 vs 0.36, z=+0.09, chance band 0.00 to 0.75 | 0/8 (0.0%) CI 0.0%–36.9% vs 4.2%, z=-0.59 | $0 vs $40 | 1 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Balanced profile | 8 | 0.38 vs 0.36, z=+0.09, chance band 0.00 to 0.75 | 0/8 (0.0%) CI 0.0%–36.9% vs 4.2%, z=-0.59 | $0 vs $40 | 1 white(s), special miss, $0 on 2026-12-15 |
| Mega Millions | Overdue gaps | 8 | 0.50 vs 0.36, z=+0.72, chance band 0.00 to 0.75 | 0/8 (0.0%) CI 0.0%–36.9% vs 4.2%, z=-0.59 | $0 vs $40 | 1 white(s), special miss, $0 on 2026-10-20 |
| Mega Millions | Hot streak (fast decay) | 8 | 0.50 vs 0.36, z=+0.72, chance band 0.00 to 0.75 | 0/8 (0.0%) CI 0.0%–36.9% vs 4.2%, z=-0.59 | $0 vs $40 | 2 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Pair affinity | 8 | 0.25 vs 0.36, z=-0.54, chance band 0.00 to 0.75 | 1/8 (12.5%) CI 0.3%–52.7% vs 4.2%, z=+1.18 | $5 vs $40 | 1 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Adaptive (self-tuning) | 7 | 0.43 vs 0.36, z=+0.34, chance band 0.00 to 0.86 | 0/7 (0.0%) CI 0.0%–41.0% vs 4.2%, z=-0.55 | $0 vs $35 | 1 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Random quick pick (control) | 4 | 0.25 vs 0.36, z=-0.38, chance band 0.00 to 1.00 | 0/4 (0.0%) CI 0.0%–60.2% vs 4.2%, z=-0.42 | $0 vs $20 | 1 white(s), special miss, $0 on 2026-12-29 |

Hypothetical cost of all experiments, including controls: **$17** in base prizes against **$477** in ticket cost.
The largest |z| on this card is **1.44**, under the 3.2 bar. That is what chance looks like on this sample.

## Closest strategies

Closeness (0-100) has two parts. **Numbers** (0-60): exact matches, near misses (off by one) and the bonus ball. **Shape** (0-40): the odd/even and low/high split, the sum and the decades of the winning numbers. Only the number part can show a strategy beating luck; shape points come from building typical-looking lines, which every Goldie strategy does.

### Powerball

Random line: numbers 6.62, shape 20.59 for a random line of typical shape (total 27.31).

| Rank | Strategy | Draws | Total | Numbers | Shape | Last 10 | Best | Numbers vs luck |
|---:|---|---:|---:|---:|---:|---:|---|---|
| 1 | Consensus vote | 6 | 29.6 | 10.7 | 18.9 | 29.6 | 41.6 on 2026-12-23 (6 21 55 57 64 + 14) | fits chance (z +1.61) |
| 2 | Balanced profile | 12 | 27.1 | 6.9 | 20.2 | 26.5 | 40.4 on 2026-12-07 (3 18 36 57 64 + 14) | fits chance (z +0.17) |
| 3 | Hot streak (fast decay) | 12 | 25.7 | 5.8 | 19.9 | 26.2 | 40.5 on 2026-12-12 (1 19 38 60 68 + 19) | fits chance (z -0.44) |
| 4 | Random quick pick (control) | 7 | 25.7 | 9.3 | 16.5 | 25.7 | 42.6 on 2026-12-30 (8 22 32 46 49 + 18) | fits chance (z +1.14) |
| 5 | Overdue gaps | 12 | 24.3 | 6.3 | 17.9 | 24.0 | 38.7 on 2026-12-07 (10 20 30 59 63 + 26) | fits chance (z -0.16) |
| 6 | Formula (frequency + due + hot) | 12 | 23.8 | 5.8 | 18.0 | 25.0 | 39.9 on 2026-12-26 (5 28 36 63 64 + 3) | fits chance (z -0.44) |
| 7 | Adaptive (self-tuning) | 11 | 23.8 | 4.4 | 19.4 | 24.0 | 38.1 on 2026-12-14 (3 21 42 44 58 + 23) | fits chance (z -1.21) |
| 8 | Pair affinity | 12 | 21.0 | 4.8 | 16.2 | 20.1 | 31.0 on 2026-12-16 (13 14 16 41 65 + 3) | fits chance (z -1.00) |
| 9 | Pattern match | 7 | 18.9 | 2.4 | 16.5 | 18.9 | 28.5 on 2026-12-16 (1 19 44 51 60 + 19) | fits chance (z -1.80) |

### Mega Millions

Random line: numbers 6.59, shape 20.65 for a random line of typical shape (total 27.29).

| Rank | Strategy | Draws | Total | Numbers | Shape | Last 10 | Best | Numbers vs luck |
|---:|---|---:|---:|---:|---:|---:|---|---|
| 1 | Consensus vote | 4 | 33.9 | 9.8 | 24.1 | 33.9 | 54.0 on 2026-12-25 (2 26 30 43 63 + 12) | fits chance (z +1.03) |
| 2 | Pair affinity | 8 | 33.5 | 7.2 | 26.3 | 33.5 | 47.1 on 2026-12-15 (5 13 25 52 68 + 6) | fits chance (z +0.30) |
| 3 | Balanced profile | 8 | 32.7 | 7.1 | 25.6 | 32.7 | 39.9 on 2026-12-25 (3 19 40 52 62 + 17) | fits chance (z +0.25) |
| 4 | Pattern match | 4 | 29.5 | 5.8 | 23.8 | 29.5 | 38.0 on 2026-12-25 (10 17 33 48 50 + 13) | fits chance (z -0.27) |
| 5 | Overdue gaps | 8 | 28.7 | 8 | 20.7 | 28.7 | 37.8 on 2026-12-15 (1 9 47 50 60 + 9) | fits chance (z +0.65) |
| 6 | Hot streak (fast decay) | 8 | 28.2 | 7 | 21.2 | 28.2 | 49.1 on 2026-12-11 (10 33 42 45 49 + 21) | fits chance (z +0.19) |
| 7 | Random quick pick (control) | 4 | 27.4 | 6.2 | 21.1 | 27.4 | 43.6 on 2026-12-29 (16 18 26 41 52 + 8) | fits chance (z -0.11) |
| 8 | Formula (frequency + due + hot) | 8 | 25.3 | 6.6 | 18.7 | 25.3 | 35.8 on 2026-12-29 (2 18 47 51 63 + 6) | fits chance (z +0.02) |
| 9 | Adaptive (self-tuning) | 7 | 23.8 | 6 | 17.8 | 23.8 | 36.3 on 2026-12-11 (20 33 36 39 69 + 12) | fits chance (z -0.25) |

## What we missed

### Powerball 2026-12-30

Winning numbers: **08 11 22 30 58** + Powerball **10**.
Closest logged line: **Random quick pick (control)** with 2 white hit(s) and a special-ball miss.
Winning white balls no logged strategy picked: **11**.
No logged line had Powerball 10.

Where those winning white balls sat in the history *before* this draw (365-day window, current matrix). Buckets are labels for this report, not a change to the picker. Formula rank 1 is the top of the default frequency/due/hot score.

| Ball | Bucket | Half | Decade | Formula rank | z freq | z due | z hot | Picked by any line |
|---:|---|---|---|---:|---:|---:|---:|---|
| 08 | mid-frequency | low | 0s | 36 | -0.10 | -0.21 | -0.04 | yes |
| 11 | mid-frequency | low | 10s | 49 | -0.41 | -0.38 | -0.48 | no |
| 22 | overdue | low | 20s | 67 | -2.00 | +1.71 | -1.92 | yes |
| 30 | overdue | low | 20s | 24 | +0.22 | +2.38 | -1.41 | yes |
| 58 | hot | high | 50s | 3 | +1.81 | -0.71 | +1.36 | yes |

### Mega Millions 2026-12-29

Winning numbers: **02 08 28 52 55** + Mega Ball **05**.
Closest logged lines tied at 1 white hit(s) and a special-ball miss: Formula (frequency + due + hot), Balanced profile, Pair affinity, Random quick pick (control).
Winning white balls no logged strategy picked: **08 28**.
No logged line had Mega Ball 05.

Where those winning white balls sat in the history *before* this draw (365-day window, current matrix). Buckets are labels for this report, not a change to the picker. Formula rank 1 is the top of the default frequency/due/hot score.

| Ball | Bucket | Half | Decade | Formula rank | z freq | z due | z hot | Picked by any line |
|---:|---|---|---|---:|---:|---:|---:|---|
| 02 | mid-frequency | low | 0s | 24 | +0.23 | +0.02 | +0.38 | yes |
| 08 | cold | low | 0s | 67 | -1.40 | -0.38 | -0.87 | no |
| 28 | cold | low | 20s | 69 | -1.81 | -0.14 | -0.76 | no |
| 52 | mid-frequency | high | 50s | 41 | +0.23 | -0.46 | -0.65 | yes |
| 55 | frequent | high | 50s | 26 | +0.64 | -0.86 | +0.34 | yes |

## What to try next time

Do not retune off the last draw. The adaptive strategy already replays earlier draws, searches a small weight grid, and adopts a change only when it beats the default by **z >= 3.01** (corrected for the 38 settings it tries). Logged hits and misses are not an extra training set. If the note below keeps the default, that is the result, not a placeholder.

- **Powerball:** white balls: no setting beat the default by a reliable margin (best of 38 settings looked like z=2.61, needs 3.01); winners ranked in top 51.5% on average; random = 50% | bonus ball: no setting beat the default by a reliable margin (best of 38 settings looked like z=1.81, needs 3.01); winners ranked in top 53.4% on average; random = 50%
- **Mega Millions:** white balls: no setting beat the default by a reliable margin (best of 38 settings looked like z=2.27, needs 3.01); winners ranked in top 50.8% on average; random = 50% | bonus ball: no setting beat the default by a reliable margin (best of 38 settings looked like z=0.78, needs 3.01); winners ranked in top 51.6% on average; random = 50%

On the latest scored draw for each game, the winning balls that nobody picked are spread across the buckets in the table above. One draw's hot or overdue labels are not a reason to add a rule. A cluster would still have to clear the z >= 3.01 bar on the walk-forward tuner before any weight moved.

## Waiting on a draw

| Game | Draw | Strategy | Whites | Special |
|---|---|---|---|---:|
| Mega Millions | 2027-01-01 | Pattern match | 10 17 33 48 50 | 6 |
| Mega Millions | 2027-01-01 | Consensus vote | 5 26 34 36 51 | 12 |
| Mega Millions | 2027-01-01 | Formula (frequency + due + hot) | 13 22 42 43 47 | 3 |
| Mega Millions | 2027-01-01 | Balanced profile | 3 16 40 52 63 | 17 |
| Mega Millions | 2027-01-01 | Overdue gaps | 1 6 39 56 69 | 9 |
| Mega Millions | 2027-01-01 | Hot streak (fast decay) | 18 28 32 45 65 | 13 |
| Mega Millions | 2027-01-01 | Pair affinity | 4 21 38 53 62 | 24 |
| Mega Millions | 2027-01-01 | Adaptive (self-tuning) | 2 30 49 55 68 | 16 |
| Mega Millions | 2027-01-01 | Random quick pick (control) | 10 14 22 30 66 | 19 |
| Powerball | 2027-01-02 | Pattern match | 1 19 28 55 58 | 25 |
| Powerball | 2027-01-02 | Consensus vote | 3 18 21 51 56 | 14 |
| Powerball | 2027-01-02 | Formula (frequency + due + hot) | 4 14 59 63 64 | 3 |
| Powerball | 2027-01-02 | Balanced profile | 5 27 36 48 60 | 12 |
| Powerball | 2027-01-02 | Overdue gaps | 20 24 26 37 61 | 26 |
| Powerball | 2027-01-02 | Hot streak (fast decay) | 8 11 40 43 66 | 19 |
| Powerball | 2027-01-02 | Pair affinity | 13 16 50 54 65 | 1 |
| Powerball | 2027-01-02 | Adaptive (self-tuning) | 6 17 42 44 57 | 23 |
| Powerball | 2027-01-02 | Random quick pick (control) | 26 30 33 50 54 | 5 |
