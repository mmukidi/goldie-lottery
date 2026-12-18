"""End-to-end tests of the real unpacked extension (manifest, background worker, bridge,
page script) in Chromium, against a stand-in NC Lottery page (fake_nc.js).

Not run in CI (needs Playwright + Chromium):
  pip install playwright && playwright install chromium
  python tests/ui/extension_e2e_test.py
"""
import json
import os
import shutil
import sys
import tempfile
import time

os.environ.setdefault("PW_EXPERIMENTAL_SERVICE_WORKER_NETWORK_EVENTS", "1")
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)
import lotto_site  # noqa: E402

EXT = os.path.join(ROOT, "extension")
FAKE = open(os.path.join(os.path.dirname(__file__), "fake_nc.js")).read()
SRC = open(os.path.join(EXT, "filler.js")).read()


PAST_PB = [["2026-12-16", [1, 12, 15, 28, 67], 16], ["2026-12-14", [1, 2, 49, 55, 56], 11],
           ["2026-12-12", [19, 33, 51, 54, 55], 25], ["2026-12-10", [2, 4, 6, 40, 50], 13]]


def make_feed(pb_plan=1, mm_plan=1, wheel=False):
    def game(name, label, date, price, annuity, lines, plan_n):
        return {"game": name, "label": label, "date": date, "cutoff": "10:00 PM ET",
                "plan": {"lines_per_drawing": plan_n, "drawings": 1, "dates": [date], "price": price,
                         "annuity": annuity, "annuity_label": f"${annuity / 1e6:.0f} million",
                         "cash_label": "$12.4 million", "known": True,
                         "play": [l for l in lines if l["strategy"] in
                                  ["Pattern match", "Adaptive (self-tuning)", "Formula (frequency + due + hot)"]][:plan_n]},
                "lines": lines}
    pb = [{"strategy": n, "whites": w, "bonus": b} for n, w, b in [
        ("Pattern match", [7, 19, 33, 44, 61], 9), ("Adaptive (self-tuning)", [3, 21, 42, 44, 58], 23),
        ("Formula (frequency + due + hot)", [4, 18, 51, 56, 57], 14), ("Balanced profile", [5, 11, 36, 59, 64], 12)]]
    mm = [{"strategy": n, "whites": w, "bonus": b} for n, w, b in [
        ("Adaptive (self-tuning)", [20, 33, 36, 39, 69], 12), ("Formula (frequency + due + hot)", [26, 30, 48, 49, 51], 16)]]
    if wheel:
        pb = [{"strategy": f"Key-number wheel {i}/3", "whites": w, "bonus": b,
               "weights": "wheel: Key numbers 03, 07, 19, 33, 44, 51, 61: if any 2 of them are drawn, at least one of these 3 lines holds all 2."}
              for i, (w, b) in enumerate([([3, 7, 19, 33, 44], 9), ([3, 7, 51, 61, 19], 12), ([33, 44, 51, 61, 7], 14)], 1)] + pb
    upcoming = [game("powerball", "Powerball", "2026-12-14", 2, 29e6, pb, pb_plan),
                game("megamillions", "Mega Millions", "2026-12-15", 5, 60e6, mm, mm_plan)]
    if wheel:
        upcoming[0]["plan"]["play"] = pb[:3]
        upcoming[0]["plan"]["lines_per_drawing"] = 3
    return lotto_site.picks_feed({"updated": "TEST", "upcoming": upcoming,
                                  "past_year": {"powerball": PAST_PB, "megamillions": []}})


PAGE = "<!doctype html><html><body><h1>NC stand-in {path}</h1><a href='javascript:ng_fw.loadGame(500)'>Buy Online</a></body></html>"

results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name + (f"   [{detail}]" if detail and not cond else ""))


