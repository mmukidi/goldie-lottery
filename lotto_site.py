#!/usr/bin/env python3
"""Static site for the daily report. HTML and CSS, one small inline script, no analytics.

    python lotto_site.py              # read reports/ and write site/
    python lotto_site.py --out /tmp/site

The script only marks a next-draw card stale once that draw's clock time has passed.
It does not load anything from the network.
"""
import argparse
import html
import json
import os
import shutil
import sys

import lotto_heat
import lotto_plan
import lotto_research
import lotto_patterns
import lotto_report
from lotto_data import GAMES

HERE = os.path.dirname(os.path.abspath(__file__))

CSS = """
:root {
  --ink: #1c1917;
  --muted: #57534e;
  --paper: #f3efe6;
  --card: #fffdf8;
  --line: #e6dccf;
  --green: #047857;
  --pb: #d0121a;
  --pb-deep: #7f1d1d;
  --mb: #e6a700;
  --mb-deep: #92400e;
  --navy: #141b2d;
  --redhot: #e11d2e;
  --hot: #ea580c;
  --warm: #ca8a04;
  --cold: #64748b;
  --cold-bg: #e7eef6;
  --shadow: 0 10px 30px rgba(28, 25, 23, 0.06);
}
* { box-sizing: border-box; }
body {
  margin: 0;
  color: var(--ink);
  background:
    radial-gradient(1200px 420px at 10% -10%, rgba(208, 18, 26, 0.08), transparent 50%),
    radial-gradient(900px 380px at 110% 0%, rgba(230, 167, 0, 0.16), transparent 46%),
    var(--paper);
  font: 16.5px/1.45 "Segoe UI", system-ui, sans-serif;
}
a { color: #9a3412; }
header.top {
  background: var(--navy);
  color: #f8fafc;
  padding: 22px 16px 18px;
}
header.top a { color: #fde68a; }
header.top h1 { font-size: 1.6rem; line-height: 1.15; margin: 0 0 6px; letter-spacing: -0.03em; }
header.top h1 a { color: white; text-decoration: none; }
.stamp { margin: 0; color: #e2e8f0; font-size: 0.92rem; }
.wrap { max-width: 72rem; margin: 0 auto; padding: 8px 16px 64px; }
.honesty {
  background: #fff7ed;
  border: 1px solid #fdba74;
  border-radius: 14px;
  padding: 12px 14px;
  margin: 14px 0;
}
h2 { font-size: 1.25rem; margin: 0 0 8px; letter-spacing: -0.02em; }
h3 { font-size: 1rem; margin: 0 0 4px; }
p { margin: 0 0 10px; }
.meta, .note { color: var(--muted); font-size: 0.92rem; }
.kicker { margin: 0 0 4px; font-size: 0.78rem; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); }
.tabs > input, .switch > input, .heat > input { position: absolute; opacity: 0; pointer-events: none; }
.tabbar, .subtabs, .sortbar { display: flex; gap: 8px; }
.tabbar { position: sticky; top: 0; z-index: 4; background: rgba(243, 239, 230, 0.94); padding: 10px 0 8px; backdrop-filter: blur(8px); }
.tabbar label, .subtabs label, .sortbar label {
  flex: 1;
  text-align: center;
  padding: 11px 8px;
  border-radius: 999px;
  border: 2px solid var(--line);
  background: white;
  font-weight: 750;
  cursor: pointer;
}
.subtabs, .sortbar { margin: 0 0 12px; }
.subtabs label, .sortbar label { flex: 0 1 auto; padding: 8px 12px; font-size: 0.92rem; }
#tab-both:checked ~ .tabbar label[for="tab-both"] { background: var(--navy); color: white; border-color: var(--navy); }
#tab-pb:checked ~ .tabbar label[for="tab-pb"] { background: var(--pb); color: white; border-color: var(--pb); }
#tab-mm:checked ~ .tabbar label[for="tab-mm"] { background: var(--mb); color: #1c1917; border-color: var(--mb-deep); }
.panels > .game { display: none; }
#tab-both:checked ~ .panels .game-both,
#tab-pb:checked ~ .panels .game-powerball,
#tab-mm:checked ~ .panels .game-megamillions { display: block; }
.overview { display: grid; grid-template-columns: 1fr; gap: 14px; }
.plan, .card, .draw, section.block {
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: 18px;
  box-shadow: var(--shadow);
}
.plan { padding: 16px 16px 8px; border-top: 6px solid var(--navy); }
.plan.pb { border-top-color: var(--pb); }
.plan.mm { border-top-color: var(--mb); }
.plan .pot { font-size: 2.35rem; font-weight: 800; letter-spacing: -0.04em; margin: 0; line-height: 1.05; }
.plan.pb .pot { color: var(--pb); }
.plan.mm .pot { color: var(--mb-deep); }
.plan .cash { color: var(--muted); margin: 4px 0 8px; }
.pills { display: flex; flex-wrap: wrap; gap: 6px; margin: 0 0 10px; }
.pill { display: inline-block; background: #f5f5f4; border-radius: 999px; padding: 4px 10px; font-size: 0.86rem; font-weight: 650; }
.soon { background: #ecfdf5; color: #065f46; }
.warn { background: #fff7ed; border: 1px solid #fdba74; border-radius: 12px; padding: 8px 10px; }
[hidden] { display: none !important; }
.plan.stale { background: #fff7ed; }
.balls { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin: 6px 0 8px; }
.ball {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 2.45rem;
  height: 2.45rem;
  padding: 0 0.2rem;
  border-radius: 999px;
  background: white;
  border: 2px solid #d6d3d1;
  font-weight: 800;
  font-variant-numeric: tabular-nums;
  letter-spacing: -0.03em;
}
.ball.powerball { background: var(--pb); border-color: var(--pb-deep); color: white; }
.ball.megaball { background: var(--mb); border-color: var(--mb-deep); color: #1c1917; }
.ball.hit { background: var(--green); border-color: #065f46; color: white; }
.ball.powerball.hit, .ball.megaball.hit { box-shadow: 0 0 0 3px var(--green); }
.ball.miss { background: #fafaf9; color: #a8a29e; border-style: dashed; border-color: #d6d3d1; }
.ball.powerball.miss { background: white; color: #b91c1c; border-style: dashed; }
.ball.megaball.miss { background: white; color: #a16207; border-style: dashed; }
.plus { color: var(--muted); font-weight: 800; padding: 0 2px; }
.pick { border-top: 1px dashed var(--line); padding: 10px 0 2px; }
.pick.best { background: #f0fdf4; margin: 0 -8px; padding: 10px 8px 2px; border-radius: 12px; border-top: 0; }
.badge { display: inline-block; margin-left: 6px; background: var(--green); color: white; border-radius: 999px; padding: 1px 8px; font-size: 0.75rem; font-weight: 750; }
details.fold { margin: 8px 0 12px; }
details.fold summary {
  cursor: pointer;
  font-weight: 750;
  color: var(--navy);
  padding: 8px 0;
}
.draw { padding: 12px 14px; margin: 0 0 12px; }
.draw.quiet { background: #faf8f4; box-shadow: none; }
.split { display: grid; gap: 8px 18px; }
.col-label { font-size: 0.75rem; font-weight: 750; letter-spacing: 0.06em; text-transform: uppercase; color: var(--muted); margin: 0 0 2px; }
.switch .pane, .heat .sheet { display: none; }
#pb-results:checked ~ .pb-results, #mm-results:checked ~ .mm-results,
#pb-heat:checked ~ .pb-heat, #mm-heat:checked ~ .mm-heat,
#pb-pat:checked ~ .pb-pat, #mm-pat:checked ~ .mm-pat,
#pbw-sort-heat:checked ~ .sort-heat, #pbb-sort-heat:checked ~ .sort-heat,
#mmw-sort-heat:checked ~ .sort-heat, #mmb-sort-heat:checked ~ .sort-heat,
#pbw-sort-num:checked ~ .sort-num, #pbb-sort-num:checked ~ .sort-num,
#mmw-sort-num:checked ~ .sort-num, #mmb-sort-num:checked ~ .sort-num,
#pbw-sort-gap:checked ~ .sort-gap, #pbb-sort-gap:checked ~ .sort-gap,
#mmw-sort-gap:checked ~ .sort-gap, #mmb-sort-gap:checked ~ .sort-gap { display: block; }
#pb-results:checked ~ .subtabs label[for="pb-results"],
#mm-results:checked ~ .subtabs label[for="mm-results"],
#pb-heat:checked ~ .subtabs label[for="pb-heat"],
#pb-pat:checked ~ .subtabs label[for="pb-pat"],
#mm-pat:checked ~ .subtabs label[for="mm-pat"],
#mm-heat:checked ~ .subtabs label[for="mm-heat"],
#pbw-sort-heat:checked ~ .sortbar label[for="pbw-sort-heat"],
#pbb-sort-heat:checked ~ .sortbar label[for="pbb-sort-heat"],
#mmw-sort-heat:checked ~ .sortbar label[for="mmw-sort-heat"],
#mmb-sort-heat:checked ~ .sortbar label[for="mmb-sort-heat"],
#pbw-sort-num:checked ~ .sortbar label[for="pbw-sort-num"],
#pbb-sort-num:checked ~ .sortbar label[for="pbb-sort-num"],
#mmw-sort-num:checked ~ .sortbar label[for="mmw-sort-num"],
#mmb-sort-num:checked ~ .sortbar label[for="mmb-sort-num"],
#pbw-sort-gap:checked ~ .sortbar label[for="pbw-sort-gap"],
#pbb-sort-gap:checked ~ .sortbar label[for="pbb-sort-gap"],
#mmw-sort-gap:checked ~ .sortbar label[for="mmw-sort-gap"],
#mmb-sort-gap:checked ~ .sortbar label[for="mmb-sort-gap"] { background: var(--navy); color: white; border-color: var(--navy); }
.tierbar { display: flex; width: 100%; min-height: 42px; border-radius: 12px; overflow: hidden; margin: 8px 0 14px; }
.seg { min-height: 16px; }
.seg.red_hot { background: var(--redhot); }
.seg.hot { background: var(--hot); }
.seg.warm { background: var(--warm); color: #1c1917; }
.seg.cold { background: var(--cold); }
.legend { display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 12px; }
.legend span { display: inline-flex; align-items: center; gap: 6px; font-size: 0.88rem; }
.swatch { width: 0.85rem; height: 0.85rem; border-radius: 999px; display: inline-block; }
.swatch.red_hot { background: var(--redhot); }
.swatch.hot { background: var(--hot); }
.swatch.warm { background: var(--warm); }
.swatch.cold { background: var(--cold); }
.pattable { width: 100%; border-collapse: collapse; font-size: 0.92rem; margin: 6px 0 14px; }
.pattable th, .pattable td { text-align: left; padding: 6px 8px; border-bottom: 1px solid var(--line); vertical-align: top; }
.pattable th { font-size: 0.75rem; letter-spacing: 0.05em; text-transform: uppercase; color: var(--muted); }
.verdict { display: inline-block; border-radius: 999px; padding: 2px 8px; font-size: 0.8rem; font-weight: 700; background: #f5f5f4; white-space: nowrap; }
.verdict.out { background: #fee2e2; color: #991b1b; }
.verdict.lean { background: #fef3c7; color: #92400e; }
.aim { list-style: none; padding: 0; margin: 6px 0 12px; display: flex; flex-wrap: wrap; gap: 6px; }
.aim li { background: #ecfdf5; color: #065f46; border-radius: 999px; padding: 4px 10px; font-size: 0.86rem; font-weight: 650; }
@media (max-width: 640px) { .pattable .chance { display: none; } }
.heatgrid { display: grid; grid-template-columns: repeat(auto-fill, minmax(2.35rem, 1fr)); gap: 6px; margin: 6px 0 16px; }
.hball {
  display: flex; align-items: center; justify-content: center;
  height: 2.35rem; border-radius: 999px; font-weight: 800; font-variant-numeric: tabular-nums;
  border: 2px solid transparent;
}
.hball.red_hot { background: var(--redhot); color: white; }
.hball.hot { background: var(--hot); color: white; }
.hball.warm { background: #fde68a; color: #1c1917; border-color: #eab308; }
.hball.cold { background: var(--cold-bg); color: #334155; border-color: #cbd5e1; }
.hball.bonus.red_hot, .hball.bonus.hot { box-shadow: inset 0 0 0 2px white; }
.tablewrap { overflow-x: auto; }
table.nums { width: 100%; border-collapse: collapse; font-size: 0.92rem; min-width: 36rem; }
table.nums th, table.nums td { text-align: left; padding: 8px 6px; border-bottom: 1px solid var(--line); vertical-align: middle; }
table.nums th { font-size: 0.72rem; letter-spacing: 0.05em; text-transform: uppercase; color: var(--muted); }
table.nums td.num, table.nums th.num { text-align: right; font-variant-numeric: tabular-nums; }
.tierpill { display: inline-block; border-radius: 999px; padding: 2px 8px; font-size: 0.78rem; font-weight: 750; color: white; }
.tierpill.red_hot { background: var(--redhot); }
.tierpill.hot { background: var(--hot); }
.tierpill.warm { background: var(--warm); color: #1c1917; }
.tierpill.cold { background: var(--cold); }
.meter { display: block; height: 8px; background: #e7e5e4; border-radius: 999px; min-width: 4.5rem; overflow: hidden; }
.meter i { display: block; height: 100%; background: var(--navy); border-radius: 999px; }
.meter.red_hot i { background: var(--redhot); }
.meter.hot i { background: var(--hot); }
.meter.warm i { background: var(--warm); }
.meter.cold i { background: var(--cold); }
.block { padding: 14px 14px 8px; margin: 14px 0; }
footer { color: var(--muted); font-size: 0.9rem; margin-top: 8px; }
ul.clean { padding-left: 1.1rem; margin: 0 0 10px; }
ul.clean li { margin: 0 0 6px; }
.money .pot { font-size: 1.6rem; font-weight: 800; margin: 0 0 4px; }
.archive a { display: inline-block; margin: 0 10px 8px 0; }
@media (min-width: 900px) {
  .overview { grid-template-columns: 1fr 1fr; align-items: start; }
  .split { grid-template-columns: minmax(220px, 0.85fr) minmax(0, 1.15fr); }
}
@media (max-width: 640px) {
  header.top h1 { font-size: 1.35rem; }
  .tabbar label { font-size: 0.86rem; padding: 10px 4px; }
  .plan .pot { font-size: 1.85rem; }
  .ball, .hball { min-width: 2.05rem; height: 2.05rem; font-size: 0.92rem; }
  .seg { font-size: 0.72rem; }
}
"""

