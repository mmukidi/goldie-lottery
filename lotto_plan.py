"""Shared, deterministic selection policy. All dates refer to Eastern draw dates."""
import datetime as dt
import itertools
import math
import os
import random


import lotto_data as data
import lotto_predictor as model
import lotto_score as score
import lotto_wheel

VERSION = "3"
MODES = ("coverage", "wheel", "random")


def settings():
    budget = int(os.getenv("GOLDIE_WEEKLY_LIMIT", "20"))
    lines = int(os.getenv("GOLDIE_LINES", "1"))
    mode = os.getenv("GOLDIE_MODE", "coverage")
    if budget < 0 or not 1 <= lines <= 3 or mode not in MODES:
        raise ValueError("Expected a nonnegative weekly limit, 1–3 lines and coverage/wheel/random")
    return budget, lines, mode


def allocation(game, target):
    """Reserve one line per draw before extras. Independent of refresh order."""
    budget, lines, mode = settings()
    monday = target - dt.timedelta(days=target.weekday())
    count = 0
    for _ in range(lines):
        for offset in range(7):
            day = monday + dt.timedelta(days=offset)
            for key, cfg in data.GAMES.items():
                if offset not in cfg["weekdays"]:
                    continue
                cost = score.ticket_cost(key, day)
                if budget >= cost:
                    budget -= cost
                    count += int(key == game and day == target)
    return count, mode


def predecessor(game, target):
    day = data.last_expected_draw(game, dt.datetime.combine(target, dt.time()))
    if game == "powerball" and day.weekday() == 0 and day < dt.date(2021, 8, 23):
        day -= dt.timedelta(days=2)
    return day


def controls(game, target, count, seed="control"):
    cfg = data.GAMES[game]
    rng = random.Random(f"{seed}:{game}:{target}")
    result = []
    while len(result) < count:
        line = (sorted(rng.sample(range(1, cfg["whites"] + 1), 5)), rng.randint(1, cfg["bonus"]))
        if line not in result:
            result.append(line)
    return result


def build(game, target, draws, existing, days=365, learn=True, window=60, *, simulation=False):
    cfg = data.GAMES[game]
    prior = sorted((r for r in draws if r[0] < target), reverse=True)
    if not prior or prior[0][0] != predecessor(game, target):
        raise ValueError("waiting for the preceding draw")
    history, _ = model.history_for(prior, target, days, cfg)
    if len(history) < 30:
        raise ValueError("need at least 30 earlier draws")
    previous = {}
    for row in sorted(existing, key=lambda r: r["target_date"]):
        if row["game"] == game and row["target_date"] < target.isoformat():
            previous[row["strategy"]] = list(map(int, row["whites"].split()))
    names = [name for name, _ in model.STRATEGIES]
    tuned = None
    if learn and model.build_tests(prior, cfg, target, days, window):
        tuned = model.tune(prior, cfg, target, days, window)
        names.append(model.ADAPTIVE_NAME)
    candidates = model.joint_lines(history, cfg, names, tuned, previous)
    count, mode = allocation(game, target)
    by_name = {r[0]: r for r in candidates}
    import lotto_feedback
    priority = list(model.JOINT_PRIORITY)
    decision = "fixed policy"
    if tuned and mode == "coverage" and count == 1:
        lead, decision = lotto_feedback.priority(game, prior, existing, simulation)
        priority.remove(lead)
        priority.insert(0, lead)
    selected = [by_name[n] for n in priority if n in by_name][:count]
    if mode == "wheel" and count >= 2:
        white, bonus = model.consensus_votes(history, cfg)
        wheel = lotto_wheel.wheel(model.rank_order(white, history), model.rank_order(bonus, history), count)
        selected = [(n, w, b) for n, (w, b) in zip(lotto_wheel.wheel_names(count), wheel["lines"])]
        candidates.extend(selected)
    if mode == "random":
        selected = [(f"Random sample {i}", w, b)
                    for i, (w, b) in enumerate(controls(game, target, count, "sample"), 1)]
        candidates.extend(selected)
    for i, (w, b) in enumerate(controls(game, target, max(1, count)), 1):
        candidates.append((model.CONTROL_NAME if i == 1 else f"Control {i}", w, b))
    order = [r[0] for r in selected]
    rows = []
    for name, whites, bonus in candidates:
        rank = order.index(name) + 1 if name in order else 0
        label = score.format_weights(name, tuned)
        if name == model.CONTROL_NAME or name.startswith("Control "):
            label = "random"
        if name.startswith("Key-number wheel"):
            label = "wheel: " + wheel["guarantee"]
        meta = f"asof={prior[0][0]};mode={mode};slot={rank};days={days};window={window};learn={int(learn)}"
        meta += f";popularity={os.getenv('GOLDIE_POPULARITY', '1')};limit={settings()[0]};count={count}"
        meta += f";size={len(candidates)};tuned={int(tuned is not None)};decision={decision}"
        if tuned and name == model.ADAPTIVE_NAME:
            for scope in ("whites", "bonus"):
                stats = tuned[scope]
                meta += f";{scope}_z={stats['z']:.6g};{scope}_tests={stats['n']}"
        rows.append(dict(game=game, target_date=target.isoformat(), strategy=name,
                         whites=" ".join(map(str, sorted(whites))), bonus=bonus,
                         version=VERSION, weights=f"{label};{meta}"))
    return rows, tuned