class Server:
    """What the routes answer, changeable per test."""
    def __init__(self):
        self.site_picks = json.dumps(make_feed())
        self.raw_picks = self.site_picks
        self.logic = SRC
        self.hits = []

    def route(self, context):
        def nc(route):
            path = route.request.url.split("nclottery.com", 1)[1].split("?")[0] or "/"
            route.fulfill(status=200, content_type="text/html", body=PAGE.format(path=path))

        def site(route):
            url = route.request.url
            self.hits.append(url)
            if "/picks.json" in url:
                body = self.site_picks
            elif "/goldie-cart.js" in url:
                body = self.logic
            else:
                body = ""
            if body is None:
                route.fulfill(status=404, body="not found")
            else:
                route.fulfill(status=200, content_type="application/json", body=body)

        def raw(route):
            self.hits.append(route.request.url)
            if self.raw_picks is None:
                route.fulfill(status=404, body="404: Not Found")
            else:
                route.fulfill(status=200, content_type="text/plain", body=self.raw_picks)

        context.route("https://nclottery.com/**", nc)
        context.route("https://mmukidi.github.io/**", site)
        context.route("https://raw.githubusercontent.com/**", raw)


def main():
    tmp = tempfile.mkdtemp()
    srv = Server()
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            tmp, headless=False, viewport={"width": 1300, "height": 900},
            args=["--headless=new", f"--disable-extensions-except={EXT}", f"--load-extension={EXT}"])
        srv.route(ctx)
        ctx.add_init_script(FAKE)          # the stand-in picker, on nclottery.com pages only

        def open_page(path="/powerball", fresh_cart=True):
            pg = ctx.new_page()
            if not fresh_cart:
                pg.add_init_script("window.__fakeCart = JSON.parse(sessionStorage.getItem('fakeCart') || '[]');")
            pg.goto(f"https://nclottery.com{path}")
            return pg

        def panel_text(pg, timeout=15000):
            pg.wait_for_selector("#goldie-panel .gp-plan", timeout=timeout)
            return pg.locator("#goldie-panel").inner_text()

        def run_button(pg, label, until=("Done.", "Stopped", "Nothing to add", "finished"), timeout=60):
            start = len(pg.locator("#goldie-panel .gp-log").inner_text())
            pg.locator(f"#goldie-panel button:has-text('{label}')").click()
            t0 = time.time()
            while time.time() - t0 < timeout:
                log = pg.locator("#goldie-panel .gp-log").inner_text()[start:]
                if any(u in log for u in until) and pg.locator("#goldie-panel .gp-body").is_visible():
                    return log
                time.sleep(0.3)
            return "TIMEOUT " + pg.locator("#goldie-panel .gp-log").inner_text()[start:]

        cart = lambda pg: pg.evaluate("window.ng_fw.getShoppingCart().items.map(i => ({a: i.amount, g: i.games[0].CSGameCode, l: i.games[0].lines.map(l => l.playerSelection.Base.join(' ') + '+' + l.playerSelection.Extra.join(' '))}))")

        # ---- E1 where the panel appears
        pg = open_page("/powerball")
        txt = panel_text(pg)
        check("E1 panel appears on /powerball", "Goldie picks · Powerball" in txt)
        pg.close()
        pg = open_page("/Powerball")
        check("E1 panel appears on /Powerball (capital P)", "Goldie picks" in panel_text(pg))
        pg.close()
        pg = open_page("/Draw-Games")
        time.sleep(3)
        check("E1 no panel on other pages", pg.locator("#goldie-panel").count() == 0)
        pg.close()

        # ---- E2 picks from the site, plan shown, built-in logic (site logic is not newer)
        pg = open_page("/powerball")
        txt = panel_text(pg)
        check("E2 plan from the site's code", "Plan: 1 line on 2026-12-14 · $2" in txt and "Jackpot under $100 million" in txt, txt[:300])
        check("E2 built-in logic when the site copy is not newer", "built-in copy" in txt)
        check("E2 planned line ticked (Pattern match first)", pg.locator("#goldie-panel .gp-row:visible input:checked").count() == 1 and "Pattern match" in txt)
        pg.close()

        # ---- E3 site copy empty -> repo copy
        srv.site_picks = ""
        pg = open_page("/powerball")
        txt = panel_text(pg)
        check("E3 empty site file falls back to the repo copy", "Plan: 1 line" in txt, txt[:300])
        check("E3 repo copy was asked for", any("raw.githubusercontent.com" in h for h in srv.hits))
        pg.close()

        # ---- E4 both fail -> error card with reasons and Retry, my numbers still usable
        srv.site_picks, srv.raw_picks = "{not json", None
        pg = open_page("/powerball")
        txt = panel_text(pg)
        check("E4 clear error when picks can't load", "Couldn't load today's Goldie picks" in txt and "not valid JSON" in txt and "HTTP 404" in txt, txt[:400])
        pg.locator("#goldie-panel textarea").fill("1 2 3 4 5 + 6")
        pg.locator("#goldie-panel textarea").press("Enter")
        check("E4 my numbers usable without picks", not pg.locator("#goldie-panel button:has-text('Add ticked lines to cart')").is_disabled())
        log = run_button(pg, "Add ticked lines to cart")
        check("E4 my numbers added on NC's next draw", "Using NC Lottery's next draw (2026-12-14)" in log and cart(pg) == [{"a": 2, "g": "Powerball", "l": ["1 2 3 4 5+6"]}], log + str(cart(pg)))
        srv.site_picks = json.dumps(make_feed())
        pg.locator("#goldie-panel button:has-text('Retry')").click()
        txt = panel_text(pg)
        check("E4 Retry loads the picks once the site is back", "Plan: 1 line" in txt and pg.locator("#goldie-panel").count() == 1, txt[:200])
        pg.evaluate("localStorage.clear()")
        pg.close()
        srv.raw_picks = srv.site_picks

        # ---- E5 newer logic on the site is used
        srv.logic = SRC.replace("const LOGIC_VERSION = 5;", "const LOGIC_VERSION = 99;")
        pg = open_page("/powerball")
        txt = panel_text(pg)
        check("E5 newer site logic is used", "logic v99 · from the site" in txt, txt[-120:])
        check("E5 only one panel", pg.locator("#goldie-panel").count() == 1)
        pg.close()
        srv.logic = "<html>404</html>"
        pg = open_page("/powerball")
        check("E5 broken site logic falls back to built-in", "built-in copy" in panel_text(pg))
        pg.close()
        srv.logic = SRC

        # ---- E6-E9 Powerball cart flow (3-line plan + my numbers)
        srv.site_picks = srv.raw_picks = json.dumps(make_feed(pb_plan=3))
        pg = open_page("/powerball")
        txt = panel_text(pg)
        check("E6 3-line plan ticks 3 lines", "Plan: 3 lines on 2026-12-14 · $6" in txt and pg.locator("#goldie-panel .gp-row:visible input:checked").count() == 3, txt[:300])
        log = run_button(pg, "Dry run")
        check("E6 dry run fills and checks, cart unchanged", "Dry run: filled and checked 07 19 33 44 61 + 09, 03 21 42 44 58 + 23, 04 18 51 56 57 + 14" in log and cart(pg) == [], log)
        pg.locator("#goldie-panel textarea").fill("2 4 6 8 10 + 26")
        pg.locator("#goldie-panel textarea").press("Enter")
        check("E7 total counts plan + my numbers", "Plan 3/3 · my numbers 1 → 4 lines, $8" in pg.locator("#goldie-panel .gp-total").inner_text())
        log = run_button(pg, "Add ticked lines to cart")
        c = cart(pg)
        check("E7 one cart item with 4 lines in plan order, mine last",
              len(c) == 1 and c[0]["l"] == ["7 19 33 44 61+9", "3 21 42 44 58+23", "4 18 51 56 57+14", "2 4 6 8 10+26"] and c[0]["a"] == 8, str(c) + log)
        check("E7 picker closed after adding", pg.evaluate("![...document.querySelectorAll('.mwc-dbg-game-container')].some(e => e.offsetParent !== null)"))
        log = run_button(pg, "Add ticked lines to cart")
        check("E8 running again adds nothing", "Nothing to add" in log and len(cart(pg)) == 1, log)
        # Power Play on a new line
        while pg.locator("#goldie-panel .gp-row input:checked").count():
            pg.locator("#goldie-panel .gp-row input:checked").first.uncheck()
        pg.locator("#goldie-panel textarea").fill("11 22 33 44 55 + 1")
        pg.locator("#goldie-panel textarea").press("Enter")
        pg.locator("#goldie-panel .gp-small:has-text('Power Play') input").check()
        check("E9 total shows Power Play price", "$3 with Power Play" in pg.locator("#goldie-panel .gp-total").inner_text(), pg.locator("#goldie-panel .gp-total").inner_text())
        log = run_button(pg, "Add ticked lines to cart")
        c = cart(pg)
        check("E9 Power Play line costs $3", c[0]["l"] == ["11 22 33 44 55+1"] and c[0]["a"] == 3, str(c))
        pg.evaluate("localStorage.clear()")
        pg.close()

        # ---- E10 six lines -> 5 + 1
        pg = open_page("/powerball")
        panel_text(pg)
        while pg.locator("#goldie-panel .gp-row input:checked").count():
            pg.locator("#goldie-panel .gp-row input:checked").first.uncheck()
        pg.locator("#goldie-panel textarea").fill("\n".join(f"{a} {a+1} {a+2} {a+3} {a+4} + {a % 26 + 1}" for a in (1, 11, 21, 31, 41, 51)))
        pg.locator("#goldie-panel .gp-add").click()
        log = run_button(pg, "Add ticked lines to cart")
        c = cart(pg)
        check("E10 six lines go in as 5 + 1", [len(i["l"]) for i in c] == [1, 5], str(c) + log)
        pg.evaluate("localStorage.clear()")
        pg.close()

        # ---- E11 date mismatch stops
        ctx.add_init_script("if (location.pathname.includes('powerball')) window.__fakeNextDraw = 'Wed, Dec 16, 2026';")
        pg = open_page("/powerball")
        panel_text(pg)
        log = run_button(pg, "Add ticked lines to cart")
        check("E11 wrong draw date stops with nothing added", "next draw is 2026-12-16, but these picks are for 2026-12-14" in log and cart(pg) == [], log)
        pg.close()

        # ---- E13 wheel note and past-year check
        srv.site_picks = srv.raw_picks = json.dumps(make_feed(wheel=True))
        pg = open_page("/powerball")
        txt = panel_text(pg)
        check("E13 plan card shows the wheel guarantee", "Wheel: Key numbers 03, 07, 19, 33, 44, 51, 61" in txt, txt[:400])
        check("E13 the 3 wheel lines are ticked", pg.locator("#goldie-panel .gp-row:visible input:checked").count() == 3)
        pg.locator("#goldie-panel textarea").fill("2 4 6 8 60 + 13")
        pg.locator("#goldie-panel textarea").press("Enter")
        past = pg.locator("#goldie-panel .gp-past").first.inner_text()
        check("E13 past-year check under my numbers",
              "Past year (4 draws): best 3 whites + Powerball on 2026-12-10" in past and "would have won $100 on $8" in past, past)
        pg.evaluate("localStorage.clear()")
        pg.close()
        srv.site_picks = srv.raw_picks = json.dumps(make_feed())

        # ---- E12 Mega Millions
        pg = open_page("/mega-millions")
        txt = panel_text(pg)
        check("E12 Mega Millions plan and no Power Play box", "Plan: 1 line on 2026-12-15 · $5" in txt and "Power Play" not in txt, txt[:300])
        pg.locator("#goldie-panel textarea").fill("5 12 23 34 70 + 24")
        pg.locator("#goldie-panel textarea").press("Enter")
        log = run_button(pg, "Add ticked lines to cart")
        c = cart(pg)
        check("E12 Mega Millions add: 2 lines, $10, no add-ons step needed",
              len(c) == 1 and c[0]["g"] == "MegaMillions" and c[0]["a"] == 10 and c[0]["l"] == ["20 33 36 39 69+12", "5 12 23 34 70+24"], str(c) + log)
        pg.close()
        ctx.close()
    shutil.rmtree(tmp, ignore_errors=True)
    passed = sum(ok for _, ok in results)
    print(f"\n{passed}/{len(results)} passed")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