STALE_SCRIPT = """
<script>
(function () {
  var nodes = document.querySelectorAll("[data-draw]");
  for (var i = 0; i < nodes.length; i++) {
    var when = Date.parse(nodes[i].getAttribute("data-draw"));
    if (!(when && Date.now() >= when)) continue;
    nodes[i].classList.add("stale");
    var up = nodes[i].querySelectorAll(".when-upcoming");
    var past = nodes[i].querySelectorAll(".when-past");
    for (var j = 0; j < up.length; j++) up[j].hidden = true;
    for (var k = 0; k < past.length; k++) past[k].hidden = false;
  }
})();
</script>
"""


def _e(value):
    return html.escape(str(value), quote=True)


def _ball(number, kind, hit=False, compared=False):
    classes = ["ball"]
    if kind in ("powerball", "megaball"):
        classes.append(kind)
    if compared and hit:
        classes.append("hit")
    elif compared and not hit:
        classes.append("miss")
    elif hit:
        classes.append("hit")
    label = f"{number:02d}" + (" ✓" if hit else "")
    return f'<span class="{" ".join(classes)}">{_e(label)}</span>'


def _ball_row(whites, bonus, bonus_kind, winning_whites=None, winning_bonus=None):
    compared = winning_whites is not None or winning_bonus is not None
    winning_whites = set(winning_whites or [])
    parts = [_ball(n, "white", n in winning_whites, compared) for n in whites]
    parts.append('<span class="plus">+</span>')
    bonus_hit = winning_bonus is not None and bonus == winning_bonus
    parts.append(_ball(bonus, bonus_kind, bonus_hit, compared))
    return '<div class="balls">' + "".join(parts) + "</div>"


