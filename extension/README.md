# Goldie picks → NC Lottery cart (version 5)

A small Chrome extension that adds the Goldie plan's lines, and your own numbers, to your NC Lottery cart. It never checks out: you review the cart and buy.

## Install (or update)

1. In Chrome, open `chrome://extensions`. If an older "Goldie picks" is listed, click **Remove**.
2. Turn on **Developer mode** (top right).
3. Unzip `goldie-nc-cart-extension.zip`, click **Load unpacked**, and choose the `extension` folder.
4. Reload any open nclottery.com tab.

## Use

Open nclottery.com/powerball or nclottery.com/mega-millions. The **Goldie picks** panel appears at the bottom left.

- **Plan.** How many lines the site's code says to play on the next drawing (`spend_plan` in `lotto_report.py`), the cost, the jackpot, the rule behind the number, and the order lines are picked in. The planned lines are ticked. "Show other picks" lists the rest of the day's logged lines.
- **My numbers.** Type a line and press Enter:
  - Accepted formats: `7 14 21 35 62 + 9`, `7,14,21,35,62 PB 9`, or six numbers in a row.
  - Paste several lines at once, one per row.
  - Mistakes are explained as you type, and Add stays off until every line is valid.
  - Your lines are ticked for this draw. With "Remember my numbers" on, they come back next time.
- **Past year.** Under each of your lines: how it would have done over the past year of draws (best match, how often 2+ whites came up, and what it would have won against what it would have cost), using the site's prize table.
- **Wheel.** When the plan plays a key-number wheel, the plan card shows its guarantee, for example "if any 2 of these 7 key numbers are drawn, at least one line holds both".
- **Total.** A running count and cost, for example "Plan 1/1 · my numbers 1 → 2 lines, $4". It turns amber if the ticked plan lines differ from the plan.
- **Power Play** (Powerball only): +$1 per line.
- **Dry run.** Fills and checks the lines in NC Lottery's picker without adding them.
- **Add ticked lines to cart.** Skips lines already in the cart. It then puts the rest on one NC Lottery ticket set (5 at a time, so 6 lines become 5 + 1), checks every row, presses Add To Cart, answers the Power Play / Double Play step, presses Continue, and checks the cart. When it's done the cart opens for you to review and buy.

If the day's picks can't be loaded, the panel says why and offers **Retry**. You can still add your own numbers, and they go on NC Lottery's next draw.

## How it gets its data

- The background worker (`background.js`) fetches `picks.json` from the Goldie site and checks it isn't empty or broken. If it is, the worker uses the copy committed in the repo (`reports/picks.json`) instead.
- `bridge.js` passes the data to the page.
- If the site publishes a newer version of the page logic (`goldie-cart.js`), it is used. Otherwise the built-in copy runs. The panel's bottom line says which.

## Safety checks

- **It stops on any mismatch.** A wrong draw date, a ticket row that doesn't match, or a cart that doesn't hold the lines afterwards stops the run with a message.
- **It never adds a line already in the cart.**
- **It never touches checkout, payment, deposits or account settings.**

## Tests

| Suite | Command | Covers |
|---|---|---|
| Parser | `node tests/js/parse.test.js` (runs in CI) | 21 cases: formats, mistakes, both games' ranges |
| Panel | `python tests/ui/panel_ui_test.py` | 44 checks: typing, errors, add/remove, remember, totals, minimise, small window |
| Extension end to end | `python tests/ui/extension_e2e_test.py` | 27 checks on the real unpacked extension, with a stand-in NC picker (`tests/ui/fake_nc.js`): which pages, data fallback, error and Retry, newer site logic, dry run, plan + my numbers in one ticket set, re-run, Power Play, 5 + 1 split, wrong date, Mega Millions |

The two UI suites need Playwright with Chromium (`pip install playwright && playwright install chromium`).

## Notes

- Built against NC Lottery's picker as it was on 2026-12-13. If NC Lottery redesigns the page, the panel says which step failed.
- Check NC Lottery's online-play terms. Some lotteries restrict automated tools.
