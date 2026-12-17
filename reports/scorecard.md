# Scorecard

Logged lines compared with the draws that actually happened. This is a record, not evidence that the next draw can be predicted. Every combination of a given game has the same odds. A result is treated as chance unless it clears **z >= 2.87**. That bar is corrected for the 24 z-scores on this card: the best of many scores clears a single-test bar by luck far more often than one score does.

White-ball chance is **25/69** for Powerball and **25/70** for Mega Millions (five picked numbers times five winning numbers, over the pool). The special ball hits with chance **1/26** and **1/24**. z uses the hypergeometric variance for white matches and the binomial variance for the special ball. The 95% interval is a normal approximation; with only a few scored draws it is wide and can fall outside the possible range.

Base prizes only. Power Play is not part of the $2 Powerball line. The Mega Millions $5 ticket includes a 2x-10x multiplier that is not in the draw feed, so it is not applied. Jackpots have no fixed base amount and are counted separately from the dollar total.

## Data

- **Powerball:** latest draw 2026-12-14, current through the last expected draw 2026-12-14.
- **Mega Millions:** latest draw 2026-12-15, current through the last expected draw 2026-12-15.

## By strategy

| Game | Strategy | Draws | White hits | Special ball | Prize vs cost | Best so far |
|---|---|---:|---|---|---|---|
| Powerball | Formula (frequency + due + hot) | 5 | 0.40 vs 0.36, z=+0.15, CI -0.09 to 0.89 | 0/5 (0.0%) vs 3.9%, z=-0.45 | $0 vs $10 | 1 white(s), special miss, $0 on 2026-12-12 |
| Powerball | Balanced profile | 5 | 0.20 vs 0.36, z=-0.65, CI -0.29 to 0.69 | 0/5 (0.0%) vs 3.9%, z=-0.45 | $0 vs $10 | 1 white(s), special miss, $0 on 2026-12-07 |
| Powerball | Overdue gaps | 5 | 0.00 vs 0.36, z=-1.44, CI -0.49 to 0.49 | 0/5 (0.0%) vs 3.9%, z=-0.45 | $0 vs $10 | 0 white(s), special miss, $0 on 2026-10-17 |
| Powerball | Hot streak (fast decay) | 5 | 0.40 vs 0.36, z=+0.15, CI -0.09 to 0.89 | 0/5 (0.0%) vs 3.9%, z=-0.45 | $0 vs $10 | 1 white(s), special miss, $0 on 2026-12-12 |
| Powerball | Pair affinity | 5 | 0.00 vs 0.36, z=-1.44, CI -0.49 to 0.49 | 0/5 (0.0%) vs 3.9%, z=-0.45 | $0 vs $10 | 0 white(s), special miss, $0 on 2026-10-17 |
| Powerball | Adaptive (self-tuning) | 4 | 0.00 vs 0.36, z=-1.29, CI -0.55 to 0.55 | 0/4 (0.0%) vs 3.9%, z=-0.40 | $0 vs $8 | 0 white(s), special miss, $0 on 2026-12-07 |
| Mega Millions | Formula (frequency + due + hot) | 4 | 0.25 vs 0.36, z=-0.38, CI -0.30 to 0.80 | 0/4 (0.0%) vs 4.2%, z=-0.42 | $0 vs $20 | 1 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Balanced profile | 4 | 0.25 vs 0.36, z=-0.38, CI -0.30 to 0.80 | 0/4 (0.0%) vs 4.2%, z=-0.42 | $0 vs $20 | 1 white(s), special miss, $0 on 2026-12-15 |
| Mega Millions | Overdue gaps | 4 | 0.50 vs 0.36, z=+0.51, CI -0.05 to 1.05 | 0/4 (0.0%) vs 4.2%, z=-0.42 | $0 vs $20 | 1 white(s), special miss, $0 on 2026-10-20 |
| Mega Millions | Hot streak (fast decay) | 4 | 0.75 vs 0.36, z=+1.41, CI 0.20 to 1.30 | 0/4 (0.0%) vs 4.2%, z=-0.42 | $0 vs $20 | 2 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Pair affinity | 4 | 0.25 vs 0.36, z=-0.38, CI -0.30 to 0.80 | 1/4 (25.0%) vs 4.2%, z=+2.09 | $5 vs $20 | 1 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Adaptive (self-tuning) | 3 | 0.33 vs 0.36, z=-0.07, CI -0.30 to 0.97 | 0/3 (0.0%) vs 4.2%, z=-0.36 | $0 vs $15 | 1 white(s), special miss, $0 on 2026-12-11 |

Across every scored line: **$5** in base prizes against **$173** in ticket cost.
The largest |z| on this card is **2.09**, under the 2.87 bar. That is what chance looks like on this sample.

## What we missed

### Powerball 2026-12-14