def _bonus_kind(game):
    return "powerball" if game == "powerball" else "megaball"


def _money(amount):
    if amount is None:
        return "jackpot"
    if amount == 0:
        return "$0"
    return f"${amount:,}"


def _prize_label(tier, amount):
    if tier == "jackpot":
        return "jackpot"
    if not amount:
        return "no prize"
    return _money(amount)


def _one(rows, game):
    for row in rows or []:
        if row.get("game") == game:
            return row
    return {}


def _freshness(payload, game):
    return _one(payload.get("freshness"), game)


def _summary_line(white_matches, special_match, tier, amount):
    whites = "1 white" if white_matches == 1 else f"{white_matches} whites"
    special = "bonus hit" if special_match else "bonus miss"
    return f"{whites} · {special} · {_prize_label(tier, amount)}"


def _draw_passed(draw_at, built_at=None):
    import datetime as dt
    if not draw_at:
        return False
    try:
        when = dt.datetime.fromisoformat(str(draw_at))
    except ValueError:
        return False
    now = built_at or dt.datetime.now(dt.timezone.utc)
    if when.tzinfo is None or now.tzinfo is None:
        when, now = when.replace(tzinfo=None), now.replace(tzinfo=None)
    return now >= when


def _v4_card(section, game):
    if not section:
        return ""
    current, replay = section.get("current"), section.get("replay")
    chunks = ['<details class="fold"><summary>Goldie v4 · research &amp; backtest · $0 extra</summary>']
    if current:
        mode = "Uniform random fallback" if current["uniform"] else "Weighted pattern signals"
        chunks.append(f'<p><strong>{mode}</strong> · separate from the spending plan</p>')
        chunks.append(_ball_row(current["whites"], current["bonus"], _bonus_kind(game)))
        locked = lotto_report.format_pot(current.get("annuity")) or "unknown"
        cash = lotto_report.format_pot(current.get("cash")) or "unknown"
        chunks.append(f'<p class="note">Saved {_e(current["generated_at"].replace("T", " "))} ET · '
                      f'jackpot {_e(locked)} ({_e(current["jackpot_status"])}) · cash {_e(cash)} · '
                      f'planned cost {_money(current["planned_cost"])}.</p>')
        for key, label in (("whites", "White balls"), ("bonus", "Special ball")):
            weights = current["weights"][key]
            description = ", ".join(f"{name} {weight:.0%}" for name, weight in weights.items())
            chunks.append(f'<p class="note">{label} · {_e(description or "no qualifying signal")}</p>')
    else:
        chunks.append('<p class="note">No v4 line saved for this draw. Logging requires a verified '
                      'previous result and an open sales window.</p>')
    if section["settled"]:
        chunks.append(f'<p>Live research · {section["prizes"]} prize draws out of {section["settled"]} '
                      f'· {_money(section["base"])} in hypothetical base prizes.</p>')
    if replay:
        methods = replay["methods"]
        n = methods["v4"]["n"]
        sim = replay["simulation"]
        lo, hi = sim["prize_draws_95"]
        chunks.append(f'<p><strong>{n} historical draws</strong> · {_e(replay["start"])} to {_e(replay["end"])}</p>'
                      f'<p class="note">One line per method per draw · {_money(methods["v4"]["cost"])} '
                      f'simulated cost each. v4 used uniform picks on {replay["uniform"]} draws.</p>')
        chunks.append('<div class="tablewrap"><table class="pattable"><thead><tr><th>Method</th>'
                      '<th>Prize draws</th><th>Base prizes</th></tr></thead><tbody>')
        for name, label in (("v4", "v4"), ("v3", "v3"), ("random", "Random")):
            row = methods[name]
            chunks.append(f'<tr><td>{label}</td><td>{row["prize_draws"]}</td>'
                          f'<td>{_money(row["base"])}</td></tr>')
        chunks.append('</tbody></table></div>')
        chunks.append(f'<p class="note">In {sim["trials"]:,} random simulations the middle 95% had '
                      f'{lo}–{hi} prize draws. These are historical comparisons only. '
                      'Base prizes exclude multipliers and jackpots. No proven predictive advantage.</p>')
        chunks.append(f'<a href="https://github.com/mmukidi/goldie-lottery/blob/main/research/v4/{game}.jsonl">'
                      'View every replayed pick and result</a>')
    chunks.append("</details>")
    return "\n".join(chunks)


