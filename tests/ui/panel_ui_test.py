"""Headless UI tests for the extension panel (not run in CI: needs Playwright + Chromium).

  pip install playwright && playwright install chromium
  python tests/ui/panel_ui_test.py
"""
import json, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)
from playwright.sync_api import sync_playwright
SRC = open(os.path.join(ROOT, 'extension/filler.js')).read()
import lotto_site
FEED = lotto_site.picks_feed({"updated": "TEST", "upcoming": [
    {"game": "powerball", "label": "Powerball", "date": "2026-12-14", "cutoff": "10:00 PM ET",
     "plan": {"lines_per_drawing": 1, "drawings": 1, "dates": ["2026-12-14"], "price": 2, "annuity": 29e6,
              "annuity_label": "$29 million", "cash_label": "$12.4 million", "known": True,
              "play": [{"strategy": "Adaptive (self-tuning)", "whites": [3, 21, 42, 44, 58], "bonus": 23}]},
     "lines": [{"strategy": n, "whites": w, "bonus": b} for n, w, b in [
         ("Formula (frequency + due + hot)", [4, 18, 51, 56, 57], 14), ("Balanced profile", [5, 11, 36, 59, 64], 12),
         ("Overdue gaps", [10, 20, 30, 63, 65], 26), ("Hot streak (fast decay)", [1, 19, 38, 60, 68], 19),
         ("Pair affinity", [6, 17, 27, 48, 50], 5), ("Adaptive (self-tuning)", [3, 21, 42, 44, 58], 23)]]},
    {"game": "megamillions", "label": "Mega Millions", "date": "2026-12-15", "cutoff": "10:00 PM ET",
     "plan": {"lines_per_drawing": 1, "drawings": 1, "dates": ["2026-12-15"], "price": 5, "annuity": 60e6,
              "annuity_label": "$60 million", "cash_label": "$25.4 million", "known": True,
              "play": [{"strategy": "Adaptive (self-tuning)", "whites": [20, 33, 36, 39, 69], "bonus": 12}]},
     "lines": [{"strategy": n, "whites": w, "bonus": b} for n, w, b in [
         ("Formula (frequency + due + hot)", [26, 30, 48, 49, 51], 16), ("Balanced profile", [16, 22, 34, 43, 63], 7),
         ("Overdue gaps", [1, 9, 47, 50, 60], 9), ("Hot streak (fast decay)", [10, 29, 42, 45, 57], 21),
         ("Pair affinity", [5, 13, 25, 52, 68], 6), ("Adaptive (self-tuning)", [20, 33, 36, 39, 69], 12)]]}]})
STUB = '<!doctype html><html><body><h1>Stub NC page</h1><a href="javascript:ng_fw.loadGame(500)">Buy Online</a></body></html>'
results = []
def check(name, cond, detail=''):
    results.append((name, bool(cond), detail)); print(('PASS ' if cond else 'FAIL ') + name + (f'  [{detail}]' if detail and not cond else ''))
