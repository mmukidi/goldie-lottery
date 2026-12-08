#!/usr/bin/env python3
"""Static site for the daily report. Plain HTML and CSS, no network assets, no analytics.

    python lotto_site.py              # read reports/ and write site/
    python lotto_site.py --out /tmp/site
"""
import argparse
import html
import json
import os
import sys

import lotto_report
from lotto_data import GAMES

HERE = os.path.dirname(os.path.abspath(__file__))

CSS = """
:root {
  --ink: #1c1917;
  --muted: #57534e;
  --paper: #f6f1e8;
  --card: #fffdf8;
  --line: #e6dccf;
  --green: #0c7a43;
  --pb: #c81e1e;
  --mb: #e0a106;
  --navy: #1e293b;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  color: var(--ink);
  background: var(--paper);
  font: 17px/1.45 "Segoe UI", system-ui, sans-serif;
}
a { color: #9a3412; }
header.top {
  background: var(--navy);
  color: #f8fafc;
  padding: 22px 16px 18px;
}
header.top a { color: #fde68a; }
header.top h1 { font-size: 1.55rem; line-height: 1.2; margin: 0 0 6px; }
.stamp { margin: 0; color: #e2e8f0; font-size: 0.95rem; }
.wrap { max-width: 42rem; margin: 0 auto; padding: 12px 16px 56px; }
.honesty, section {
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: 16px;
  padding: 14px 14px 8px;
  margin: 14px 0;
}
.honesty { background: #fff7ed; border-color: #fdba74; }
h2 { font-size: 1.2rem; margin: 2px 0 10px; }
h3 { font-size: 1.05rem; margin: 12px 0 4px; }
p { margin: 0 0 10px; }
.meta, .note { color: var(--muted); font-size: 0.95rem; }
.balls { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin: 6px 0 8px; }
.ball {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 2.35rem;
  height: 2.35rem;
  padding: 0 0.15rem;
  border-radius: 999px;
  background: #fff;
  border: 2px solid #d6d3d1;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
  letter-spacing: -0.02em;
}
.ball.powerball { background: var(--pb); border-color: #8f1212; color: white; }
.ball.megaball { background: var(--mb); border-color: #a16207; color: #1c1917; }
.ball.hit { background: var(--green); border-color: #085c32; color: white; }
.ball.powerball.hit, .ball.megaball.hit { box-shadow: 0 0 0 3px var(--green); }
.plus { color: var(--muted); font-weight: 700; padding: 0 2px; }
.pick { border-top: 1px solid var(--line); padding: 10px 0 4px; }
.pick h3 { margin-top: 0; }
.row { padding: 8px 0; border-top: 1px solid var(--line); }
.row:first-of-type { border-top: 0; }
ul.clean { padding-left: 1.1rem; margin: 0 0 10px; }
ul.clean li { margin: 0 0 6px; }
footer { color: var(--muted); font-size: 0.9rem; margin-top: 8px; }
.archive a { display: inline-block; margin: 0 10px 8px 0; }
.tabs input { position: absolute; opacity: 0; pointer-events: none; }
.tabbar { display: flex; gap: 8px; position: sticky; top: 0; z-index: 3; background: var(--paper); padding: 10px 0 4px; }
.tabbar label { flex: 1; text-align: center; padding: 12px 8px; border-radius: 999px; border: 2px solid var(--line); background: white; font-weight: 700; }
#tab-pb:checked ~ .tabbar label[for="tab-pb"] { background: var(--pb); color: white; border-color: var(--pb); }
#tab-mm:checked ~ .tabbar label[for="tab-mm"] { background: var(--mb); color: #1c1917; border-color: #a16207; }
.panels .game { display: none; }
#tab-pb:checked ~ .panels .game-powerball { display: block; }
#tab-mm:checked ~ .panels .game-megamillions { display: block; }
.plan { background: var(--navy); color: #f8fafc; border-radius: 16px; padding: 16px 16px 8px; margin: 4px 0 14px; }
.plan h2, .plan h3 { color: white; }
.plan .pot { font-size: 2.05rem; font-weight: 800; letter-spacing: -0.03em; margin: 0 0 4px; }
.plan .cash { color: #cbd5e1; margin: 0 0 8px; }
.plan .ball { color: #1c1917; }
.when-past { display: none; }
.plan.stale .when-upcoming { display: none; }
.plan.stale .when-past { display: block; }
.plan .note, .plan .meta { color: #e2e8f0; }
.plan .pick { border-top-color: #334155; }
@media (max-width: 520px) {
  header.top h1 { font-size: 1.35rem; }
  .ball { min-width: 2.05rem; height: 2.05rem; font-size: 0.95rem; }
  .plan .pot { font-size: 1.7rem; }
}
"""