def _next_card(payload, game, built_at=None):
    cfg = GAMES[game]
    kind = _bonus_kind(game)
    upcoming = _one(payload.get("upcoming"), game)
    plan = upcoming.get("plan") or {}
    fresh = _freshness(payload, game)
    accent = "pb" if game == "powerball" else "mm"
    draw_at = _e(upcoming.get("draw_at") or "")
    following = _e(upcoming.get("following_pretty") or "the next drawing")
    # Pick the right state when the page is built, so readers without the script
    # (and screen readers) get one heading. The script flips it once the draw passes.
    passed = _draw_passed(upcoming.get("draw_at"), built_at)
    up_attr = " hidden" if passed else ""
    past_attr = "" if passed else " hidden"
    stale = " stale" if passed else ""
    chunks = [
        f'<article class="plan {accent}{stale}" data-draw="{draw_at}" data-following="{following}">',
        f'<p class="kicker">{_e(cfg["label"])}</p>',
        f'<h2 class="when-upcoming"{up_attr}>Next draw</h2>',
        f'<h2 class="when-past"{past_attr}>That draw has already happened</h2>',
        (
            f'<p class="when-past note"{past_attr}>Next drawing: {following}. '
            "Lines for it are saved on the next refresh, before the 10:00 PM ET cutoff. "
            "The numbers below were logged for the draw that passed.</p>"
        ),
    ]
    if not upcoming:
        chunks.append("<p>No upcoming draw.</p></article>")
        return "\n".join(chunks)
    chunks.append(
        f'<p class="meta">{_e(upcoming.get("pretty") or "")}</p>'
        '<div class="pills">'
        f'<span class="pill">Draw {_e(upcoming.get("draw_time") or "")}</span>'
        f'<span class="pill">Sales cutoff <strong>{_e(upcoming.get("cutoff") or "10:00 PM ET")}</strong></span>'
        "</div>"
    )
    if fresh.get("behind_days"):
        chunks.append(
            f'<p class="warn">Saved history is behind. Latest draw {_e(fresh.get("latest") or "unknown")}, '
            f'{lotto_report.count_phrase(fresh["behind_days"], "day")} after the draw that should already have happened '
            f'({_e(fresh.get("expected") or "")}).</p>'
        )
    if plan.get("waiting_for"):
        chunks.append('<p class="cash">Next jackpot pending verification.</p>')
    elif plan.get("known") and plan.get("annuity_label"):
        chunks.append(f'<p class="pot">{_e(plan["annuity_label"])}</p>')
        if plan.get("cash_label"):
            chunks.append(f'<p class="cash">Cash value about {_e(plan["cash_label"])}.</p>')
    drawings = plan.get("drawings", 1)
    if "coverage" in plan:
        chunks.append(f'<p class="note">{_e(lotto_plan.describe(plan))}</p>')
        chunks.append(f'<p><strong>Planned cost for this draw · ${plan["tonight"]}</strong></p>')
    else:
        chunks.append("<p>Archived plan</p>")
    play = plan.get("play") or []
    if not play:
        chunks.append("<p>No active recommendation for this draw.</p>")
    else:
        chunks.append("<p class=\"col-label\">Inside the cap</p>")
        for line in play:
            chunks.append('<div class="pick">')
            chunks.append(f'<h3>{_e(line["strategy"])}</h3>')
            chunks.append(_ball_row(line["whites"], line["bonus"], kind))
            chunks.append("</div>")
    chunks.append(_v4_card(upcoming.get("v4"), game))
    in_cap = {line["strategy"] for line in play}
    windows = upcoming.get("windows", {})
    if windows:
        chunks.append('<details class="fold"><summary>Research · historical frequency</summary>'
                      '<p class="note">Most frequent whites and counts. Ties truncated. These are descriptive.</p>')
        for label, sample in windows.items():
            top = ", ".join(f"{x:02d} ({n})" for x, n in sample["frequency"])
            chunks.append(f'<p>{_e(label)} · {sample["draws"]} draws · {_e(top)}</p>')
        chunks.append("</details>")
    saved = [line for line in (upcoming.get("lines") or []) if line["strategy"] not in in_cap]
    if saved:
        chunks.append("<details class=\"fold\">")
        chunks.append(f"<summary>Other {lotto_report.count_phrase(len(saved), 'logged line')} (not played)</summary>")
        chunks.append('<p class="note">Logged before the sales cutoff and scored like the played line. '
                      'A logged line is not rewritten after that. The random quick pick is the control.</p>')
        for line in saved:
            chunks.append('<div class="pick">')
            chunks.append(f'<h3>{_e(line["strategy"])}</h3>')
            chunks.append(_ball_row(line["whites"], line["bonus"], kind))
            chunks.append("</div>")
        chunks.append("</details>")
    chunks.append("<details class=\"fold\"><summary>How this cap is chosen</summary>")
    chunks.append(f'<p class="note">{_e(lotto_report.SPEND_NOTE)}</p>')
    chunks.append(f'<p class="note">{_e(lotto_report.DIVERSIFY_NOTE)}</p>')
    if drawings > 1:
        chunks.append(
            "<p class=\"note\">Only the first date is logged tonight. Later dates keep the same line count. "
            "Their numbers are written the morning of that draw, after the results in between are in.</p>")
    chunks.append("</details></article>")
    return "\n".join(chunks)


def _overview(payload, built_at=None):
    return (
        '<div class="overview">'
        + _next_card(payload, "powerball", built_at)
        + _next_card(payload, "megamillions", built_at)
        + "</div>"
    )


def _match_bits(line):
    return _summary_line(line["white_matches"], line["special_match"], line["prize_tier"], line["base_prize"])


def _is_best(line, best):
    if not best:
        return False
    return (
        line["white_matches"] == best["white_matches"]
        and bool(line["special_match"]) == bool(best["special_match"])
        and line["strategy"] in (best.get("strategies") or [])
    )


