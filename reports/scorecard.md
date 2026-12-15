# Scorecard

Logged lines compared with the draws that actually happened. This is a record, not evidence that the next draw can be predicted. Every combination of a given game has the same odds. A result is treated as chance unless it clears **z >= 2.87**. That bar is corrected for the 24 z-scores on this card: the best of many scores clears a single-test bar by luck far more often than one score does.

White-ball chance is **25/69** for Powerball and **25/70** for Mega Millions (five picked numbers times five winning numbers, over the pool). The special ball hits with chance **1/26** and **1/24**. z uses the hypergeometric variance for white matches and the binomial variance for the special ball. The 95% interval is a normal approximation; with only a few scored draws it is wide and can fall outside the possible range.

Base prizes only. Power Play is not part of the $2 Powerball line. The Mega Millions $5 ticket includes a 2x-10x multiplier that is not in the draw feed, so it is not applied. Jackpots have no fixed base amount and are counted separately from the dollar total.

## Data

- **Powerball:** latest draw 2026-12-14, current through the last expected draw 2026-12-14.
- **Mega Millions:** latest draw 2026-12-11, current through the last expected draw 2026-12-11.

## By strategy

| Game | Strategy | Draws | White hits | Special ball | Prize vs cost | Best so far |
|---|---|---:|---|---|---|---|
| Powerball | Formula (frequency + due + hot) | 5 | 0.40 vs 0.36, z=+0.15, CI -0.09 to 0.89 | 0/5 (0.0%) vs 3.9%, z=-0.45 | $0 vs $10 | 1 white(s), special miss, $0 on 2026-12-12 |
| Powerball | Balanced profile | 5 | 0.20 vs 0.36, z=-0.65, CI -0.29 to 0.69 | 0/5 (0.0%) vs 3.9%, z=-0.45 | $0 vs $10 | 1 white(s), special miss, $0 on 2026-12-07 |
| Powerball | Overdue gaps | 5 | 0.00 vs 0.36, z=-1.44, CI -0.49 to 0.49 | 0/5 (0.0%) vs 3.9%, z=-0.45 | $0 vs $10 | 0 white(s), special miss, $0 on 2026-10-17 |
| Powerball | Hot streak (fast decay) | 5 | 0.40 vs 0.36, z=+0.15, CI -0.09 to 0.89 | 0/5 (0.0%) vs 3.9%, z=-0.45 | $0 vs $10 | 1 white(s), special miss, $0 on 2026-12-12 |
| Powerball | Pair affinity | 5 | 0.00 vs 0.36, z=-1.44, CI -0.49 to 0.49 | 0/5 (0.0%) vs 3.9%, z=-0.45 | $0 vs $10 | 0 white(s), special miss, $0 on 2026-10-17 |
| Powerball | Adaptive (self-tuning) | 4 | 0.00 vs 0.36, z=-1.29, CI -0.55 to 0.55 | 0/4 (0.0%) vs 3.9%, z=-0.40 | $0 vs $8 | 0 white(s), special miss, $0 on 2026-12-07 |
| Mega Millions | Formula (frequency + due + hot) | 3 | 0.33 vs 0.36, z=-0.07, CI -0.30 to 0.97 | 0/3 (0.0%) vs 4.2%, z=-0.36 | $0 vs $15 | 1 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Balanced profile | 3 | 0.00 vs 0.36, z=-1.11, CI -0.63 to 0.63 | 0/3 (0.0%) vs 4.2%, z=-0.36 | $0 vs $15 | 0 white(s), special miss, $0 on 2026-10-20 |
| Mega Millions | Overdue gaps | 3 | 0.33 vs 0.36, z=-0.07, CI -0.30 to 0.97 | 0/3 (0.0%) vs 4.2%, z=-0.36 | $0 vs $15 | 1 white(s), special miss, $0 on 2026-10-20 |
| Mega Millions | Hot streak (fast decay) | 3 | 0.67 vs 0.36, z=+0.96, CI 0.03 to 1.30 | 0/3 (0.0%) vs 4.2%, z=-0.36 | $0 vs $15 | 2 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Pair affinity | 3 | 0.33 vs 0.36, z=-0.07, CI -0.30 to 0.97 | 0/3 (0.0%) vs 4.2%, z=-0.36 | $0 vs $15 | 1 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Adaptive (self-tuning) | 2 | 0.50 vs 0.36, z=+0.36, CI -0.27 to 1.27 | 0/2 (0.0%) vs 4.2%, z=-0.29 | $0 vs $10 | 1 white(s), special miss, $0 on 2026-12-11 |