def _e(value):
    return html.escape(str(value), quote=True)


def _ball(number, kind, hit=False):
    classes = ["ball"]
    if kind in ("powerball", "megaball"):
        classes.append(kind)
    if hit:
        classes.append("hit")
    label = f"{number:02d}" + (" ✓" if hit else "")
    return f'<span class="{" ".join(classes)}">{_e(label)}</span>'


def _ball_row(whites, bonus, bonus_kind, winning_whites=None, winning_bonus=None):
    winning_whites = set(winning_whites or [])
    parts = [_ball(n, "white", n in winning_whites) for n in whites]
    parts.append('<span class="plus">+</span>')
    hit = winning_bonus is not None and bonus == winning_bonus
    parts.append(_ball(bonus, bonus_kind, hit))
    return '<div class="balls">' + "".join(parts) + "</div>"


def _bonus_kind(game):
    return "powerball" if game == "powerball" else "megaball"


def _money(amount):
    if amount is None:
        return "jackpot"
    if amount == 0:
        return "$0"
    return f"${amount:,}"


def _one(rows, game):
    for row in rows or []:
        if row.get("game") == game:
            return row
    return {}


def _active_game(payload):
    dates = {row["game"]: row.get("date") or "9999" for row in payload.get("upcoming") or []}
    return min(GAMES, key=lambda game: dates.get(game, "9999"))