def _draw_card(row, kind, logging_started):
    logged = row.get("lines") or []
    best = row.get("best")
    classes = "draw split" if logged else "draw quiet"
    chunks = [f'<article class="{classes}">', '<div>', f'<p class="meta">{_e(row.get("pretty") or row.get("short") or "")}</p>']
    chunks.append('<p class="col-label">Winning numbers</p>')
    chunks.append(_ball_row(row["whites"], row["bonus"], kind))
    if row.get("multiplier"):
        chunks.append(f'<p class="note">Drawn multiplier {row["multiplier"]}×, not applied to prizes.</p>')
    chunks.append("</div><div>")
    chunks.append('<p class="col-label">Our picks</p>')
    if logged:
        if best:
            special = "bonus hit" if best["special_match"] else "bonus miss"
            prize = _prize_label(best["prize_tier"], best["base_prize"])
            lead = "Tied" if len(best.get("strategies") or []) > 1 else "Best"
            chunks.append(
                f'<p class="meta">{lead}: {_e(", ".join(best["strategies"]))} · '
                f'{best["white_matches"]} whites · {special} · {_e(prize)}</p>'
            )
        winners = [line for line in logged if _is_best(line, best)]
        for line in logged:
            mark = len(winners) == 1 and line is winners[0]
            best_class = " best" if mark else ""
            badge = ' <span class="badge">Best</span>' if mark else ""
            chunks.append(f'<div class="pick{best_class}">')
            chunks.append(f'<h3>{_e(line["strategy"])}{badge}</h3>')
            chunks.append(f'<p class="meta">{_e(_match_bits(line))}</p>')
            chunks.append(_ball_row(line["whites"], line["bonus"], kind, row["whites"], row["bonus"]))
            chunks.append("</div>")
    elif best:
        special = "bonus hit" if best["special_match"] else "bonus miss"
        prize = _prize_label(best["prize_tier"], best["base_prize"])
        chunks.append(
            f'<p>Best: {_e(", ".join(best.get("strategies") or []))} · '
            f'{best["white_matches"]} whites · {special} · {_e(prize)}</p>'
        )
    elif logging_started and row.get("date") and row["date"] < logging_started:
        chunks.append("<p>Before logging started. No picks were saved for this draw.</p>")
    else:
        chunks.append("<p>No lines were logged for this draw.</p>")
    chunks.append("</div></article>")
    return "\n".join(chunks)


def _results_section(payload, game):
    cfg = GAMES[game]
    kind = _bonus_kind(game)
    recent = _one(payload.get("recent"), game)
    compare = recent.get("compare") or recent.get("rows") or []
    started = recent.get("logging_started")
    chunks = ['<section class="block"><h2>Past winning numbers and our picks</h2>']
    chunks.append(
        "<p class=\"note\">Green balls matched the winning number. Dashed balls were played and missed. "
        "Draws with a full set of lines were logged before the cutoff. Older draws, from before logging started, "
        "are not mixed in with those.</p>"
    )
    if started:
        chunks.append(
            f'<p class="note">Logging for {_e(cfg["label"])} starts {_e(started)}. '
            "Draws before that date are in the data files and have no picks beside them.</p>"
        )
    if not compare:
        chunks.append("<p>No draws stored.</p>")
    for row in compare:
        chunks.append(_draw_card(row, kind, started))
    chunks.append("</section>")
    if game in payload.get("prospective", {}):
        result = lotto_research.comparison_text(payload["prospective"][game])
        chunks.append(f'<section class="block"><h2>Logged plan vs random</h2><p>{_e(result)}</p></section>')
    chunks.append('<section class="block"><h2>Scorecard vs random</h2>')
    chunks.append(
        "<p class=\"note\">Each strategy is scored on its own logged lines. "
        "Spreading numbers across lines does not change the odds of any one line.</p>"
    )
    rows = [row for row in payload.get("summary") or [] if row["game"] == game]
    if not rows:
        chunks.append("<p>No logged lines have been scored yet.</p>")
    elif max(r["draws"] for r in rows) < 30:
        chunks.append("<p>Insufficient data for strategy comparisons.</p>")
    for row in rows:
        chunks.append(
            f'<div class="pick"><h3>{_e(row["strategy"])}</h3>'
            f'<p>Whites <strong>{row["avg_whites"]:.2f}</strong> vs {row["random_whites"]:.2f} random '
            f'(z {row["z_whites"]:+.2f}). Special <strong>{100 * row["special_rate"]:.1f}%</strong> vs '
            f'{100 * row["random_special"]:.1f}% (z {row["z_special"]:+.2f}). '
            f'{_e(_money(row["prize_dollars"]))} prizes vs {_e(_money(row["cost_dollars"]))} cost '
            f'over {lotto_report.count_phrase(row["draws"], "draw")}.</p></div>'
        )
    chunks.append("</section>")
    chunks.append(_closeness_section(payload, game))
    chunks.append('<section class="block"><h2>What we missed</h2>')
    missed = [block for block in payload.get("missed") or [] if block["game"] == game]
    if not missed:
        chunks.append("<p>No scored draw yet.</p>")
    for block in missed:
        chunks.append(f'<h3>{_e(block["date"])}</h3>')
        chunks.append(_ball_row(block["winning_whites"], block["winning_bonus"], kind))
        who = ", ".join(block["closest"])
        special = "hit" if block["closest_special"] else "miss"
        chunks.append(
            f'<p>Closest at {lotto_report.count_phrase(block["closest_whites"], "white")}, special {_e(special)}: {_e(who)}.</p>')
        if block["unpicked_whites"]:
            chunks.append("<p>No logged line had these winning whites:</p>")
            chunks.append('<div class="balls">' + "".join(_ball(n, "white", False) for n in block["unpicked_whites"]) + "</div>")
        else:
            chunks.append("<p>Every winning white ball was on at least one logged line.</p>")
        if block["special_unpicked"]:
            chunks.append(f'<p>No logged line had {_e(cfg["bonus_name"])} {block["winning_bonus"]:02d}.</p>')
    chunks.append("</section>")
    chunks.append('<section class="block"><h2>What to try next time</h2>')
    chunks.append(
        "<p>Do not retune off the last draw. The adaptive strategy changes a weight only when a "
        f'walk-forward replay beats the default by z &gt;= {_e(payload.get("z_adopt", payload.get("z_bar", "")))}, '
        "a bar corrected for the number of settings it tries. "
        "Logged hits are not an extra training set.</p>")
    note = (payload.get("tuner") or {}).get(game)
    chunks.append(f"<p>{_e(note or 'The adaptive tuner was not run for this copy of the report.')}</p>")
    chunks.append(f'<p class="honesty">{_e(payload.get("honesty") or lotto_heat.HEAT_NOTE)}</p></section>')
    return "\n".join(chunks)


def _tier_counts(numbers):
    counts = {"red_hot": 0, "hot": 0, "warm": 0, "cold": 0}
    for row in numbers:
        counts[row["tier"]] = counts.get(row["tier"], 0) + 1
    return counts