try:
  with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 1300, 'height': 900})
    ctx.route('**/picks.json*', lambda r: r.fulfill(status=200, content_type='application/json', body=json.dumps(FEED)))
    ctx.route('**/goldie-cart.js*', lambda r: r.fulfill(status=404, body='nope'))
    ctx.route('http://stub.test/**', lambda r: r.fulfill(status=200, content_type='text/html', body=STUB))
    # Stand-in for the extension's bridge: answers the page script's data requests.
    ctx.add_init_script("""
      window.__FEED = %s;
      window.addEventListener('message', (e) => {
        const m = e.data; if (!m || !m.goldieRequest) return;
        const result = m.what === 'picks' ? {ok: true, data: window.__FEED} : {ok: false, errors: ['none']};
        window.postMessage({goldieReply: true, id: m.id, result}, '*');
      });""" % json.dumps(FEED))
    ctx.add_init_script("window.ng_fw={getShoppingCart:()=>({items:[]}),loadGame(){},closeAllWidgets(){},closeAllGames(){},closeAllPopups(){}};")
    for game, path in (('powerball', 'powerball'), ('megamillions', 'mega-millions')):
        pg = ctx.new_page()
        pg.goto(f'http://stub.test/{path}')
        pg.add_script_tag(content=SRC)
        pg.wait_for_selector('#goldie-panel .gp-plan b')
        panel = pg.locator('#goldie-panel')
        txt = panel.inner_text()
        check(f'{game}: plan shown', 'Plan: 1 line' in txt and 'Jackpot under $100 million' in txt, txt[:200])
        check(f'{game}: built-in fallback label', 'built-in copy' in txt)
        total = lambda: pg.locator('#goldie-panel .gp-total').inner_text()
        check(f'{game}: total starts at plan', total().startswith('Plan 1/1'), total())
        check(f'{game}: only planned pick visible at first', pg.locator('#goldie-panel .gp-row:visible').count() == 1)
        pg.locator('#goldie-panel .gp-more').click()
        check(f'{game}: Show other picks reveals 5 more', pg.locator('#goldie-panel .gp-row:visible').count() == 6)
        pg.locator('#goldie-panel .gp-row:visible').nth(1).locator('input').check()
        check(f'{game}: ticking an other pick counts', 'other picks 1' in total(), total())
        pg.locator('#goldie-panel .gp-row:visible').nth(1).locator('input').uncheck()
        pg.locator('#goldie-panel .gp-more').click()
        ta = pg.locator('#goldie-panel textarea'); add = pg.locator('#goldie-panel .gp-add')
        check(f'{game}: Add disabled when empty', add.is_disabled())
        # invalid entry shows error and keeps Add disabled
        bad = '1 2 3 4 5 + 99'
        ta.fill(bad); ta.dispatch_event('input')
        fb = pg.locator('#goldie-panel .gp-feedback').inner_text()
        check(f'{game}: out-of-range bonus error', 'must be 1-' in fb and add.is_disabled(), fb)
        check(f'{game}: red border on error', 'gp-bad' in (ta.get_attribute('class') or ''))
        ta.fill('1 1 3 4 5 + 6'); ta.dispatch_event('input')
        check(f'{game}: duplicate whites error', 'different' in pg.locator('#goldie-panel .gp-feedback').inner_text())
        # valid typed with keyboard, Enter adds
        ta.fill('')
        ta.type('7, 14, 21, 35, 62 + 9')
        check(f'{game}: live ready preview', 'Ready: 07 14 21 35 62 + 09' in pg.locator('#goldie-panel .gp-feedback').inner_text())
        ta.press('Enter')
        rows = pg.locator('#goldie-panel .gp-row')
        mine = pg.locator('#goldie-panel .gp-row:has(.gp-x)')
        check(f'{game}: Enter adds a ticked line', mine.count() == 1 and mine.first.locator('input').is_checked())
        check(f'{game}: input cleared after add', ta.input_value() == '')
        check(f'{game}: total counts my numbers', 'my numbers 1' in total() and '2 lines' in total(), total())
        # paste several lines, one duplicate
        ta.fill('7 14 21 35 62 + 9\n2 4 6 8 10 + 12; 11 22 33 44 55 PB 1'); ta.dispatch_event('input')
        add.click()
        check(f'{game}: multi-line paste with duplicate skipped', mine.count() == 3 and 'already listed' in pg.locator('#goldie-panel .gp-feedback').inner_text(), pg.locator('#goldie-panel .gp-feedback').inner_text())
        # untick one -> total updates
        mine.nth(1).locator('input').uncheck()
        check(f'{game}: unticking updates total', 'my numbers 2' in total(), total())
        # remove one
        mine.nth(2).locator('.gp-x').click()
        check(f'{game}: remove button', mine.count() == 2)
        # persistence across reload
        pg.reload(); pg.add_script_tag(content=SRC); pg.wait_for_selector('#goldie-panel .gp-plan b')
        check(f'{game}: saved numbers come back after reload', pg.locator('#goldie-panel .gp-row:has(.gp-x)').count() == 2)
        # turn off remember -> after reload none
        pg.locator('#goldie-panel .gp-small:has-text("Remember") input').uncheck()
        pg.reload(); pg.add_script_tag(content=SRC); pg.wait_for_selector('#goldie-panel .gp-plan b')
        check(f'{game}: forget when Remember is off', pg.locator('#goldie-panel .gp-row:has(.gp-x)').count() == 0)
        # minimise
        pg.locator('#goldie-panel .gp-icon').first.click()
        check(f'{game}: minimise hides body', not pg.locator('#goldie-panel .gp-body').is_visible())
        pg.locator('#goldie-panel .gp-icon').first.click()
        if game == 'powerball':
            pg.locator('#goldie-panel .gp-small:has-text("Power Play") input').check()
            check('powerball: Power Play in total', '$3 with Power Play' in total(), total())
            pg.locator('#goldie-panel .gp-small:has-text("Power Play") input').uncheck()
            ta.fill('5 12 23 34 45 + 6'); ta.press('Enter')
            pg.screenshot(path=f'/tmp/ui_{game}.png')
        else:
            ta.fill('5 12 23 34 70 + 24'); ta.press('Enter')
            check('megamillions: 70 and 24 accepted', pg.locator('#goldie-panel .gp-row:has(.gp-x)').count() == 1)
            pg.screenshot(path=f'/tmp/ui_{game}.png')
        # mobile-ish small viewport: panel fits
        pg.set_viewport_size({'width': 390, 'height': 700})
        box = pg.locator('#goldie-panel').bounding_box()
        check(f'{game}: panel fits a small window', box['y'] >= 0 and box['y'] + box['height'] <= 700, str(box))
    b.close()
finally:
    pass
print(f"\n{sum(r[1] for r in results)}/{len(results)} passed")