def _panel(payload, game):
    cfg = GAMES[game]
    kind = _bonus_kind(game)
    latest = _one(payload["latest"], game)
    result = _one(payload["results"], game)
    upcoming = _one(payload["upcoming"], game)
    recent = _one(payload["recent"], game)
    plan = upcoming.get("plan") or {}
    chunks = []
    draw_at = _e(upcoming.get("draw_at") or "")
    following = _e(upcoming.get("following_pretty") or "")
    chunks.append(
        f'<section class="plan" data-draw="{draw_at}" data-following="{following}">'
        f'<h2 class="when-upcoming">Next draw</h2>'
        f'<h2 class="when-past">That draw has already happened</h2>'
        f'<p class="when-past note">Next drawing: {following}. '
        f'Lines for it are saved on the next refresh, before the 10:00 PM ET cutoff. '
        f'The numbers below were logged for the draw that passed.</p>')
    if not upcoming:
        chunks.append("<p>No upcoming draw.</p></section>")
    else:
        chunks.append(
            f'<p class="meta">{_e(upcoming["pretty"])}. Draw at {_e(upcoming["draw_time"])}. '
            f'Sales cutoff <strong>{_e(upcoming["cutoff"])}</strong>.</p>')
        if plan.get("known") and plan.get("annuity_label"):
            chunks.append(f'<p class="pot">{_e(plan["annuity_label"])}</p>')
            if plan.get("cash_label"):
                chunks.append(f'<p class="cash">Cash value about {_e(plan["cash_label"])}.</p>')
            chunks.append('<p class="note">Advertised annuity jackpot. The ladder uses this headline number.</p>')
        else:
            chunks.append("<p>Advertised jackpot was not available, so the plan stays at 1 line on the next drawing.</p>")
        drawings = plan.get("drawings", 1)
        per = plan.get("lines_per_drawing", 1)
        if drawings == 1:
            headline = f"Play {lotto_report.count_phrase(per, 'line')} on the next drawing."
        else:
            headline = (
                f"Play {lotto_report.count_phrase(per, 'line')} on each of the next "
                f"{lotto_report.count_phrase(drawings, 'drawing')}.")
        chunks.append(
            f'<p><strong>{_e(headline)}</strong> '
            f'Tonight ${plan.get("tonight", 0):,.0f}. '
            f'Full cap ${plan.get("total", 0):,.0f} if you follow every date.</p>')
        if plan.get("date_labels"):
            chunks.append("<p class=\"note\">" + _e("; ".join(plan["date_labels"])) + "</p>")
        if drawings > 1:
            chunks.append(
                "<p class=\"note\">Only the first date is logged tonight. Later dates keep the same line count. "
                "Their numbers are written the morning of that draw, after the results in between are in.</p>")
        chunks.append(f'<p class="note">{_e(lotto_report.SPEND_NOTE)}</p>')
        chunks.append(f'<p class="note">{_e(lotto_report.DIVERSIFY_NOTE)}</p>')
        if not plan.get("play"):
            chunks.append("<p>No lines are logged for the next draw yet.</p>")
        else:
            chunks.append("<p>Lines inside the cap:</p>")
            for line in plan["play"]:
                chunks.append('<div class="pick">')
                chunks.append(f'<h3>{_e(line["strategy"])}</h3>')
                chunks.append(_ball_row(line["whites"], line["bonus"], kind))
                chunks.append("</div>")
        chunks.append("</section>")
        chunks.append("<section><h2>Every saved line</h2>")
        chunks.append('<p class="note">Logged before the sales cutoff. A logged line is not rewritten after that.</p>')
        if not upcoming.get("lines"):
            chunks.append("<p>No lines logged for this draw yet.</p>")
        for line in upcoming.get("lines") or []:
            chunks.append('<div class="pick">')
            chunks.append(f'<h3>{_e(line["strategy"])}</h3>')
            chunks.append(_ball_row(line["whites"], line["bonus"], kind))
            chunks.append("</div>")
        chunks.append("</section>")
    chunks.append("<section><h2>Latest winning draw</h2>")
    if not latest.get("whites"):
        chunks.append("<p>No draws stored yet.</p>")
    else:
        chunks.append(f'<p class="meta">{_e(latest["pretty"])}</p>')
        chunks.append(_ball_row(latest["whites"], latest["bonus"], kind))
        if latest.get("multiplier"):
            chunks.append(
                f'<p class="note">{_e(latest["multiplier_name"])} {latest["multiplier"]}× was drawn. '
                "Prizes on this page are base amounts; the multiplier is not applied.</p>")
    chunks.append("</section><section><h2>How our picks did</h2>")
    if not result.get("whites"):
        chunks.append("<p>No draw to score.</p>")
    else:
        chunks.append(f'<p class="meta">Winning numbers, {_e(result["pretty"])}</p>')
        chunks.append(_ball_row(result["whites"], result["bonus"], kind))
        if not result.get("lines"):
            chunks.append("<p>No lines were logged before this draw.</p>")
        for line in result.get("lines") or []:
            special = "special hit" if line["special_match"] else "special miss"
            prize = "jackpot" if line["prize_tier"] == "jackpot" else _money(line["base_prize"])
            chunks.append('<div class="pick">')
            chunks.append(
                f'<h3>{_e(line["strategy"])}</h3>'
                f'<p class="meta">{line["white_matches"]} white(s), {_e(special)}, {_e(prize)}'
                f' ({_e(line["prize_tier"])})</p>')
            chunks.append(_ball_row(line["whites"], line["bonus"], kind, result["whites"], result["bonus"]))
            chunks.append("</div>")
    chunks.append("</section><section><h2>Recent history</h2>")
    chunks.append("<p class=\"note\">Last 10 draws. The best line has the most white matches; a special-ball hit breaks a tie.</p>")
    if not recent.get("rows"):
        chunks.append("<p>No draws stored.</p>")
    for row in recent.get("rows") or []:
        chunks.append('<div class="row">')
        chunks.append(f'<p class="meta">{_e(row["short"])}</p>')
        chunks.append(_ball_row(row["whites"], row["bonus"], kind))
        if row.get("multiplier"):
            chunks.append(f'<p class="note">Drawn multiplier {row["multiplier"]}× (not applied to prizes).</p>')
        if not row["best"]:
            chunks.append("<p>No logged lines.</p>")
        else:
            best = row["best"]
            special = "special hit" if best["special_match"] else "special miss"
            prize = "jackpot" if best["prize_tier"] == "jackpot" else _money(best["base_prize"])
            chunks.append(
                f'<p>Best: {_e(", ".join(best["strategies"]))} — '
                f'{best["white_matches"]} white(s), {_e(special)}, {_e(prize)}.</p>')
        chunks.append("</div>")
    chunks.append("</section><section><h2>Scorecard vs random</h2>")
    rows = [row for row in payload.get("summary") or [] if row["game"] == game]
    if not rows:
        chunks.append("<p>No logged lines have been scored yet.</p>")
    else:
        for row in rows:
            chunks.append(
                f'<div class="row"><h3>{_e(row["strategy"])}</h3>'
                f'<p>Whites <strong>{row["avg_whites"]:.2f}</strong> vs {row["random_whites"]:.2f} random '
                f'(z {row["z_whites"]:+.2f}). Special <strong>{100 * row["special_rate"]:.1f}%</strong> vs '
                f'{100 * row["random_special"]:.1f}% (z {row["z_special"]:+.2f}). '
                f'{_e(_money(row["prize_dollars"]))} prizes vs {_e(_money(row["cost_dollars"]))} cost '
                f'over {row["draws"]} draw(s).</p></div>')
    chunks.append("</section><section><h2>What we missed</h2>")
    missed = [block for block in payload.get("missed") or [] if block["game"] == game]
    if not missed:
        chunks.append("<p>No scored draw yet.</p>")
    for block in missed:
        chunks.append(f'<h3>{_e(block["date"])}</h3>')
        chunks.append(_ball_row(block["winning_whites"], block["winning_bonus"], kind))
        who = ", ".join(block["closest"])
        special = "hit" if block["closest_special"] else "miss"
        chunks.append(
            f'<p>Closest at {block["closest_whites"]} white(s), special {_e(special)}: {_e(who)}.</p>')
        if block["unpicked_whites"]:
            chunks.append("<p>No logged line had these winning whites:</p>")
            chunks.append('<div class="balls">' + "".join(_ball(n, "white", False) for n in block["unpicked_whites"]) + "</div>")
        else:
            chunks.append("<p>Every winning white ball was on at least one logged line.</p>")
        if block["special_unpicked"]:
            chunks.append(f'<p>No logged line had {_e(cfg["bonus_name"])} {block["winning_bonus"]:02d}.</p>')
        chunks.append('<ul class="clean">')
        for info in block.get("placements") or []:
            picked = "picked by a line" if info.get("picked_by_any") else "not picked"
            rank = "n/a" if info.get("formula_rank") is None else f"#{info['formula_rank']}"
            chunks.append(
                f'<li><strong>{info["number"]:02d}</strong> — {_e(info["bucket"])}, {_e(info["half"])} half, '
                f'{_e(info["decade"])}, formula rank {_e(rank)}, {_e(picked)}.</li>')
        chunks.append("</ul>")
    chunks.append("</section><section><h2>What to try next time</h2>")
    chunks.append(
        "<p>Do not retune off the last draw. The adaptive strategy changes a weight only when a "
        f'walk-forward replay beats the default by z &gt;= {_e(payload["z_bar"])}. '
        "Logged hits are not an extra training set.</p>")
    note = (payload.get("tuner") or {}).get(game)
    chunks.append(f"<p>{_e(note or 'The adaptive tuner was not run for this copy of the report.')}</p>")
    chunks.append(f'<p class="honesty">{_e(payload["honesty"])}</p></section>')
    return "\n".join(chunks)


