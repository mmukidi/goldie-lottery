# Scorecard

Logged lines compared with the draws that actually happened. This is a record, not evidence that the next draw can be predicted. Every combination of a given game has the same odds. A result is treated as chance unless it clears **z >= 2.87**. That bar is corrected for the 24 z-scores on this card: the best of many scores clears a single-test bar by luck far more often than one score does.

White-ball chance is **25/69** for Powerball and **25/70** for Mega Millions (five picked numbers times five winning numbers, over the pool). The special ball hits with chance **1/26** and **1/24**. z uses the hypergeometric variance for white matches and the binomial variance for the special ball. The 95% interval is a normal approximation; with only a few scored draws it is wide and can fall outside the possible range.

Base prizes only. Power Play is not part of the $2 Powerball line. The Mega Millions $5 ticket includes a 2x-10x multiplier that is not in the draw feed, so it is not applied. Jackpots have no fixed base amount and are counted separately from the dollar total.

## Data

- **Powerball:** latest draw 2026-12-12, current through the last expected draw 2026-12-12.
- **Mega Millions:** latest draw 2026-12-11, current through the last expected draw 2026-12-11.

## By strategy

| Game | Strategy | Draws | White hits | Special ball | Prize vs cost | Best so far |
|---|---|---:|---|---|---|---|
| Powerball | Formula (frequency + due + hot) | 4 | 0.25 vs 0.36, z=-0.40, CI -0.30 to 0.80 | 0/4 (0.0%) vs 3.9%, z=-0.40 | $0 vs $8 | 1 white(s), special miss, $0 on 2026-12-12 |
| Powerball | Balanced profile | 4 | 0.25 vs 0.36, z=-0.40, CI -0.30 to 0.80 | 0/4 (0.0%) vs 3.9%, z=-0.40 | $0 vs $8 | 1 white(s), special miss, $0 on 2026-12-07 |
| Powerball | Overdue gaps | 4 | 0.00 vs 0.36, z=-1.29, CI -0.55 to 0.55 | 0/4 (0.0%) vs 3.9%, z=-0.40 | $0 vs $8 | 0 white(s), special miss, $0 on 2026-10-17 |
| Powerball | Hot streak (fast decay) | 4 | 0.25 vs 0.36, z=-0.40, CI -0.30 to 0.80 | 0/4 (0.0%) vs 3.9%, z=-0.40 | $0 vs $8 | 1 white(s), special miss, $0 on 2026-12-12 |
| Powerball | Pair affinity | 4 | 0.00 vs 0.36, z=-1.29, CI -0.55 to 0.55 | 0/4 (0.0%) vs 3.9%, z=-0.40 | $0 vs $8 | 0 white(s), special miss, $0 on 2026-10-17 |
| Powerball | Adaptive (self-tuning) | 3 | 0.00 vs 0.36, z=-1.12, CI -0.64 to 0.64 | 0/3 (0.0%) vs 3.9%, z=-0.35 | $0 vs $6 | 0 white(s), special miss, $0 on 2026-12-07 |
| Mega Millions | Formula (frequency + due + hot) | 3 | 0.33 vs 0.36, z=-0.07, CI -0.30 to 0.97 | 0/3 (0.0%) vs 4.2%, z=-0.36 | $0 vs $15 | 1 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Balanced profile | 3 | 0.00 vs 0.36, z=-1.11, CI -0.63 to 0.63 | 0/3 (0.0%) vs 4.2%, z=-0.36 | $0 vs $15 | 0 white(s), special miss, $0 on 2026-10-20 |
| Mega Millions | Overdue gaps | 3 | 0.33 vs 0.36, z=-0.07, CI -0.30 to 0.97 | 0/3 (0.0%) vs 4.2%, z=-0.36 | $0 vs $15 | 1 white(s), special miss, $0 on 2026-10-20 |
| Mega Millions | Hot streak (fast decay) | 3 | 0.67 vs 0.36, z=+0.96, CI 0.03 to 1.30 | 0/3 (0.0%) vs 4.2%, z=-0.36 | $0 vs $15 | 2 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Pair affinity | 3 | 0.33 vs 0.36, z=-0.07, CI -0.30 to 0.97 | 0/3 (0.0%) vs 4.2%, z=-0.36 | $0 vs $15 | 1 white(s), special miss, $0 on 2026-12-11 |
| Mega Millions | Adaptive (self-tuning) | 2 | 0.50 vs 0.36, z=+0.36, CI -0.27 to 1.27 | 0/2 (0.0%) vs 4.2%, z=-0.29 | $0 vs $10 | 1 white(s), special miss, $0 on 2026-12-11 |

Across every scored line: **$0** in base prizes against **$131** in ticket cost.
The largest |z| on this card is **1.29**, under the 2.87 bar. That is what chance looks like on this sample.

## What we missed

### Powerball 2026-12-12

Winning numbers: **19 33 51 54 55** + Powerball **25**.
Closest logged lines tied at 1 white hit(s) and a special-ball miss: Formula (frequency + due + hot), Hot streak (fast decay).
Winning white balls no logged strategy picked: **33 54 55**.
No logged line had Powerball 25.

Where those winning white balls sat in the history *before* this draw (365-day window, current matrix). Buckets are labels for this report, not a change to the picker. Formula rank 1 is the top of the default frequency/due/hot score.

| Ball | Bucket | Half | Decade | Formula rank | z freq | z due | z hot | Picked by any line |
|---:|---|---|---|---:|---:|---:|---:|---|
| 19 | hot | low | 10s | 20 | +0.54 | -1.12 | +1.60 | yes |
| 33 | cold | low | 30s | 61 | -1.06 | -0.37 | -0.37 | no |
| 51 | hot | high | 50s | 12 | +0.54 | -0.74 | +2.00 | yes |
| 54 | mid-frequency | high | 50s | 41 | -0.42 | +0.66 | -0.55 | no |
| 55 | overdue | high | 50s | 22 | +0.54 | +0.76 | -0.16 | no |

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

- **Powerball:** white balls: no setting beat the default by a reliable margin (best of 38 settings looked like z=2.17, needs 3.01); winners ranked in top 51.1% on average; random = 50% | bonus ball: no setting beat the default by a reliable margin (best of 38 settings looked like z=1.44, needs 3.01); winners ranked in top 53.3% on average; random = 50%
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
| Powerball | 2026-12-14 | Formula (frequency + due + hot) | 4 18 51 56 57 | 14 |
| Powerball | 2026-12-14 | Balanced profile | 5 11 36 59 64 | 12 |
| Powerball | 2026-12-14 | Overdue gaps | 10 20 30 63 65 | 26 |
| Powerball | 2026-12-14 | Hot streak (fast decay) | 1 19 38 60 68 | 19 |
| Powerball | 2026-12-14 | Pair affinity | 6 17 27 48 50 | 5 |
| Powerball | 2026-12-14 | Adaptive (self-tuning) | 3 21 42 44 58 | 23 |