Winning numbers: **01 02 49 55 56** + Powerball **11**.
Closest logged lines tied at 1 white hit(s) and a special-ball miss: Formula (frequency + due + hot), Hot streak (fast decay).
Winning white balls no logged strategy picked: **02 49 55**.
No logged line had Powerball 11.

Where those winning white balls sat in the history *before* this draw (365-day window, current matrix). Buckets are labels for this report, not a change to the picker. Formula rank 1 is the top of the default frequency/due/hot score.

| Ball | Bucket | Half | Decade | Formula rank | z freq | z due | z hot | Picked by any line |
|---:|---|---|---|---:|---:|---:|---:|---|
| 01 | hot | low | 0s | 57 | -1.71 | -0.74 | +1.39 | yes |
| 02 | mid-frequency | low | 0s | 44 | -0.42 | +0.54 | -0.64 | no |
| 49 | mid-frequency | high | 40s | 30 | -0.10 | -0.01 | -0.02 | no |
| 55 | hot | high | 50s | 22 | +0.87 | -1.10 | +0.83 | no |
| 56 | frequent | high | 50s | 8 | +1.51 | +0.26 | +0.39 | yes |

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

- **Powerball:** white balls: no setting beat the default by a reliable margin (best of 38 settings looked like z=2.11, needs 3.01); winners ranked in top 50.8% on average; random = 50% | bonus ball: no setting beat the default by a reliable margin (best of 38 settings looked like z=1.68, needs 3.01); winners ranked in top 53.3% on average; random = 50%
- **Mega Millions:** white balls: no setting beat the default by a reliable margin (best of 38 settings looked like z=2.59, needs 3.01); winners ranked in top 51.6% on average; random = 50% | bonus ball: no setting beat the default by a reliable margin (best of 38 settings looked like z=0.78, needs 3.01); winners ranked in top 48.2% on average; random = 50%

On the latest scored draw for each game, the winning balls that nobody picked are spread across the buckets in the table above. One draw's hot or overdue labels are not a reason to add a rule. A cluster would still have to clear the z >= 3.01 bar on the walk-forward tuner before any weight moved.

## Waiting on a draw

| Game | Draw | Strategy | Whites | Special |
|---|---|---|---|---:|
| Powerball | 2026-12-16 | Pattern match | 1 19 44 51 60 | 19 |
| Powerball | 2026-12-16 | Formula (frequency + due + hot) | 5 18 42 55 58 | 14 |
| Powerball | 2026-12-16 | Balanced profile | 6 27 36 48 57 | 12 |
| Powerball | 2026-12-16 | Overdue gaps | 10 20 30 59 63 | 26 |
| Powerball | 2026-12-16 | Hot streak (fast decay) | 2 33 38 49 68 | 25 |
| Powerball | 2026-12-16 | Pair affinity | 13 14 16 41 65 | 3 |
| Powerball | 2026-12-16 | Adaptive (self-tuning) | 3 4 21 56 64 | 23 |
| Powerball | 2026-12-16 | Random quick pick (control) | 17 20 35 48 63 | 13 |
| Mega Millions | 2026-12-18 | Pattern match | 10 19 33 42 49 | 21 |
| Mega Millions | 2026-12-18 | Formula (frequency + due + hot) | 5 13 36 63 68 | 16 |
| Mega Millions | 2026-12-18 | Balanced profile | 11 22 34 47 62 | 17 |
| Mega Millions | 2026-12-18 | Overdue gaps | 1 20 39 50 69 | 9 |
| Mega Millions | 2026-12-18 | Hot streak (fast decay) | 24 29 32 45 58 | 1 |
| Mega Millions | 2026-12-18 | Pair affinity | 16 21 35 40 41 | 24 |
| Mega Millions | 2026-12-18 | Adaptive (self-tuning) | 26 30 43 48 51 | 12 |
| Mega Millions | 2026-12-18 | Random quick pick (control) | 1 22 26 45 52 | 5 |
| Powerball | 2026-12-19 | Pattern match | 1 19 44 51 60 | 19 |
| Powerball | 2026-12-19 | Formula (frequency + due + hot) | 5 18 42 55 58 | 14 |
| Powerball | 2026-12-19 | Balanced profile | 6 27 36 48 57 | 12 |
| Powerball | 2026-12-19 | Overdue gaps | 10 20 30 59 63 | 26 |
| Powerball | 2026-12-19 | Hot streak (fast decay) | 2 33 38 49 68 | 25 |
| Powerball | 2026-12-19 | Pair affinity | 13 14 16 41 65 | 3 |
| Powerball | 2026-12-19 | Adaptive (self-tuning) | 3 4 21 56 64 | 23 |
| Powerball | 2026-12-19 | Random quick pick (control) | 39 42 51 61 62 | 13 |
