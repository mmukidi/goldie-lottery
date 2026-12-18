# goldie-lottery

For-fun Powerball and Mega Millions record. No formula predicts lottery draws.

**Daily report:** [reports/daily.md](reports/daily.md)

**Website:** [https://mmukidi.github.io/goldie-lottery/](https://mmukidi.github.io/goldie-lottery/) once GitHub Pages is enabled (see below).

## Run the predictor

```bash
python3 lotto_predictor.py
```

Python 3.9 or newer. The script itself is the standard library only. `pip install -r requirements.txt` adds the optional Excel workbook (`openpyxl`). Research scripts (`lotto_fusion.py`, `lotto_neural.py`, `lotto_patterns.py`) need `pip install -r requirements-research.txt`.

| Command | What it does |
|---|---|
| `python3 lotto_predictor.py` | Refreshes draws, self-tunes, prints guesses, logs them if the cutoff is still open |
| `python3 update_data.py --log-picks` | Refresh, log, score, rewrite the daily report and the static site |
| `--remind` | Only acts if a draw is tomorrow (ET) |
| `--review [K]` | Where the model ranked the last K winning draws |
| `--audit [N]` | Does self-tuning beat the default on the last N draws? |
| `--backtest` | Walk-forward test of the five fixed strategies |
| `--date YYYY-MM-DD` | What would it have guessed for that date? |
| `--ingest GAME FILE` | Add current-matrix draws from a text or JSON file |
| `--no-update`, `--no-learn`, `--no-workbook`, `--game`, `--days`, `--learn-window` | Options |
| `lotto_fusion.py GAME --sync-long` | Kept so old commands still run. It no longer merges a second file; use `update_data.py` |

`powerball_predictor.py` and `megamillions_predictor.py` are the same script locked to one game.

## One draw history

`update_data.py` is the only refresh. It pulls NY Open Data (Powerball `d6yy-54nr`, Mega Millions `5xaw-6ayf`), dedupes by draw date, and writes:

| File | What it holds |
|---|---|
| `data/powerball_draws.csv` | Every kept Powerball draw since 2015-10-07 (whites 1–69, Powerball 1–26) |
| `data/megamillions_draws.csv` | Current Mega Millions matrix since 2025-04-08 (whites 1–70, Mega Ball 1–24) |
| `data/megamillions_bonus25.csv` | Older Mega Millions draws, kept separate: 2017-10-31 through 2025-04-07 (Mega Ball 1–25) |
| `data/megamillions_old_format_2025.csv` | Regenerated 2025 slice of the bonus-25 file, for the study workbook |

Draws from older matrices (Powerball before 2015-10-07, Mega Millions before 2017-10-31) are ignored even when their numbers happen to fall in today's ranges. A row inside a kept era with a ball out of range, or without five distinct whites, is skipped and counted. An existing date is never overwritten. If the feed includes a Power Play or Megaplier value, that multiplier is stored and shown; it is not applied to prizes.

Running the refresh twice in a row does not change the files once they match the feed. It prints how far the latest stored draw is behind the last draw that should already have happened.

Every script reads through that store: `load_draws` for the current matrix (predictor, windows, patterns, study, dashboard) and `load_history` for the full kept history (fusion and neural). The old `long_*.csv` copies are not written anymore.

```bash
python3 update_data.py --log-picks
```

## Log, score, report

Guesses are appended to `data/picks_log.csv` only before **10:00 PM ET** on the draw date, which is the sales cutoff already used by the predictor, and only when that draw is not already in the file. One set per game per draw date. A later run does not add or edit those lines.

After the refresh, new results are scored into `data/picks_scored.csv`: white matches, special-ball match, numbers hit and missed, prize tier, and the published base prize. Powerball is the $2 base chart (Power Play is extra and is not included). Mega Millions since 2025-04-08 is the $5 base chart. The $5 ticket's per-play multiplier is not in the draw feed, so it is not applied. Scoring a file twice does not add a second row.

`reports/scorecard.md` is the long scorecard (averages against 25/69 and 25/70, special-ball rates against 1/26 and 1/24, prize versus cost, and a z-score). `reports/daily.md` is the short page, with Powerball and Mega Millions in separate sections. The website opens on both games together, then one tab per game. Each game opens with the next draw: the advertised jackpot, how many lines to play, and how many upcoming drawings that budget covers. Under $100 million the cap is 1 line on the next drawing. From $100 million to $200 million it is 2 lines on that drawing. From $200 million to $500 million it is 2 lines on each of the next 2 drawings. At $500 million and above it is 3 lines on each of the next 3 drawings, and it stops there. Only the nearest draw's lines are logged. Later drawings stay in the budget and get their numbers the morning of that draw.

Lines logged for the same draw do not share a white ball, and each line uses a different bonus ball. Adaptive claims numbers first, then the formula, then balanced, overdue, hot, and pairs. A later strategy takes its best combo from what is left and keeps its shape filters until those filters have to loosen. That covers more numbers. Each line still has the same jackpot odds. Backtests still score each strategy on its own, without this spread. The rest of each section is the latest result, how the logged lines did, the last 10 draws, the scorecard against random, what we missed, and what the adaptive tuner would do. The tuner adopts a weight only at z >= 3.01, a bar corrected for the 38 settings it tries.

Every pick set also logs **Random quick pick (control)**: a uniform random line seeded by game and draw date. It is never inside the spending cap. It is scored like any strategy, so the scorecard compares each strategy with a line you could have bought at the counter, not only with the theoretical average. A copy of each day's page is kept at `reports/archive/YYYY-MM-DD.md`.

## Schedule

GitHub Actions runs `.github/workflows/refresh-draws.yml` every hour at :17, and whenever someone starts it with "Run workflow". Scheduled runs used to be two a day, but GitHub delayed them by hours and skipped some (runs meant for 11:20 UTC started at 04:18 and 08:15), which left the December 11 Mega Millions draw out of the record and allowed a 7-week gap in the pick log. Hourly runs make a missed slot cheap. Every run is idempotent: a logged pick set is never rewritten, and the repo gets a commit only when something under `data/` changed. The site is rebuilt and deployed on every run.

When NY Open Data is still missing the last expected draw, the refresh reads it from an official page instead: the Virginia Lottery's Powerball results file and megamillions.com's latest-draw service (the same call the jackpot uses). A date that is already stored is never overwritten, so the two sources cannot fight.

After each refresh, `lotto_health.py` checks the record. If a draw is still missing 12 hours after it was drawn, if the last draw has no logged picks, or if tonight's picks are not logged by 6 PM ET, the workflow opens a GitHub issue titled "Lottery record needs attention" (or comments on the open one when the list of problems changes), and closes it once everything is current.

The site also marks a next-draw card stale once its draw time has passed, both when the page is built and in the browser.

The commit is made as `github-actions[bot]` with the message `Refresh Powerball and Mega Millions draws and daily report`. The workflow uses the built-in `GITHUB_TOKEN` (`contents: write` to push, `issues: write` for the health issue, `pages: write` and `id-token: write` to deploy). Two optional secrets, `GOOGLE_SERVICE_ACCOUNT_JSON` and `GOOGLE_SHEET_ID`, turn on `lotto_sheet.py`, which rewrites the pick log, the scored lines and both draw files into tabs of a Google Sheet on every run. Without them that step logs that it was skipped.

### What to turn on once

1. **Settings → Actions → General → Workflow permissions → Read and write permissions.** The workflow asks for write, and the repository setting is the ceiling. Leave "Allow GitHub Actions to create and approve pull requests" off; this job pushes to the default branch instead.
2. **The default branch must accept that push.** If branch protection or a ruleset requires a pull request or a review, add a bypass for `github-actions[bot]` or the push will be rejected and the site will not update.
3. **Settings → Pages → Build and deployment → Source: GitHub Actions.** Save. The first successful scheduled or manual run then publishes [https://mmukidi.github.io/goldie-lottery/](https://mmukidi.github.io/goldie-lottery/). The `github-pages` environment is created by that source setting. No custom domain and no extra token.
4. Actions must be enabled for the repository. No repository secrets are required.
5. Optional, for the Google Sheet copy: create a Google Cloud service account, share the sheet with its email as Editor, and add the secrets `GOOGLE_SERVICE_ACCOUNT_JSON` (the key file's contents) and `GOOGLE_SHEET_ID` (the id in the sheet's URL).

Until Pages is set to GitHub Actions, the deploy step fails even though the data commit can succeed. After it is set, each scheduled run and each manual run deploys the site.

Pull requests and pushes only run the unit tests. They do not refresh data or deploy.

## Website

The site is static HTML and CSS generated by `lotto_site.py` from the committed reports, plus one inline script that marks a next-draw card once that draw's clock time has passed. It does not load fonts, remote scripts, or analytics.

Three tabs:

- **Both games** is the landing tab. Powerball and Mega Millions sit side by side: next draw, 10:00 PM ET cutoff, advertised annuity and cash value, the line or lines inside the spending cap, and the rest of the logged lines.
- **Powerball** and **Mega Millions** each put past winning numbers beside the logged lines for that draw. Matched balls are marked. A scorecard compares each strategy with random. A second view tallies the last year of winning draws, separately for white balls and the bonus ball, as Red Hot, Hot, Warm, and Cold. Those tiers are history. Every combination still has the same odds.

Jackpots are read from powerball.com and megamillions.com when the report is refreshed. Powerball's site often returns brotli. The scheduled job installs the `brotli` package so that response can be read. If the homepage has no jackpot number, the refresh uses the next-drawing card on the same site. A game that fails to load keeps its previous figure.

Locally, after `python3 update_data.py --log-picks`:

```bash
python3 -m http.server 8765 --directory site
```

## Adding picks to your NC Lottery cart

The site publishes `picks.json` with the next draw's lines for each game. The Chrome extension in `extension/` reads it on nclottery.com's Powerball and Mega Millions pages and adds the ticked lines to your cart. It never checks out. See `extension/README.md` to install it.

## Better suggestions (December 2026)

- **Closeness score (0-100)** on the scorecard and the site.
  - **Numbers part (0-60):** exact matches, near misses (off by one) and the bonus ball. It is compared with a random line (chance about 6.6), and only this part can show a strategy beating luck.
  - **Shape part (0-40):** the odd/even and low/high split, the sum and the decades of the winning numbers. It is compared with a random line of the same typical shape (about 20.6). Every Goldie strategy builds typical-looking lines, so shape points are earned by design.
  - See `lotto_closeness.py`.
- **Consensus vote** is a new strategy, played second after Pattern match. Every strategy ranks all the numbers and each number collects Borda votes. The line uses the top vote-getters that best fit the shape of recent draws.
- **Key-number wheel** (`lotto_wheel.py`). When the jackpot plan plays 2 or more lines, the lines come from the Consensus vote's top numbers, arranged so that small groups of them share a line:
  - 3 lines: 7 key numbers, and any 2 drawn sit on one line.
  - 4 lines: 6 keys with any 3 drawn on one line, or 8 keys with any 2.
  - 5 lines: 7 keys, and any 3 drawn sit on one line.
  - 2 lines can't guarantee anything: the best is 14 of 15 pairs from 6 keys. A wheel is played only when its size matches the plan.
- **Freshness rule.** Each strategy's line changes at least 2 numbers from its previous line. Before this, the Dec 19 Powerball lines were identical to Dec 16's.
- **Fewer co-winners.** Among lines whose value is within 2% of the best, the one with the fewest popular patterns wins: birthdays, 7 or 11, rows of multiples of 5, runs, even spacing, shared last digits, a past winning line. It doesn't change the odds, only how many people would share a prize.
- **Past-year check for your numbers.** `picks.json` now carries the last year of draws and the prize table. The extension shows under each of your lines how it would have done over the past year.

Walk-forward backtest, every draw since October 2015 (Powerball, 1,407 draws) and since April 2025 (Mega Millions, 137 draws), one line per strategy per draw:

| Powerball | White matches (chance 0.362) | Number closeness (chance 6.62) | Shape (typical random 20.6) |
|---|---|---|---|
| Pattern match | 0.381 | 7.04 (z +2.5) | 20.1 |
| Balanced profile | 0.372 | 7.00 (z +2.3) | 23.2 |
| Hot streak | 0.376 | 6.86 (z +1.4) | 20.6 |
| Consensus vote | 0.362 | 6.85 (z +1.4) | 20.6 |
| Formula | 0.370 | 6.80 (z +1.1) | 20.6 |
| Pair affinity | 0.353 | 6.65 (z +0.2) | 20.2 |
| Overdue gaps | 0.360 | 6.35 (z -1.7) | 20.6 |
| Random line | 0.345 | 6.49 | 18.1 |

With 16 strategy tests across the two games, none clears the corrected bar (about z 3). Every strategy is consistent with chance.

## Patterns

`lotto_patterns.py` scans the last 10, 25, 50 and 100 draws of each game for:

- repeats from the previous draw
- consecutive numbers
- odd/even and low/high splits
- the sum
- decades covered
- shared last digits and the most common last digit
- evenly spaced runs
- hot numbers and numbers not drawn at all
- pairs and triples drawn together more than once
- numbers that tend to follow the latest draw's numbers
- long gaps and the typical gaps between sorted numbers
- bonus-ball favourites, repeats and odd/even

Each pattern is set beside what a fair draw gives over the same draws. The comparison uses exact binomial and Poisson tails, and the "hottest of 69" style findings are adjusted for being the largest of many. A pattern is marked "stands out" only above a z bar corrected for the roughly 72 patterns checked. On 200 simulated random histories that happened 4% of the time.

**Pattern match** is the first line logged and the first line played. It takes the 20 strongest numbers from the last 10/25/50/100 draws, with extra weight on followers of the latest draw and recurring pairs. From those it picks the 5-number line that best fits the shape of the last 25 draws.

Walk-forward backtest on every Powerball draw since October 2015 (1,404 draws), one line per draw:

| Strategy | Avg white matches (chance 0.362) | z |
|---|---|---|
| Pattern match | 0.380 | +1.15 |
| Formula | 0.370 | +0.54 |
| Hot streak | 0.374 | +0.77 |
| Random | 0.390 | +1.87 |

All are within chance. The site's **Patterns** tab shows the current scan and what Pattern match is aiming for.

## How it learns

Every predictor run replays the last 60 draws using only earlier history, measures how highly the formula ranked the numbers that won (50% is no better than random), and searches a small grid of weights. A new setting is adopted only if it beats the default by z >= 3.01. That bar is Bonferroni-corrected: with 38 settings tried, a flat z >= 2.5 would adopt pure noise about 1 run in 4. Otherwise the default stays. Lottery draws are random, so expect the result to stay near 50%.

## Files

- `data/picks_log.csv`: guesses recorded before the draw. Not edited afterward.
- `data/picks_scored.csv`: those lines after the result is in.
- `data/learning_log.csv`: written when you run the predictor with learning on. The scheduled job records the same kind of note in the daily report instead.
- `reports/daily.md`, `reports/scorecard.md`: regenerated each refresh.
- `output/`: Excel and other generated files, git-ignored. `site/` is too; Actions rebuilds it on each deploy.
