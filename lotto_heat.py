"""One-year hit counts for white balls and the bonus ball.

Tiers describe how a number's count compares with a fair draw over the same
window. They are labels for the page, not a change to the odds.
"""
import datetime as dt

RED_HOT_RATIO = 1.5
HOT_RATIO = 1.15
WARM_RATIO = 0.85
RECENT_DRAWS = 10
YEAR_DAYS = 365

TIER_LABELS = {
    "red_hot": "Red Hot",
    "hot": "Hot",
    "warm": "Warm",
    "cold": "Cold",
}

HEAT_NOTE = (
    "Every combination has the same odds. Red Hot, Hot, Warm, and Cold describe how often "
    "each number appeared in the last year of winning draws. A streak is history, not a forecast."
)


def _ratio_text(value):
    return f"{value:.2f}".rstrip("0").rstrip(".")


def rules_sentence():
    return (
        f"Red Hot means at least {_ratio_text(RED_HOT_RATIO)}× the typical count, "
        f"Hot at least {_ratio_text(HOT_RATIO)}×, Warm at least {_ratio_text(WARM_RATIO)}×, "
        "and Cold is below that."
    )


def tier_for(hits, expected):
    """Name the tier for a hit count against the fair-draw average."""
    if expected <= 0:
        return "cold"
    ratio = hits / float(expected)
    if ratio >= RED_HOT_RATIO:
        return "red_hot"
    if ratio >= HOT_RATIO:
        return "hot"
    if ratio >= WARM_RATIO:
        return "warm"
    return "cold"


def number_heat(draws, pool, picks_per_draw, as_of, recent=RECENT_DRAWS):
    """Hit stats for numbers 1..pool over the year ending on as_of.

    `draws` is a sequence of (date, numbers), in any order. A draw is counted
    when its date is inside the inclusive window [as_of - 365 days, as_of].
    `picks_per_draw` is 5 for white balls and 1 for the bonus ball.
    """
    as_of = as_of if isinstance(as_of, dt.date) and not isinstance(as_of, dt.datetime) else dt.date.fromisoformat(str(as_of)[:10])
    start = as_of - dt.timedelta(days=YEAR_DAYS)
    window = []
    for when, nums in draws:
        day = when if isinstance(when, dt.date) and not isinstance(when, dt.datetime) else dt.date.fromisoformat(str(when)[:10])
        if start <= day <= as_of:
            window.append((day, [int(n) for n in nums]))
    window.sort(key=lambda row: row[0], reverse=True)
    draw_count = len(window)
    expected = (draw_count * picks_per_draw / pool) if pool else 0.0
    hits = {n: 0 for n in range(1, pool + 1)}
    recent_hits = {n: 0 for n in range(1, pool + 1)}
    last_at = {n: None for n in range(1, pool + 1)}
    recent_slice = window[:recent]
    for index, (_day, nums) in enumerate(window):
        for n in set(nums):
            if n not in hits:
                continue
            hits[n] += 1
            if last_at[n] is None:
                last_at[n] = index
    for _day, nums in recent_slice:
        for n in set(nums):
            if n in recent_hits:
                recent_hits[n] += 1
    numbers = []
    for n in range(1, pool + 1):
        since = draw_count if last_at[n] is None else last_at[n]
        ratio = (hits[n] / expected) if expected else 0.0
        tier = tier_for(hits[n], expected)
        numbers.append({
            "number": n,
            "hits": hits[n],
            "recent_hits": recent_hits[n],
            "draws_since": since,
            "ratio": round(ratio, 3),
            "tier": tier,
            "tier_label": TIER_LABELS[tier],
        })
    return {
        "start": start.isoformat(),
        "end": as_of.isoformat(),
        "first": window[-1][0].isoformat() if window else None,
        "last": window[0][0].isoformat() if window else None,
        "draws": draw_count,
        "pool": pool,
        "picks_per_draw": picks_per_draw,
        "expected": round(expected, 4),
        "recent_draws": len(recent_slice),
        "rules": {
            "red_hot": RED_HOT_RATIO,
            "hot": HOT_RATIO,
            "warm": WARM_RATIO,
        },
        "note": HEAT_NOTE,
        "rules_text": rules_sentence(),
        "numbers": numbers,
    }