def _tier_bar(numbers):
    counts = _tier_counts(numbers)
    total = sum(counts.values()) or 1
    parts = []
    caption = []
    for key, label in (("red_hot", "Red Hot"), ("hot", "Hot"), ("warm", "Warm"), ("cold", "Cold")):
        count = counts[key]
        if not count:
            continue
        parts.append(f'<div class="seg {key}" style="flex:{count} 1 0"></div>')
        caption.append(f"{count} {label}")
    text = " · ".join(caption)
    return (
        f'<p class="note">{_e(text)}</p>'
        f'<div class="tierbar" role="img" aria-label="{_e(text)}">{"".join(parts)}</div>'
    )


def _heat_grid(numbers, bonus=False):
    extra = " bonus" if bonus else ""
    cells = []
    ordered = sorted(numbers, key=lambda row: row["number"])
    for row in ordered:
        title = (
            f"{row['number']:02d} · {row['tier_label']} · {row['hits']} in the last year · "
            f"{row['recent_hits']} in the last {lotto_report.count_phrase(row.get('recent_draws') or 0, 'draw')} · "
            f"{lotto_report.count_phrase(row['draws_since'], 'draw')} since"
        )
        cells.append(
            f'<span class="hball {row["tier"]}{extra}" title="{_e(title)}">{row["number"]:02d}</span>'
        )
    return '<div class="heatgrid">' + "".join(cells) + "</div>"


def _meter(row):
    width = min(100, round(100 * float(row.get("ratio") or 0) / 2))
    return f'<span class="meter {row["tier"]}"><i style="width:{width}%"></i></span>'


def _heat_table(numbers):
    body = []
    for row in numbers:
        since = "latest draw" if row["draws_since"] == 0 and row["hits"] else (
            "never in this year" if row["hits"] == 0 else lotto_report.count_phrase(row["draws_since"], "draw")
        )
        body.append(
            "<tr>"
            f'<td class="num"><strong>{row["number"]:02d}</strong></td>'
            f'<td><span class="tierpill {row["tier"]}">{_e(row["tier_label"])}</span></td>'
            f'<td class="num">{row["hits"]}</td>'
            f'<td class="num">{row["recent_hits"]}</td>'
            f'<td>{_e(since)}</td>'
            f'<td class="num">{row["ratio"]:.2f}×</td>'
            f'<td>{_meter(row)}</td>'
            "</tr>"
        )
    return (
        '<div class="tablewrap"><table class="nums"><thead><tr>'
        '<th class="num">No.</th><th>Tier</th><th class="num">1-year hits</th>'
        '<th class="num">Recent</th><th>Since last drawn</th><th class="num">Vs typical</th><th></th>'
        "</tr></thead><tbody>"
        + "".join(body)
        + "</tbody></table></div>"
    )


def _sorted_numbers(numbers, mode):
    rows = list(numbers)
    if mode == "num":
        rows.sort(key=lambda row: row["number"])
    elif mode == "gap":
        rows.sort(key=lambda row: (-row["draws_since"], row["hits"], row["number"]))
    else:
        rows.sort(key=lambda row: (-row["hits"], row["draws_since"], row["number"]))
    return rows


def _pool_block(prefix, title, stats, bonus=False):
    numbers = []
    for row in stats.get("numbers") or []:
        item = dict(row)
        item["recent_draws"] = stats.get("recent_draws") or 0
        numbers.append(item)
    if not numbers:
        return f"<h3>{_e(title)}</h3><p>No draws in this window.</p>"
    expected = stats.get("expected") or 0
    chunks = [
        f"<h3>{_e(title)}</h3>",
        (
            f'<p class="note">{lotto_report.count_phrase(stats.get("draws", 0), "draw")}'
            f'{(" from " + _e(stats["first"]) + " to " + _e(stats["last"])) if stats.get("first") else ""}. '
            f'Typical count about {expected:.1f}. Recent means the last {lotto_report.count_phrase(stats.get("recent_draws") or 0, "draw")} in the window.</p>'
        ),
        _tier_bar(numbers),
        _heat_grid(numbers, bonus=bonus),
    ]
    chunks.append('<div class="heat">')
    for mode, label in (("heat", "By heat"), ("num", "By number"), ("gap", "Longest wait")):
        checked = " checked" if mode == "heat" else ""
        chunks.append(
            f'<input type="radio" name="{prefix}-sort" id="{prefix}-sort-{mode}"{checked}>'
        )
    chunks.append('<div class="sortbar">')
    for mode, label in (("heat", "By heat"), ("num", "By number"), ("gap", "Longest wait")):
        chunks.append(f'<label for="{prefix}-sort-{mode}">{label}</label>')
    chunks.append("</div>")
    for mode, _label in (("heat", "By heat"), ("num", "By number"), ("gap", "Longest wait")):
        chunks.append(f'<div class="sheet sort-{mode}">')
        chunks.append(_heat_table(_sorted_numbers(numbers, mode)))
        chunks.append("</div>")
    chunks.append("</div>")
    return "\n".join(chunks)


def _heat_section(payload, game):
    block = _one(payload.get("heat"), game)
    cfg = GAMES[game]
    chunks = ['<section class="block"><h2>1-year hot and cold numbers</h2>']
    if not block:
        chunks.append("<p>This saved day does not include the 1-year tally.</p></section>")
        return "\n".join(chunks)
    whites = block.get("whites") or {}
    bonus = block.get("bonus") or {}
    chunks.append(f'<p>{_e(whites.get("note") or lotto_heat.HEAT_NOTE)}</p>')
    chunks.append(f'<p class="note">{_e(whites.get("rules_text") or lotto_heat.rules_sentence())}</p>')
    chunks.append(
        '<div class="legend">'
        '<span><i class="swatch red_hot"></i> Red Hot</span>'
        '<span><i class="swatch hot"></i> Hot</span>'
        '<span><i class="swatch warm"></i> Warm</span>'
        '<span><i class="swatch cold"></i> Cold</span>'
        "</div>"
    )
    prefix = "pb" if game == "powerball" else "mm"
    chunks.append(_pool_block(prefix + "w", "White balls", whites, bonus=False))
    chunks.append(_pool_block(prefix + "b", cfg["bonus_name"], bonus, bonus=True))
    chunks.append("</section>")
    return "\n".join(chunks)