def render_report(payload, root=""):
    """Full daily page. `root` is '' from the site root and '../' from archive pages."""
    active = _active_game(payload)
    pb_checked = " checked" if active == "powerball" else ""
    mm_checked = " checked" if active == "megamillions" else ""
    body = f"""
<p class="honesty">{_e(payload["honesty"])}</p>
<div class="tabs">
  <input type="radio" name="gametab" id="tab-pb"{pb_checked}>
  <input type="radio" name="gametab" id="tab-mm"{mm_checked}>
  <div class="tabbar">
    <label for="tab-pb">Powerball</label>
    <label for="tab-mm">Mega Millions</label>
  </div>
  <div class="panels">
    <div class="game game-powerball">{_panel(payload, "powerball")}</div>
    <div class="game game-megamillions">{_panel(payload, "megamillions")}</div>
  </div>
</div>
<p class="note">{_e(payload.get("prize_note") or "")}</p>
"""
    title = f"Goldie lottery — {payload['date']}"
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
  <p class="stamp">Last updated (ET): {_e(payload["updated"])}</p>
  <p class="stamp"><a href="{home}">Today</a> · <a href="{archive}">Earlier days</a></p>
</header>
<div class="wrap">
{body}
<footer>Draw results from NY Open Data. Jackpots from powerball.com and megamillions.com. No account, no tracking. For fun only.</footer>
</div>
<script>
(function () {{
  var nodes = document.querySelectorAll("[data-draw]");
  for (var i = 0; i < nodes.length; i++) {{
    var when = Date.parse(nodes[i].getAttribute("data-draw"));
    if (when && Date.now() >= when) nodes[i].classList.add("stale");
  }}
}})();
</script>
</body>
</html>
"""


def _archive_index(payloads, root=""):
    items = []
    for payload in payloads:
        href = f"{root}archive/{payload['date']}.html"
        items.append(f'<li><a href="{href}">{_e(payload["date"])}</a> — {_e(payload["updated"])}</li>')
    body = "<section><h2>Earlier days</h2><ul class=\"clean\">" + "".join(items) + "</ul></section>"
    if not items:
        body = "<section><h2>Earlier days</h2><p>No saved days yet.</p></section>"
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