Across every scored line: **$0** in base prizes against **$143** in ticket cost.
The largest |z| on this card is **1.44**, under the 2.87 bar. That is what chance looks like on this sample.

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

### Mega Millions 2026-12-11

Winning numbers: **10 19 33 40 41** + Mega Ball **01**.
Closest logged line: **Hot streak (fast decay)** with 2 white hit(s) and a special-ball miss.
Winning white balls no logged strategy picked: **19 40 41**.
No logged line had Mega Ball 01.

Where those winning white balls sat in the history *before* this draw (365-day window, current matrix). Buckets are labels for this report, not a change to the picker. Formula rank 1 is the top of the default frequency/due/hot score.

| Ball | Bucket | Half | Decade | Formula rank | z freq | z due | z hot | Picked by any line |
|---:|---|---|---|---:|---:|---:|---:|---|
| 10 | hot | low | 0s | 7 | +0.70 | -0.94 | +2.73 | yes |
| 19 | mid-frequency | low | 10s | 43 | -0.19 | -0.52 | +0.09 | no |
| 33 | hot | low | 30s | 6 | +0.70 | -0.94 | +3.10 | yes |
| 40 | frequent | high | 30s | 22 | +0.70 | +0.34 | -0.37 | no |
| 41 | mid-frequency | high | 40s | 40 | -0.19 | +0.25 | -0.44 | no |

## What to try next time

Do not retune off the last draw. The adaptive strategy already replays earlier draws, searches a small weight grid, and adopts a change only when it beats the default by **z >= 3.01** (corrected for the 38 settings it tries). Logged hits and misses are not an extra training set. If the note below keeps the default, that is the result, not a placeholder.

- **Powerball:** white balls: no setting beat the default by a reliable margin (best of 38 settings looked like z=2.11, needs 3.01); winners ranked in top 50.8% on average; random = 50% | bonus ball: no setting beat the default by a reliable margin (best of 38 settings looked like z=1.68, needs 3.01); winners ranked in top 53.3% on average; random = 50%
- **Mega Millions:** white balls: no setting beat the default by a reliable margin (best of 38 settings looked like z=2.66, needs 3.01); winners ranked in top 51.4% on average; random = 50% | bonus ball: no setting beat the default by a reliable margin (best of 38 settings looked like z=1.01, needs 3.01); winners ranked in top 48.0% on average; random = 50%

On the latest scored draw for each game, the winning balls that nobody picked are spread across the buckets in the table above. One draw's hot or overdue labels are not a reason to add a rule. A cluster would still have to clear the z >= 3.01 bar on the walk-forward tuner before any weight moved.

## Waiting on a draw

| Game | Draw | Strategy | Whites | Special |
|---|---|---|---|---:|
| Mega Millions | 2026-12-15 | Formula (frequency + due + hot) | 26 30 48 49 51 | 16 |
| Mega Millions | 2026-12-15 | Balanced profile | 16 22 34 43 63 | 7 |
| Mega Millions | 2026-12-15 | Overdue gaps | 1 9 47 50 60 | 9 |
| Mega Millions | 2026-12-15 | Hot streak (fast decay) | 10 29 42 45 57 | 21 |
| Mega Millions | 2026-12-15 | Pair affinity | 5 13 25 52 68 | 6 |
| Mega Millions | 2026-12-15 | Adaptive (self-tuning) | 20 33 36 39 69 | 12 |
| Powerball | 2026-12-16 | Pattern match | 1 19 44 51 60 | 19 |
| Powerball | 2026-12-16 | Formula (frequency + due + hot) | 5 18 42 55 58 | 14 |
| Powerball | 2026-12-16 | Balanced profile | 6 27 36 48 57 | 12 |
| Powerball | 2026-12-16 | Overdue gaps | 10 20 30 59 63 | 26 |
| Powerball | 2026-12-16 | Hot streak (fast decay) | 2 33 38 49 68 | 25 |
| Powerball | 2026-12-16 | Pair affinity | 13 14 16 41 65 | 3 |
| Powerball | 2026-12-16 | Adaptive (self-tuning) | 3 4 21 56 64 | 23 |
| Powerball | 2026-12-16 | Random quick pick (control) | 17 20 35 48 63 | 13 |