def _closeness_section(payload, game):
    board = (payload.get("closeness") or {}).get(game)
    chunks = ['<section class="block"><h2>Closest strategies</h2>']
    if not board or not board.get("rows"):
        chunks.append("<p>No scored lines yet.</p></section>")
        return "\n".join(chunks)
    chunks.append(
        '<p class="note">Closeness (0-100) = <strong>numbers</strong> (0-60: exact matches, near misses off by one, '
        "the bonus ball) + <strong>shape</strong> (0-40: odd/even, low/high, sum, decades). "
        f"A random line scores about {_e(board['chance_numbers'])} on numbers; a random line of typical shape scores "
        f"{_e(board['chance_shape'])} on shape. Only the number part can show a strategy beating luck.</p>")
    chunks.append('<table class="pattable"><tr><th>#</th><th>Strategy</th><th>Total</th>'
                  '<th>Numbers</th><th class="chance">Shape</th><th class="chance">Best</th><th></th></tr>')
    bar = payload.get("z_bar") or 3
    for i, row in enumerate(board["rows"], 1):
        word = "fits chance" if abs(row["z"]) < bar else ("above chance" if row["z"] > 0 else "below chance")
        cls = "" if word == "fits chance" else " lean"
        chunks.append(
            f"<tr><td>{i}</td><td>{_e(row['strategy'])}<br><span class=\"note\">"
            f"{_e(lotto_report.count_phrase(row['draws'], 'draw'))} · last 10: {_e(row['recent_avg'])}</span></td>"
            f"<td><strong>{_e(row['avg'])}</strong></td><td>{_e(row['numbers'])}</td>"
            f"<td class=\"chance\">{_e(row['shape'])}</td>"
            f"<td class=\"chance\">{_e(row['best'])}<br><span class=\"note\">{_e(row['best_date'])}</span></td>"
            f'<td><span class="verdict{cls}">{_e(word)}</span></td></tr>')
    chunks.append("</table></section>")
    return "\n".join(chunks)


def _patterns_section(payload, game):
    block = _one(payload.get("patterns"), game)
    chunks = ['<section class="block"><h2>Patterns in recent draws</h2>']
    if not block:
        chunks.append("<p>This saved day does not include the pattern scan.</p></section>")
        return "\n".join(chunks)
    chunks.append(f'<p>{_e(block.get("note") or lotto_patterns.PATTERN_NOTE)}</p>')
    chunks.append(
        f'<p class="note">"Stands out" needs z of at least {_e(block["bar"])}, corrected for the '
        f'{_e(block["tests"])} patterns checked. "A bit high" or "a bit low" is z of 2 or more, which '
        "a few patterns reach by chance on any day.</p>")
    chunks.append('<h3>What Pattern match is aiming for</h3><ul class="aim">')
    chunks.extend(f"<li>{_e(item)}</li>" for item in block.get("aim") or [])
    chunks.append("</ul>")
    for win in block["windows"]:
        opened = " open" if win["window"] == 10 else ""
        flagged = sum(lotto_patterns.verdict(f, block["bar"]) != "fits chance"
                      and f["key"] != "deltas" for f in win["findings"])
        chunks.append(f'<details class="fold"{opened}><summary>Last {_e(win["window"])} draws'
                      f'{" · " + lotto_report.count_phrase(flagged, "pattern") + " off chance" if flagged else " · all fit chance"}'
                      "</summary>")
        chunks.append('<table class="pattable"><tr><th>Pattern</th><th>Seen</th>'
                      '<th class="chance">By chance</th><th></th></tr>')
        for f in win["findings"]:
            word = lotto_patterns.verdict(f, block["bar"])
            cls = " out" if word == "stands out" else (" lean" if word.startswith("a bit") else "")
            chunks.append(
                f"<tr><td>{_e(f['label'])}</td><td>{_e(f['observed'])}</td>"
                f"<td class=\"chance\">{_e(f['chance'])}</td>"
                f'<td><span class="verdict{cls}">{_e(word)}</span></td></tr>')
        chunks.append("</table></details>")
    chunks.append("</section>")
    return "\n".join(chunks)


def _game_panel(payload, game, built_at=None):
    prefix = "pb" if game == "powerball" else "mm"
    return f"""
<div class="switch">
  <input type="radio" name="{prefix}view" id="{prefix}-results" checked>
  <input type="radio" name="{prefix}view" id="{prefix}-heat">
  <input type="radio" name="{prefix}view" id="{prefix}-pat">
  <div class="subtabs">
    <label for="{prefix}-results">Results &amp; picks</label>
    <label for="{prefix}-heat">Hot &amp; cold</label>
    <label for="{prefix}-pat">Patterns</label>
  </div>
  <div class="pane {prefix}-results">
    {_next_card(payload, game, built_at)}
    {_results_section(payload, game)}
  </div>
  <div class="pane {prefix}-heat">
    {_heat_section(payload, game)}
  </div>
  <div class="pane {prefix}-pat">
    {_patterns_section(payload, game)}
  </div>
</div>
"""


def _money_banner(payload):
    rows = payload.get("summary") or []
    if not rows:
        return ""
    spent = sum(row.get("cost_dollars") or 0 for row in rows)
    won = sum(row.get("prize_dollars") or 0 for row in rows)
    lines = sum(row.get("draws") or 0 for row in rows)
    jackpots = sum(row.get("jackpots") or 0 for row in rows)
    per_game = []
    for game, cfg in GAMES.items():
        mine = [row for row in rows if row["game"] == game]
        if mine:
            per_game.append(
                f'{_e(cfg["label"])} {_e(_money(sum(r.get("prize_dollars") or 0 for r in mine)))} back on '
                f'{_e(_money(sum(r.get("cost_dollars") or 0 for r in mine)))}')
    net = won - spent
    jackpot_txt = f" plus {lotto_report.count_phrase(jackpots, 'jackpot')}" if jackpots else ""
    return (
        '<section class="block money">'
        '<p class="kicker">All experiments · hypothetical</p>'
        f'<p class="pot">{_e(_money(won))} in base prizes on {_e(_money(spent))} of tickets{jackpot_txt}</p>'
        f'<p class="note">Net {"+" if net >= 0 else "−"}{_e(_money(abs(net)))} across '
        f'{lotto_report.count_phrase(lines, "scored line")}, counted as if every logged line was played. '
        f'{"; ".join(per_game)}. Base prizes only.</p>'
        "</section>"
    )


def render_report(payload, root="", built_at=None):
    """Full daily page. `root` is '' from the site root and '../' from archive pages."""
    body = f"""
<p class="honesty">{_e(payload.get("honesty") or lotto_heat.HEAT_NOTE)}</p>
{_money_banner(payload)}
<div class="tabs">
  <input type="radio" name="gametab" id="tab-both" checked>
  <input type="radio" name="gametab" id="tab-pb">
  <input type="radio" name="gametab" id="tab-mm">
  <div class="tabbar">
    <label for="tab-both">Both games</label>
    <label for="tab-pb">Powerball</label>
    <label for="tab-mm">Mega Millions</label>
  </div>
  <div class="panels">
    <div class="game game-both">
      <p class="kicker">Next picks</p>
      <h2>Both games</h2>
      <p class="note">The plan includes only lines inside the cap. Goldie v4 runs separately at $0 extra.</p>
      {_overview(payload, built_at)}
    </div>
    <div class="game game-powerball">{_game_panel(payload, "powerball", built_at)}</div>
    <div class="game game-megamillions">{_game_panel(payload, "megamillions", built_at)}</div>
  </div>
</div>
<p class="note">{_e(payload.get("prize_note") or "")}</p>
"""
    title = f"Goldie lottery — {payload.get('date', '')}"
    home = f"{root}index.html"
    archive = f"{root}archive/index.html"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<title>{_e(title)}</title>