def metadata(row):
    return dict(field.split("=", 1) for field in row.get("weights", "").split(";") if "=" in field)


def active(game, target, rows):
    count, mode = allocation(game, target)
    if not rows:
        return [], "Awaiting a validated draw and a saved set"
    if not count:
        return [], "No allocation under the weekly limit"
    if any(str(r.get("version")) != VERSION for r in rows):
        return [], "Archived legacy set · input date unverified"
    tags = [metadata(r) for r in rows]
    if "size" in tags[0]:
        import lotto_feedback
        if lotto_feedback.validate_set(game, target, rows, simulation="generated_at" not in rows[0]):
            return [], "Unverified or incomplete recommendation set"
    if any(t.get("asof") != str(predecessor(game, target)) for t in tags):
        return [], "Archived · stale inputs"
    if any(t.get("mode") != mode for t in tags):
        return [], "Settings changed · next new set will use them"
    if any(t.get("count") != str(count) for t in tags):
        return [], "Saved allocation changed"
    slots = sorted((int(t["slot"]), i) for i, t in enumerate(tags) if t.get("slot", "0") != "0")
    if [s for s, _ in slots] != list(range(1, count + 1)):
        return [], "Saved set incomplete or allocation changed"
    return [rows[i] for _, i in slots], f"v{VERSION} · {mode} · results through {tags[0]['asof']} · {tags[0].get('decision', 'fixed policy')}"


def metrics(game, lines):
    """Count outcomes with >=3 whites by enumerating only the union of ticket whites."""
    cfg = data.GAMES[game]
    pool, bonus = cfg["whites"], cfg["bonus"]
    groups = [set(r["whites"]) for r in lines]
    union = set().union(*groups)
    balls = len({r["bonus"] for r in lines})
    favorable = sum(math.comb(pool - len(union), 5 - k)
                    for k in range(3, 6) for subset in itertools.combinations(union, k)
                    if any(len(g.intersection(subset)) >= 3 for g in groups))
    total = math.comb(pool, 5)
    return dict(whites=len(union), bonuses=balls, repeated_whites=5 * len(lines) - len(union),
                any_prize=(balls + (bonus - balls) * favorable / total) / bonus,
                jackpot=len({(tuple(sorted(r["whites"])), r["bonus"]) for r in lines}) / (total * bonus))


def describe(plan):
    m = plan["coverage"]
    details = f"{plan['status']} · weekly limit ${plan['weekly_limit']} across both games."
    if m["whites"]:
        details += (f" {m['whites']} distinct whites, {m['repeated_whites']} repeats, {m['bonuses']} special balls."
                    f" Any prize {m['any_prize']:.4%} · jackpot 1 in {1/m['jackpot']:,.0f}.")
    return details + " No proven predictive advantage."
