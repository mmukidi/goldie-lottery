# Goldie picks → NC Lottery cart

A small Chrome extension that adds the Goldie plan's lines to your NC Lottery cart. It never checks out: you review the cart and buy.

## Install (once)

1. Unzip `goldie-nc-cart-extension.zip` (or use the `extension` folder of this repo).
2. In Chrome, open `chrome://extensions` and turn on **Developer mode** (top right).
3. Click **Load unpacked** and choose the `extension` folder. If an older version is installed, remove it first, or click its reload arrow after replacing the folder.

After this you should not need to reinstall. Each time the panel opens, the extension loads its logic from the Goldie site (`goldie-cart.js`), so a fix in the repo reaches you with the next site update. If the site copy can't be loaded, it uses its built-in copy. The bottom line of the panel says which one is running.

## Use (each draw day)

1. Open nclottery.com/powerball or nclottery.com/mega-millions. You don't need to be signed in to fill the cart, but NC Lottery asks you to sign in at checkout.
2. A **Goldie picks** panel appears at the bottom left. It shows:
   - the **plan** from the site's code (`spend_plan` in `lotto_report.py`): how many lines to play on the next drawing, the cost, the jackpot, the rule that set the number, and the order lines are picked in (Pattern match first, then Adaptive, then the rest)
   - every logged line for that draw, with the planned lines ticked
   - a running count and cost, with a warning if you tick a different number than the plan
3. Optional: **Dry run** fills and checks the numbers in NC Lottery's picker without adding them.
4. **Add ticked lines to cart** does the following, in plan order:
   - skips any line that's already in your cart
   - opens NC Lottery's picker and checks its draw date matches the picks
   - puts all remaining lines on one ticket set: 1 to 5 tickets at a time, so 6 lines become 5 + 1
   - fills and checks every ticket row
   - presses **Add To Cart**
   - on the Power Play / Double Play step, sets Power Play as ticked in the panel (Powerball only, off by default), leaves Double Play off, and presses **Continue**
   - checks the cart now holds every line
   - opens the cart for you to review
5. Review the cart and buy before the online cutoff: 9:57 PM ET for Powerball (see NC Lottery for Mega Millions).

When the plan covers more than one drawing (jackpots of $200 million and up), each later drawing's picks are logged on its own day. Run the panel again on that day.

## Safety checks

- **It stops on any mismatch.** A wrong draw date, a ticket row that doesn't show the expected numbers, or a cart that doesn't hold the lines afterwards stops the run with a message.
- **It won't add a line twice.** A line already in the cart for that game is skipped.
- **It never checks out.** It doesn't touch checkout, payment, deposits or account settings.

## Tested (2026-12-13, Chrome, nclottery.com)

| Test | Result |
|---|---|
| Panel shows the plan, ticks planned lines | passed |
| Dry run: lines filled and checked, cart unchanged | passed |
| Powerball real add: 2 lines, one item, through the add-ons step | passed |
| Running the same add again | passed: nothing added |
| Power Play on | passed: $3 per line |
| 6 lines split into 5 + 1 (dry run) | passed |
| Wrong draw date | passed: stopped, nothing added |
| Mega Millions dry run and real add of 2 lines ($10) | passed |
| Mega Millions run again | passed: nothing added |
| Site copy missing | passed: falls back to built-in copy; one panel only |

## Notes

- Built against NC Lottery's picker as it was on 2026-12-13. If NC Lottery redesigns the page, the panel says which step failed.
- Check NC Lottery's online-play terms. Some lotteries restrict automated tools.
