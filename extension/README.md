# Goldie picks → NC Lottery cart

A small Chrome extension that adds the day's picks to your NC Lottery cart. It never checks out: you review the cart and buy.

## Install (once)

1. Download this `extension` folder: clone the repo, or use GitHub's Code → Download ZIP and unzip it.
2. In Chrome, open `chrome://extensions` and turn on **Developer mode** (top right).
3. Click **Load unpacked** and choose the `extension` folder.

## Use (each draw day)

1. Sign in at nclottery.com.
2. Open the **Powerball** page (nclottery.com/powerball) or the **Mega Millions** page (nclottery.com/mega-millions).
3. A **Goldie picks** panel appears at the bottom left. It lists the next draw's logged lines, with the played line(s) already ticked.
4. Optional: click **Dry run** first. It fills each line into NC Lottery's picker, checks the numbers, and clears them without adding anything.
5. Click **Add checked lines to cart**. For each line, the extension:
   - opens NC Lottery's number picker ("Build My Numbers")
   - checks that the picker's next draw date matches the picks
   - sets 1 ticket for the next draw only
   - clicks the numbers
   - checks the ticket shows exactly those numbers
   - presses **Add To Cart**
   - on NC Lottery's add-ons step, leaves Double Play off, sets Power Play as ticked in the panel (off by default), and presses **Continue**
   - waits for the cart count to go up, then closes the cart window before the next line

   When all lines are in, the cart opens for you to review.
6. Open the cart, review it, and buy before the online cutoff (9:57 PM ET for Powerball).

## Safety checks

- **It stops on any mismatch.** A wrong draw date, a number it could not click, or a ticket that doesn't show the expected numbers stops the run with a message, and nothing more is added.
- **It won't add a line twice by accident.** It remembers lines it already added from this browser for the same draw. To add one again, tick "Add again".
- **It never checks out.** It doesn't touch checkout, payment or your account settings.

## Notes

- Picks come from `https://mmukidi.github.io/goldie-lottery/picks.json`, which the hourly workflow rewrites.
- Power Play is a tick box in the panel for Powerball. Double Play is always left off; turn it on in the cart if you want it.
- Runs on every nclottery.com page but only acts on the Powerball and Mega Millions pages, whatever the letter case of the address.
- Built against NC Lottery's picker as it was on 2026-12-13. If NC Lottery redesigns the page, the panel will say which step failed.
- Check NC Lottery's online-play terms. Some lotteries restrict automated tools.
