# goldie-lottery

For-fun Powerball and Mega Millions record. No formula predicts lottery draws.

**Daily report:** [reports/daily.md](reports/daily.md)

**Website:** [https://mmukidi.github.io/goldie-lottery/](https://mmukidi.github.io/goldie-lottery/) once GitHub Pages is enabled (see below).

## Goldie v4 · Phases 1–3

The daily refresh saves v4 alongside the existing v3 plan. The combined Monday–Sunday ET ceiling remains $20. One line per draw means $2 per Powerball and $5 per Mega Millions, or $16 for a full week. Jackpot size never raises the allocation. Research lines have zero planned spend and stay outside the extension feed. There is no automatic promotion or purchase.

1. **Independent comparison.** Each legacy strategy also runs alone with the full pool and its own previous picks. The unmodified v3 policy remains the historical baseline. The v4 ranker imposes no shape, previous-ball penalty, freshness rule or number blocking. Shape similarity earns no points toward a prize.
2. **Pattern model.** Use at most 365 days of current-matrix history ending with the preceding draw. Standardize frequency in disjoint draw bands 1–10, 11–25, 26–50 and 51–100. Compare the newest band to earlier bands for trend. Estimate Bayesian marginal and transition log odds using 40 prior draws centered on fair inclusion rates. Transitions use the draws following past draws sharing a number with the latest one. Include gap ranks. For pairs and triples use a binomial upper tail with fair probability C(5,k)/C(pool,k), corrected across all groups and both sizes. Only corrected p below .05 contributes.
3. **Validation and replay.** On up to 60 earlier dates, build each signal using only prior draws. Require 30 eligible predictions and an exact upper-tail match probability below .05/28 per decision across two games, two pools and up to seven signals. Combine qualifying standardized scores in proportion to negative log p. Use a seeded uniform selection independently for each pool without qualifying evidence. These rolling checks are exploratory and do not establish predictive power over repeated reviews.

Run the frozen comparison with Python 3.9 or newer and default policy settings.

```bash
python3 lotto_v4_replay.py --through 2026-12-28 --draws 150 --out replay-v4
python3 -m unittest discover -s tests
```

The [published replay](research/v4/) uses 150 consecutive draws per game. Powerball runs from January 14 through December 28, 2026. Mega Millions runs from July 22, 2025 through December 25, 2026. The v3 policy starts with empty simulated suggestion history. All methods use one hypothetical line per eligible draw. Only earlier results enter predictions or tuning. The adaptive legacy strategy appears when enough training history exists. Summaries show appearances, distinct balls covered, matches, prize rates with exact intervals, base prizes and costs. Each JSONL row contains picks, winning balls and outcomes ordered as white hits, special hit, tier and base dollars. A jackpot has no fixed dollar value.

| Game | Cost per method | v4 prize draws / base | v3 prize draws / base | Random prize draws / base | Random 95% range of prize draws |
|---|---:|---:|---:|---:|---:|
| Powerball | $300 | 3 / $12 | 7 / $28 | 8 / $32 | 2–11 |
| Mega Millions | $750 | 6 / $41 | 10 / $73 | 5 / $27 | 2–12 |

All 300 v4 lines used the uniform fallback. The primary metric is any-prize draws. Two-sided exact paired tests compare v4 with each baseline, adjusted for four comparisons. No difference was significant. The separate 10,000 simulated histories per game sample the exact random match probabilities. Historical base amounts exclude multipliers and jackpot payouts. These replays are simulations, with no actual spending or assumed historical jackpot amounts.

### Prediction history

The refresh appends one pre-cutoff snapshot per eligible game and draw to `data/v4_predictions.jsonl`. It includes original strategy lines, planned slots, ticket cost, weekly limit, jackpot and cash estimates, source status, validation results and independent research lines. Results append separately to `data/v4_scored.jsonl`. Neither step changes existing pick numbers. The [history CSV](https://mmukidi.github.io/goldie-lottery/prediction-history.csv) includes the original and archived logs. It uses matching earlier archived reports when available. Blank values mean unknown or pending. A zero planned line cost identifies an excluded line. All spending is hypothetical.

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
| `--backtest` | Replay the deployed policy against equal-cost random lines |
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

`reports/scorecard.md` is the long scorecard (averages against 25/69 and 25/70, special-ball rates against 1/26 and 1/24, prize versus cost, and a z-score). `reports/daily.md` is the short page, with Powerball and Mega Millions in separate sections. The website compares both games and shows each proposed set separately from research lines. The site and the CLI read the same frozen set. The CLI marks planned lines with an asterisk. Legacy rows without a recorded input date remain available for scoring but have no active recommendation. A new policy takes effect on the next unlogged target after the preceding result arrives.

## Recommendation settings

Set these environment variables consistently for generation and reporting. Defaults apply to the scheduled job.

| Variable | Default | Purpose |
|---|---|---|
| GOLDIE_WEEKLY_LIMIT | 20 | Whole dollars across both games, Monday to Sunday ET. Zero pauses recommendations. |
| GOLDIE_LINES | 1 | Maximum lines per draw, from 1 through 3 |
| GOLDIE_MODE | coverage | coverage, wheel or random |
| GOLDIE_POPULARITY | 1 | Set to 0 to disable the experimental popularity tie breaker |

The limit is a ceiling on hypothetical suggestions, not a spending tracker. One line per scheduled drawing costs $16 in a full current week. Allocate affordable lines in date order before a second or third round. No jackpot-based increases. Keep settings fixed through Sunday. Changing settings cannot undo prior purchases. No purchases or account data are recorded.

Coverage uses distinct whites and bonuses. The first three strategies are Pattern match, Consensus vote and Adaptive when enabled. The optional wheel concentrates exposure on a smaller pool. Covering a pair does not guarantee a prize. Random mode samples distinct complete lines. A separate matched random set is always excluded from the plan. Only active lines are exported in picks.json. Exact any-prize odds count outcomes matching a bonus or at least three whites on any one line. Each distinct complete line contributes equally to jackpot probability.

The log retains the CSV schema. Version 3 records the input date, allocation, strategy slot, mode and learning settings in weights. A settings mismatch or incomplete selection suppresses publication. A copy of each day's page is kept under reports/archive.

## Draw audit and automatic feedback

[Draw audit](data/draw_audit.csv) reconciles every scheduled date under the current game formats with winning numbers, logged suggestions, matched scores and the selection decision. The source records remain in the draw, pick and score CSVs. Pre-log dates predate tracking. Pending sets await a result. Gaps include 34 historic drawings with no saved suggestions from October through early December 2026. Missing predictions are never reconstructed as live picks.

The scheduled run scores pending lines before making the next set. A rerun fills missing scores once, checks saved scores against results and never revises an earlier prediction. Health checks alert on incomplete sets, incorrect scores and newly missed dates. Historical gaps before December 18, 2026 stay in the audit. During a delayed result the existing grace period applies. A completed data update can be saved even if a subsequent report step fails.

For each game, single-line coverage uses complete pre-cutoff v3 sets with the adaptive candidate. Candidate generation order stays fixed. After 100 eligible draws, choose a challenger using its count of draws with any prize. Validate it on the next 100 separate draws. A switch requires a one-sided exact paired test against both Pattern match and the random control in both blocks. Screening uses 0.05 divided by seven challengers. At completed block k ≥ 2 the confirmation threshold is 0.025 / (k × (k − 1)), allocating a total of 0.05 across both games and repeated reviews. Re-evaluate every 100 draws and return to the default if confirmation fails. No predictive or financial advantage is assumed.

Every v3 set stores its input date, role, size and selection reason. The adaptive row also records test counts, weights and z scores. Replays use simulated history and cannot write to the live log. Wheel, random, multi-line and disabled-learning modes keep their explicit selection policies. No automation makes purchases.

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

## Evaluation

Run from the repository root with the standard library.

```bash
python3 lotto_predictor.py --no-update --backtest --replay-count 100
python3 lotto_research.py --trials 1000000
python3 -m unittest discover -s tests
```

Replay starts with no prior suggestions at the beginning of the requested window. It carries forward each generated set, retrains only on earlier draws and evaluates selected lines against the same number of independent control lines. The default is 12 draws. Zero requests all available current-matrix history. The current weekly allocation calendar is a scenario for older data. This is a policy simulation, separate from the immutable live record. The paired test uses an exact two-sided binomial test on discordant prize outcomes. Treat repeated exploratory comparisons cautiously.

The simulation uses a fixed seed and a fresh synthetic set. It estimates prize frequency, multiple prizes, base-cost recovery, base profit and longest no-prize run. Dollar totals omit jackpots and ticket multipliers. These are base-chart experiments, not actual returns. Use exact odds for jackpots. Research windows show historical frequencies only.

Consensus averages tied ranks, collapses identical signals and discounts positive rank correlation. Pair co-occurrence also contributes to the combination score. Coverage strategies try to change at least two whites versus their prior line. Popularity filters are unverified heuristics. Neither mechanism establishes a predictive edge.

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

**Pattern match** leads coverage mode. It takes the 20 strongest numbers from the last 10/25/50/100 draws, with extra weight on followers of the latest draw and recurring pairs. From those it picks the 5-number line that best fits the shape of the last 25 draws.

Historical standalone benchmark before v3 on every Powerball draw since October 2015 (1,404 draws), one line per draw:

| Strategy | Avg white matches (chance 0.362) | z |
|---|---|---|
| Pattern match | 0.380 | +1.15 |
| Formula | 0.370 | +0.54 |
| Hot streak | 0.374 | +0.77 |
| Random | 0.390 | +1.87 |

All are within chance. The site's **Patterns** tab shows the current scan and what Pattern match is aiming for.

## How it learns

When enabled, each new set replays the last 60 draws using only earlier history, measures how highly the formula ranked the numbers that won (50% is no better than random), and searches a small grid of weights. At least 30 eligible tests are required. A new setting is adopted only if it beats the default by z >= 3.01. That bar is Bonferroni-corrected: with 38 settings tried, a flat z >= 2.5 would adopt pure noise about 1 run in 4. Otherwise the default stays. Lottery draws are random, so expect the result to stay near 50%.

## Files

- `data/picks_log.csv`: guesses recorded before the draw. Not edited afterward.
- `data/picks_scored.csv`: those lines after the result is in.
- `data/learning_log.csv`: written when you run the predictor with learning on. Both paths store frozen decisions in the pick log.
- `reports/daily.md`, `reports/scorecard.md`: regenerated each refresh.
- `output/`: Excel and other generated files, git-ignored. `site/` is too; Actions rebuilds it on each deploy.

### One-time v2 to v3 transition (December 17, 2026)

Only the pending December 18 Mega Millions and December 19 Powerball v2 sets
are eligible for migration. Before the cutoff, with the preceding result verified,
the refresh copies each original row unchanged to `data/picks_legacy_archive.csv`
and replaces that target in the active log with one timestamped v3 set. The archive
is retained in Git and scored independently in `data/picks_legacy_archive_scored.csv`
after the draw, never counted in the active plan or its scorecard. Previously
completed draws and scores are unchanged. A repeat refresh cannot replace the new
set or double-count archived rows. The weekly allocation remains unchanged.