<style>{CSS}</style>
</head>
<body>
<header class="top">
  <h1><a href="{home}">Goldie lottery</a></h1>
  <p class="stamp">Last updated (ET): {_e(payload.get("updated") or "")}</p>
  <p class="stamp"><a href="{home}">Today</a> · <a href="{archive}">Earlier days</a> · <a href="{root}prediction-history.csv" download>Prediction history (CSV)</a></p>
</header>
<div class="wrap">
{body}
<footer>Draw results from NY Open Data. Jackpots from powerball.com and megamillions.com. No account, no tracking. For fun only.</footer>
</div>
{STALE_SCRIPT}
</body>
</html>
"""


def _archive_index(payloads, root=""):
    items = []
    for payload in payloads:
        href = f"{root}archive/{payload['date']}.html"
        items.append(f'<li><a href="{href}">{_e(payload["date"])}</a> — {_e(payload["updated"])}</li>')
    body = "<section class=\"block\"><h2>Earlier days</h2><ul class=\"clean\">" + "".join(items) + "</ul></section>"
    if not items:
        body = "<section class=\"block\"><h2>Earlier days</h2><p>No saved days yet.</p></section>"
    home = f"{root}index.html"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Earlier days — Goldie lottery</title>
<style>{CSS}</style>
</head>
<body>
<header class="top"><h1><a href="{home}">Goldie lottery</a></h1><p class="stamp">Saved daily reports</p></header>
<div class="wrap">{body}<footer>No tracking. For fun only.</footer></div>
</body>
</html>
"""


def load_archive(report_dir):
    folder = os.path.join(report_dir, "archive")
    payloads = []
    if not os.path.isdir(folder):
        return payloads
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".json"):
            continue
        with open(os.path.join(folder, name), encoding="utf-8") as fh:
            payloads.append(json.load(fh))
    payloads.sort(key=lambda item: item.get("date", ""), reverse=True)
    return payloads


def picks_feed(payload):
    """The upcoming draws as plain data, for the NC Lottery cart extension (extension/).

    `plan` is the same spending plan the site shows: how many
    lines to play on the next drawing, which lines (in LINE_PRIORITY order), and why.
    """
    import lotto_score
    draws = []
    for block in payload.get("upcoming") or []:
        plan = block.get("plan") or {}
        play = plan.get("play") or []
        played = [line["strategy"] for line in play]
        wheel = next((str(line.get("weights", ""))[len("wheel: "):].split(";asof=")[0] for line in play
                      if str(line.get("weights", "")).startswith("wheel: ")), None)
        game = block["game"]
        table = lotto_score._PB_PRIZES if game == "powerball" else lotto_score._MM_PRIZES
        draws.append({
            "game": block["game"],
            "label": block.get("label"),
            "date": block.get("date"),
            "draw_at": block.get("draw_at"),
            "cutoff": block.get("cutoff"),
            "coverage": plan.get("coverage"), "weekly_limit": plan.get("weekly_limit"),
            "plan": {
                "lines": plan.get("lines_per_drawing", len(play)),
                "drawings": plan.get("drawings", 1),
                "dates": plan.get("dates") or [block.get("date")],
                "price": plan.get("price"),
                "cost_next_draw": plan.get("tonight"),
                "jackpot": plan.get("annuity_label"),
                "cash": plan.get("cash_label"),
                "jackpot_known": bool(plan.get("known") and not plan.get("waiting_for")),
                "rule": plan.get("status", "Archived plan"),
                "order": played,
                "wheel": wheel,
            },
            # For checking your own numbers against the last year of draws.
            "past_year": (payload.get("past_year") or {}).get(game, []),
            "prizes": [{"whites": w, "bonus": b, "tier": tier, "amount": amount}
                       for (w, b), (tier, amount) in table.items() if tier != "none"],
            "lines": [
                {"strategy": line["strategy"], "whites": list(line["whites"]), "bonus": line["bonus"],
                 "played": line["strategy"] in played,
                 "rank": played.index(line["strategy"]) + 1 if line["strategy"] in played else None}
                for line in play
            ],
        })
    return {"updated": payload.get("updated"), "version": 3, "draws": draws}


def build_site(report_dir, out_dir):
    payloads = load_archive(report_dir)
    daily_path = os.path.join(report_dir, "daily.json")
    if os.path.exists(daily_path):
        with open(daily_path, encoding="utf-8") as fh:
            current = json.load(fh)
    elif payloads:
        current = payloads[0]
    else:
        raise FileNotFoundError(f"no daily report in {report_dir}")
    os.makedirs(os.path.join(out_dir, "archive"), exist_ok=True)
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(render_report(current, root=""))
    history = os.path.join(report_dir, "prediction-history.csv")
    if os.path.exists(history) and os.path.abspath(report_dir) != os.path.abspath(out_dir):
        shutil.copyfile(history, os.path.join(out_dir, "prediction-history.csv"))
    feed = json.dumps(picks_feed(current), indent=1)
    # Two copies: the site's, and one committed under reports/ that the extension falls
    # back to (raw.githubusercontent.com) if GitHub Pages serves a bad copy.
    for folder in (out_dir, report_dir):
        with open(os.path.join(folder, "picks.json"), "w", encoding="utf-8") as fh:
            fh.write(feed)
    # The extension loads its logic from here, so a fix ships with the site (extension/README.md).
    script = os.path.join(HERE, "extension", "filler.js")
    if os.path.exists(script):
        shutil.copyfile(script, os.path.join(out_dir, "goldie-cart.js"))
    with open(os.path.join(out_dir, "archive", "index.html"), "w", encoding="utf-8") as fh:
        fh.write(_archive_index(payloads, root="../"))
    for payload in payloads:
        path = os.path.join(out_dir, "archive", f"{payload['date']}.html")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(render_report(payload, root="../"))
    return os.path.join(out_dir, "index.html")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build the static daily-report site")
    ap.add_argument("--report-dir", default=os.path.join(HERE, "reports"))
    ap.add_argument("--out", default=os.path.join(HERE, "site"))
    args = ap.parse_args(argv)
    path = build_site(args.report_dir, args.out)
    print(f"Site written: {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
