#!/usr/bin/env python3
"""Canonical Powerball and Mega Millions history.

One refresh (see update_data.py) pulls NY Open Data and writes:

- data/powerball_draws.csv
    Every kept Powerball draw since the 2015-10-07 matrix (whites 1-69, Powerball 1-26).
- data/megamillions_draws.csv
    Current Mega Millions matrix only, since 2025-04-08 (whites 1-70, Mega Ball 1-24).
- data/megamillions_bonus25.csv
    Older Mega Millions draws kept separate: 2017-10-31 through 2025-04-07
    (whites 1-70, Mega Ball 1-25).
- data/megamillions_old_format_2025.csv
    Derived slice of the bonus-25 file (calendar 2025 only), rewritten on each refresh
    so the study workbook's "old format" sheet stays in lockstep.

Scripts should load through load_draws (current matrix, newest first) or load_history
(full kept history, oldest first). The old long_*.csv copies are read once, if they
are still on disk, as a gap-fill — they are not written back.

Refresh is idempotent: draws are keyed by date, an existing date is never overwritten,
rows outside the kept eras are ignored, and in-era rows that fail the ball checks are
skipped and counted.
"""
import csv
import datetime as dt
import json
import os
import re
import urllib.parse
import urllib.request

try:
    from zoneinfo import ZoneInfo
except Exception:
    ZoneInfo = None

FEED = "https://data.ny.gov/resource/{ds}.json"
SALES_CUTOFF_HOUR_ET = 22
DRAW_CLOCK = {"powerball": (22, 59), "megamillions": (23, 0)}
CSV_HEADER = ["date", "n1", "n2", "n3", "n4", "n5", "bonus", "multiplier"]

GAMES = {
    "powerball": dict(
        label="Powerball", dataset="d6yy-54nr", whites=69, bonus=26, bonus_name="Powerball",
        weekdays={0, 2, 5}, draw_time="10:59 PM ET",
        matrix_start=dt.date(2015, 10, 7), history_start=dt.date(2015, 10, 7),
        ticket_cost=2),
    "megamillions": dict(
        label="Mega Millions", dataset="5xaw-6ayf", whites=70, bonus=24, bonus_name="Mega Ball",
        weekdays={1, 4}, draw_time="11:00 PM ET",
        # Bonus ball changed from 1-25 to 1-24 on the 2025-04-08 draw.
        # Predictor math uses only this matrix. Older 1-25 draws live in a separate file.
        matrix_start=dt.date(2025, 4, 8), history_start=dt.date(2017, 10, 31),
        ticket_cost=5),
}

_ARCHIVE_TXT = {
    "powerball": "history_powerball_2015_2024.txt",
    "megamillions": "history_megamillions_2017_2024.txt",
}


def now_et():
    if ZoneInfo:
        try:
            return dt.datetime.now(ZoneInfo("America/New_York"))
        except Exception:
            pass
    return dt.datetime.now()


def _as_et(now):
    now = now or now_et()
    if now.tzinfo is None or ZoneInfo is None:
        return now
    try:
        return now.astimezone(ZoneInfo("America/New_York"))
    except Exception:
        return now


def draws_path(game, data_dir):
    return os.path.join(data_dir, f"{game}_draws.csv")


def bonus25_path(data_dir):
    return os.path.join(data_dir, "megamillions_bonus25.csv")


def old_format_2025_path(data_dir):
    return os.path.join(data_dir, "megamillions_old_format_2025.csv")


def era_for(game, when):
    """Return the matrix era for a draw date, or None if this repo does not keep it.

    Powerball before 2015-10-07 (5/59 + 1/35) and Mega Millions before 2017-10-31
    (5/75 + 1/15) are not stored. Numbers from those draws can fall inside today's
    ranges by chance, so the date gate is required.
    """
    cfg = GAMES[game]
    if when < cfg["history_start"]:
        return None
    if game == "megamillions" and when < cfg["matrix_start"]:
        return {"name": "bonus25", "whites": 70, "bonus": 25, "current": False}
    return {"name": "current", "whites": cfg["whites"], "bonus": cfg["bonus"], "current": True}


def validate_draw(game, when, whites, bonus):
    """Return (ok, reason). reason is 'current' or 'bonus25' when ok."""
    era = era_for(game, when)
    if era is None:
        return False, "outside kept history"
    if len(whites) != 5 or len(set(whites)) != 5:
        return False, "whites must be 5 distinct numbers"
    if any(n < 1 or n > era["whites"] for n in whites):
        return False, f"white ball outside 1-{era['whites']}"
    if bonus < 1 or bonus > era["bonus"]:
        return False, f"bonus ball outside 1-{era['bonus']}"
    return True, era["name"]


def parse_feed_row(game, row):
    """Convert one NY Open Data record to (date, sorted whites, bonus)."""
    when = dt.date.fromisoformat(str(row["draw_date"])[:10])
    nums = [int(x) for x in str(row["winning_numbers"]).split()]
    if game == "powerball":
        if len(nums) < 6:
            raise ValueError("powerball row needs 6 numbers")
        whites, bonus = nums[:5], nums[5]
    else:
        if len(nums) < 5 or row.get("mega_ball") in (None, ""):
            raise ValueError("megamillions row needs 5 numbers and mega_ball")
        whites, bonus = nums[:5], int(row["mega_ball"])
    return when, sorted(whites), int(bonus)


def feed_multiplier(row):
    """Drawn Power Play / Megaplier when the feed has one. Not a prize adjustment."""
    raw = row.get("multiplier") if isinstance(row, dict) else None
    if raw in (None, ""):
        return None
    try:
        value = int(str(raw).strip())
    except ValueError:
        return None
    return value if value > 0 else None


def _read_csv(path):
    if not path or not os.path.exists(path):
        return []
    out = []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if not row.get("date"):
                continue
            try:
                when = dt.date.fromisoformat(row["date"])
                whites = [int(row[f"n{i}"]) for i in range(1, 6)]
                bonus = int(row["bonus"])
            except (KeyError, TypeError, ValueError):
                continue
            mult = feed_multiplier(row)
            out.append((when, whites, bonus, mult))
    return out


def _quad(draw):
    """(date, whites, bonus, multiplier or None)."""
    mult = draw[3] if len(draw) > 3 else None
    return draw[0], list(draw[1]), int(draw[2]), mult


def _format_csv(draws):
    lines = [",".join(CSV_HEADER)]
    for draw in sorted(draws, key=lambda row: row[0]):
        when, whites, bonus, mult = _quad(draw)
        mult_txt = "" if mult is None else str(mult)
        lines.append(",".join([when.isoformat(), *[str(n) for n in whites], str(bonus), mult_txt]))
    return "\n".join(lines) + "\n"


def _write_if_changed(path, draws):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    text = _format_csv(draws)
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            if fh.read() == text:
                return False
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    return True


def load_draws(game, data_dir):
    """Current-matrix draws, newest first: (date, sorted whites, bonus)."""
    out = []
    for when, whites, bonus, _mult in _read_csv(draws_path(game, data_dir)):
        era = era_for(game, when)
        if era and era["current"]:
            out.append((when, sorted(whites), bonus))
    return sorted(out, key=lambda row: row[0], reverse=True)


def load_details(game, data_dir):
    """Current-matrix draws, newest first, including the feed multiplier when we have it."""
    out = []
    for when, whites, bonus, mult in _read_csv(draws_path(game, data_dir)):
        era = era_for(game, when)
        if era and era["current"]:
            out.append({"date": when, "whites": sorted(whites), "bonus": bonus, "multiplier": mult})
    return sorted(out, key=lambda row: row["date"], reverse=True)


def load_history(game, data_dir):
    """Full kept history, oldest first. Mega Millions includes the separate 1-25 era."""
    rows = []
    for when, whites, bonus, _mult in _read_csv(draws_path(game, data_dir)):
        rows.append((when, sorted(whites), bonus))
    if game == "megamillions":
        for when, whites, bonus, _mult in _read_csv(bonus25_path(data_dir)):
            rows.append((when, sorted(whites), bonus))
    by_date = {}
    for when, whites, bonus in rows:
        by_date.setdefault(when, (when, whites, bonus))
    return [by_date[key] for key in sorted(by_date)]


def load_mm_old_format_2025(data_dir):
    """2025 Mega Millions draws from before the 2025-04-08 matrix change."""
    start = dt.date(2025, 1, 1)
    end = GAMES["megamillions"]["matrix_start"]
    return [row for row in load_history("megamillions", data_dir) if start <= row[0] < end]


def save_draws(game, data_dir, draws):
    """Rewrite the current-matrix file. Non-current rows in `draws` are dropped."""
    current = []
    for when, whites, bonus in draws:
        era = era_for(game, when)
        if era and era["current"]:
            current.append((when, sorted(whites), int(bonus)))
    _write_if_changed(draws_path(game, data_dir), current)


def parse_draw_text(game, text):
    parsed = []
    if "[" in text and "{" in text:
        try:
            blob = json.loads(text[text.index("["):text.rindex("]") + 1])
            for row in blob:
                try:
                    parsed.append(parse_feed_row(game, row))
                except (KeyError, TypeError, ValueError):
                    continue
        except (json.JSONDecodeError, ValueError):
            parsed = []
    if parsed:
        return parsed
    for line in text.splitlines():
        parts = line.replace("|", " ").replace(",", " ").split()
        if len(parts) != 7:
            continue
        try:
            when = dt.date.fromisoformat(parts[0])
            nums = [int(x) for x in parts[1:]]
        except ValueError:
            continue
        parsed.append((when, sorted(nums[:5]), nums[5]))
    return parsed


def _archive_draws(game, data_dir):
    found = []
    long_path = os.path.join(data_dir, f"long_{game}.csv")
    found.extend(_read_csv(long_path))
    if game == "megamillions":
        found.extend(_read_csv(old_format_2025_path(data_dir)))
    txt = os.path.join(data_dir, _ARCHIVE_TXT[game])
    if os.path.exists(txt):
        with open(txt, encoding="utf-8") as fh:
            found.extend(parse_draw_text(game, fh.read()))
    return found


def _consider(store, draw, source, stats, count_new):
    when, whites, bonus, mult = _quad(draw)
    whites = sorted(whites)
    ok, reason = validate_draw(store["game"], when, whites, bonus)
    if not ok:
        if reason == "outside kept history":
            stats["ignored"] += 1
        else:
            stats["bad"] += 1
            if len(stats["examples"]) < 5:
                stats["examples"].append(f"{when.isoformat()} {whites} + {bonus} ({reason})")
        return
    existing = store["by_date"].get(when)
    if existing is not None:
        if existing[1] != whites or existing[2] != bonus:
            stats["conflicts"] += 1
            if len(stats["conflict_examples"]) < 5:
                stats["conflict_examples"].append(
                    f"{when.isoformat()} kept {existing[1]}+{existing[2]}, rejected {whites}+{bonus} from {source}")
            return
        if existing[3] is None and mult is not None:
            store["by_date"][when] = (when, whites, bonus, mult)
            stats["multipliers"] += 1
        return
    store["by_date"][when] = (when, whites, bonus, mult)
    if count_new:
        stats[source] += 1


def last_expected_draw(game, now=None):
    """Most recent draw date that should already have happened, in ET."""
    now = _as_et(now)
    cfg = GAMES[game]
    hour, minute = DRAW_CLOCK[game]
    today = now.date()
    if today.weekday() in cfg["weekdays"]:
        draw_at = dt.datetime(today.year, today.month, today.day, hour, minute)
        clock = now.replace(tzinfo=None) if now.tzinfo else now
        if clock >= draw_at:
            return today
    day = today - dt.timedelta(days=1)
    while day.weekday() not in cfg["weekdays"]:
        day -= dt.timedelta(days=1)
    return day


def staleness(game, latest, now=None):
    expected = last_expected_draw(game, now)
    if latest is None:
        return expected, None
    behind = (expected - latest).days
    return expected, max(0, behind)


def _message(game, stats, latest, now, feed_error):
    cfg = GAMES[game]
    if feed_error:
        text = f"could not reach the lottery feed ({feed_error}); using saved data"
    elif stats["feed"] or stats["archive"] or stats["official"]:
        parts = []
        if stats["feed"]:
            parts.append(f"{stats['feed']} from the feed")
        if stats["official"]:
            parts.append(f"{stats['official']} from the official results page")
        if stats["archive"]:
            parts.append(f"{stats['archive']} from local archives")
        total = stats["feed"] + stats["archive"] + stats["official"]
        text = f"added {total} draw(s) ({', '.join(parts)})"
    else:
        text = "already up to date"
    if stats["multipliers"]:
        text += f"; filled {stats['multipliers']} multiplier value(s) from the feed"
    if latest is not None:
        expected, behind = staleness(game, latest, now)
        if behind:
            clock = f"{behind} day(s) behind the last expected draw {expected.isoformat()}"
        else:
            clock = f"current through the last expected draw {expected.isoformat()}"
        text += f", latest {latest.isoformat()} ({clock})"
    else:
        text += f"; no {cfg['label']} draws stored"
    if stats["bad"]:
        text += f"; skipped {stats['bad']} bad row(s)"
        if stats["examples"]:
            text += " e.g. " + "; ".join(stats["examples"])
    if stats["conflicts"]:
        text += f"; {stats['conflicts']} conflicting row(s) left as already stored"
    if stats["ignored"]:
        text += f"; ignored {stats['ignored']} draw(s) from older number matrices"
    return text


def _empty_stats():
    return {"feed": 0, "archive": 0, "official": 0, "bad": 0, "ignored": 0, "conflicts": 0,
            "multipliers": 0, "examples": [], "conflict_examples": []}


def refresh(data_dir, games=None, fetch=None, now=None, official=None):
    """Merge archives and the NY feed into the canonical files.

    `fetch(dataset) -> list[dict]` overrides the network call (tests pass a fake).
    When the feed is still missing the last expected draw, the official results
    page fills the gap (`official(game) -> list[draw]` overrides it; tests that pass
    `fetch` but not `official` stay offline). A date already stored is never
    overwritten, so the feed and the official page cannot fight over a draw.
    Returns a list of result dicts, one per game.
    """
    games = list(games or GAMES)
    results = []
    for game in games:
        stats = _empty_stats()
        store = {"game": game, "by_date": {}}
        for draw in _read_csv(draws_path(game, data_dir)):
            _consider(store, draw, "canonical", stats, count_new=False)
        if game == "megamillions":
            for draw in _read_csv(bonus25_path(data_dir)):
                _consider(store, draw, "canonical", stats, count_new=False)
        for draw in _archive_draws(game, data_dir):
            _consider(store, draw, "archive", stats, count_new=True)
        feed_error = None
        try:
            rows = _fetch_game(game) if fetch is None else fetch(GAMES[game]["dataset"])
        except Exception as exc:
            feed_error = f"{type(exc).__name__}: {exc}"
            rows = []
        for row in rows:
            try:
                parsed = (*parse_feed_row(game, row), feed_multiplier(row))
            except (KeyError, TypeError, ValueError):
                stats["bad"] += 1
                if len(stats["examples"]) < 5:
                    stats["examples"].append("unparseable feed row")
                continue
            _consider(store, parsed, "feed", stats, count_new=True)
        official_error = None
        latest = max(store["by_date"]) if store["by_date"] else None
        if latest is None or latest < last_expected_draw(game, now):
            grab = official if official is not None else (None if fetch is not None else fetch_official)
            if grab is not None:
                try:
                    for draw in grab(game):
                        _consider(store, draw, "official", stats, count_new=True)
                except Exception as exc:
                    official_error = f"{type(exc).__name__}: {exc}"
        _publish(game, data_dir, store["by_date"])
        latest = max(store["by_date"]) if store["by_date"] else None
        results.append({
            "game": game,
            "added": stats["feed"] + stats["archive"] + stats["official"],
            "added_feed": stats["feed"],
            "added_official": stats["official"],
            "official_error": official_error,
            "added_archive": stats["archive"],
            "bad": stats["bad"],
            "ignored": stats["ignored"],
            "conflicts": stats["conflicts"],
            "latest": latest,
            "failed": feed_error is not None,
            "examples": list(stats["examples"]),
            "conflict_examples": list(stats["conflict_examples"]),
            "message": _message(game, stats, latest, now, feed_error)
            + (f"; official results page failed ({official_error})" if official_error else ""),
        })
    return results


def _publish(game, data_dir, by_date):
    current, older = [], []
    for when in sorted(by_date):
        row = by_date[when]
        era = era_for(game, when)
        if era and era["current"]:
            current.append(row)
        elif era:
            older.append(row)
    _write_if_changed(draws_path(game, data_dir), current)
    if game == "megamillions":
        _write_if_changed(bonus25_path(data_dir), older)
        start = dt.date(2025, 1, 1)
        end = GAMES["megamillions"]["matrix_start"]
        _write_if_changed(old_format_2025_path(data_dir), [row for row in older if start <= row[0] < end])


def _fetch_game(game):
    cfg = GAMES[game]
    where = f"draw_date >= '{cfg['history_start'].isoformat()}T00:00:00'"
    return fetch_all(cfg["dataset"], where)


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "lotto-predictor/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_all(dataset, where=None, page_size=1000):
    rows, offset = [], 0
    while True:
        params = {"$order": "draw_date", "$limit": str(page_size), "$offset": str(offset)}
        if where:
            params["$where"] = where
        url = FEED.format(ds=dataset) + "?" + urllib.parse.urlencode(params)
        batch = fetch_json(url)
        if not isinstance(batch, list):
            raise RuntimeError(f"unexpected feed payload from {dataset}")
        rows.extend(batch)
        if len(batch) < page_size:
            return rows
        offset += page_size
        if offset > 50000:
            return rows


# ---------------------------------------------------------------- official fallback
# NY Open Data sometimes posts a draw many hours late. These official pages are only
# read when the feed is still missing the last expected draw.
VA_POWERBALL_URL = "https://www.valottery.com/api/v1/downloadall?gameId=20"


def parse_va_powerball(text, limit=10):
    """Virginia Lottery's plain-text Powerball history: `12/9/2026; 11,19,46,47,60; Powerball: 5`."""
    draws = []
    pattern = re.compile(
        r"^\s*(\d{1,2})/(\d{1,2})/(\d{4})\s*;\s*([\d,\s]+?)\s*;\s*Powerball:\s*(\d+)", re.M)
    for match in pattern.finditer(text or ""):
        month, day, year = (int(x) for x in match.group(1, 2, 3))
        whites = [int(x) for x in match.group(4).replace(" ", "").split(",") if x]
        if len(whites) != 5:
            continue
        draws.append((dt.date(year, month, day), sorted(whites), int(match.group(5)), None))
        if len(draws) >= limit:
            break
    if not draws:
        raise ValueError("valottery.com Powerball file had no draws")
    return draws


def parse_megamillions_latest(payload):
    """The latest draw from the Mega Millions draw service (same call as the jackpot)."""
    text = payload or ""
    if "<" in text[:80]:
        start, end = text.find("{"), text.rfind("}")
        text = text[start:end + 1] if 0 <= start < end else ""
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError("megamillions feed has no drawing") from exc
    drawing = data.get("Drawing") or data.get("drawing") if isinstance(data, dict) else None
    if not isinstance(drawing, dict):
        raise ValueError("megamillions feed has no drawing")
    when = dt.date.fromisoformat(str(_jackpot_field(drawing, "PlayDate"))[:10])
    whites = sorted(int(_jackpot_field(drawing, f"N{i}")) for i in range(1, 6))
    bonus = int(_jackpot_field(drawing, "MBall"))
    raw_mult = _jackpot_field(drawing, "Megaplier")
    try:
        mult = int(raw_mult) if raw_mult is not None else None
    except (TypeError, ValueError):
        mult = None
    return [(when, whites, bonus, mult if mult and mult > 0 else None)]


def fetch_official(game, get_text=None):
    """Recent draws from an official results page, as (date, whites, bonus, multiplier)."""
    get_text = get_text or _http_text
    if game == "powerball":
        return parse_va_powerball(get_text(VA_POWERBALL_URL))
    if game == "megamillions":
        return parse_megamillions_latest(get_text(MEGA_JACKPOT_URL))
    raise KeyError(game)


def update_data(game, data_dir, fetch=None, now=None):
    """Refresh one game. Returns (new_count, message), same shape as the old helper."""
    result = refresh(data_dir, games=[game], fetch=fetch, now=now)[0]
    return result["added"], result["message"]


def add_draws(game, data_dir, parsed, current_only=True):
    """Insert already-parsed draws. Existing dates are kept. Returns how many were added.

    `--ingest` passes current_only=True so a file cannot sneak a 1-25 Mega Ball
    into the current-matrix history.
    """
    stats = _empty_stats()
    store = {"game": game, "by_date": {}}
    for draw in _read_csv(draws_path(game, data_dir)):
        _consider(store, draw, "canonical", stats, count_new=False)
    if game == "megamillions":
        for draw in _read_csv(bonus25_path(data_dir)):
            _consider(store, draw, "canonical", stats, count_new=False)
    before = set(store["by_date"])
    for draw in parsed:
        if current_only:
            era = era_for(game, draw[0])
            if era is None or not era["current"]:
                continue
        _consider(store, draw, "feed", stats, count_new=True)
    added_dates = set(store["by_date"]) - before
    if not added_dates:
        return 0
    _publish(game, data_dir, store["by_date"])
    return len(added_dates)


def jackpot_path(data_dir):
    return os.path.join(data_dir, "jackpots.json")


# powerball.com often answers with brotli even when the client asked for gzip.
# The next-drawing fragment is the same card the homepage fills in by script.
POWERBALL_HOME_URL = "https://www.powerball.com/"
POWERBALL_NEXT_URL = "https://www.powerball.com/v1/gameapi/next-drawing?gamecode=powerball&language=en"
POWERBALL_JACKPOT_URLS = (POWERBALL_HOME_URL, POWERBALL_NEXT_URL)
MEGA_JACKPOT_URL = "https://www.megamillions.com/cmspages/utilservice.asmx/GetLatestDrawData"
_HTTP_HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip",
}


def _money_phrase(text):
    """Dollars from '$20 Million', '$8.4M', '$1.2 billion', or '$20,000,000'."""
    import re
    if not text:
        return None
    match = re.search(r"\$\s*([0-9]+(?:\.[0-9]+)?)\s*(billion|million|b|m)\b", text, re.I)
    if match:
        value = float(match.group(1))
        scale = 1_000_000_000 if match.group(2).lower().startswith("b") else 1_000_000
        return int(round(value * scale))
    match = re.search(r"\$\s*([0-9]{1,3}(?:,[0-9]{3})+|[0-9]{6,})", text)
    if match:
        return int(match.group(1).replace(",", ""))
    return None


def _labeled_amount(page, label):
    """First dollar amount that follows `label`, tags stripped, before the next heading."""
    import re
    for match in re.finditer(re.escape(label), page or "", re.I):
        window = page[match.end():match.end() + 900]
        window = re.split(
            r"Estimated Jackpot|Cash Value|Winning Numbers|Winners|Next Drawing",
            window, maxsplit=1, flags=re.I)[0]
        window = re.sub(r"<[^>]+>", " ", window)
        amount = _money_phrase(window)
        if amount:
            return amount
    return None


def parse_powerball_jackpot(page):
    """Advertised annuity and cash value from a Powerball homepage or next-drawing card."""
    import re
    card = page or ""
    scoped = re.search(r'id=["\']next-drawing["\'](.*)$', card, re.I | re.S)
    if scoped:
        card = scoped.group(1)
        end = re.search(r'id=["\']winners["\']', card, re.I)
        if end:
            card = card[:end.start()]
    annuity = _labeled_amount(card, "Estimated Jackpot")
    if annuity is None and card is not page:
        annuity = _labeled_amount(page, "Estimated Jackpot")
    if not annuity:
        raise ValueError("powerball page has no estimated jackpot")
    cash = _labeled_amount(card, "Cash Value")
    if cash is None and card is not page:
        cash = _labeled_amount(page, "Cash Value")
    return {"annuity": annuity, "cash": cash, "source": "powerball.com"}


def powerball_jackpot_from_pages(pages):
    """Use the first Powerball document that contains an estimated jackpot."""
    last = None
    for page in pages:
        try:
            return parse_powerball_jackpot(page)
        except ValueError as exc:
            last = exc
    if last:
        raise last
    raise ValueError("powerball page has no estimated jackpot")


def _jackpot_field(jackpot, *names):
    for name in names:
        if name in jackpot and jackpot[name] not in (None, ""):
            return jackpot[name]
    folded = {str(key).lower(): value for key, value in jackpot.items()}
    for name in names:
        value = folded.get(name.lower())
        if value not in (None, ""):
            return value
    return None


def parse_megamillions_jackpot(payload):
    """Next advertised annuity and cash value from the Mega Millions draw service."""
    text = payload or ""
    if "<" in text[:80]:
        start, end = text.find("{"), text.rfind("}")
        if start < 0 or end < start:
            raise ValueError("megamillions feed has no next prize pool")
        text = text[start:end + 1]
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError("megamillions feed has no next prize pool") from exc
    if not isinstance(data, dict):
        raise ValueError("megamillions feed has no next prize pool")
    jackpot = data.get("Jackpot") or data.get("jackpot") or {}
    if not isinstance(jackpot, dict):
        raise ValueError("megamillions feed has no next prize pool")
    annuity = _jackpot_field(jackpot, "NextPrizePool")
    cash = _jackpot_field(jackpot, "NextCashValue")
    if not annuity:
        raise ValueError("megamillions feed has no next prize pool")
    return {
        "annuity": int(round(float(annuity))),
        "cash": int(round(float(cash))) if cash else None,
        "source": "megamillions.com",
    }


def load_jackpots(data_dir):
    path = jackpot_path(data_dir)
    if not os.path.exists(path):
        return {"games": {}, "errors": []}
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    data.setdefault("games", {})
    data.setdefault("errors", [])
    return data


def _decompress_brotli(raw):
    try:
        import brotli
    except ImportError as exc:
        raise ValueError("brotli-compressed response could not be decoded") from exc
    try:
        return brotli.decompress(raw)
    except Exception as exc:
        raise ValueError("brotli-compressed response could not be decoded") from exc


def _decode_http_body(raw, encoding):
    """Turn a response body into text. Gzip is stdlib. Brotli needs the brotli package."""
    import gzip
    encoding = (encoding or "").lower().strip()
    if "gzip" in encoding or raw[:2] == b"\x1f\x8b":
        try:
            raw = gzip.decompress(raw)
        except Exception as exc:
            raise ValueError("gzip response could not be decoded") from exc
    elif encoding == "br" or encoding.startswith("br"):
        raw = _decompress_brotli(raw)
    text = raw.decode("utf-8", "replace")
    if text.count("\ufffd") > 40 and "<" not in text[:800] and "{" not in text[:800]:
        raise ValueError("response was not readable text")
    return text


def _http_text_once(url):
    headers = dict(_HTTP_HEADERS)
    if "gameapi" in url:
        headers["X-Requested-With"] = "XMLHttpRequest"
        headers["Referer"] = POWERBALL_HOME_URL
        headers["Accept"] = "text/html, */*"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = resp.read()
        encoding = resp.headers.get("Content-Encoding") or ""
    return _decode_http_body(raw, encoding)


def _http_text(url, attempts=4):
    """GET url as text. Retry when the CDN sends a body we cannot decode yet."""
    last = None
    for _ in range(attempts):
        try:
            return _http_text_once(url)
        except ValueError as exc:
            last = exc
    raise last


def fetch_powerball_jackpot(get_text=None):
    """Live Powerball annuity and cash. The homepage is tried first, then the next-drawing card."""
    get_text = get_text or _http_text
    errors = []
    for url in POWERBALL_JACKPOT_URLS:
        try:
            page = get_text(url)
        except Exception as exc:
            errors.append(f"{type(exc).__name__}: {exc}")
            continue
        try:
            return parse_powerball_jackpot(page)
        except ValueError as exc:
            errors.append(str(exc))
    if any("no estimated jackpot" in item for item in errors):
        raise ValueError("powerball page has no estimated jackpot")
    detail = "; ".join(errors) if errors else "no response"
    raise ValueError(f"powerball jackpot could not be loaded: {detail}")


def fetch_megamillions_jackpot(get_text=None):
    """Live Mega Millions next annuity and cash. A decode failure is retried; a bad payload is not."""
    get_text = get_text or _http_text
    last = None
    for _ in range(3):
        try:
            body = get_text(MEGA_JACKPOT_URL)
        except Exception as exc:
            last = exc
            continue
        return parse_megamillions_jackpot(body)
    raise last


def refresh_jackpots(data_dir, fetch=None):
    """Update data/jackpots.json. A game that fails to load keeps its previous figure."""
    current = load_jackpots(data_dir)
    games = dict(current.get("games") or {})
    errors = []

    def grab(game):
        if fetch:
            return fetch(game)
        if game == "powerball":
            return None
        return _http_text(MEGA_JACKPOT_URL)

    try:
        if fetch:
            games["powerball"] = parse_powerball_jackpot(grab("powerball"))
        else:
            games["powerball"] = fetch_powerball_jackpot()
    except Exception as exc:
        errors.append(f"powerball: {type(exc).__name__}: {exc}")
    try:
        if fetch:
            games["megamillions"] = parse_megamillions_jackpot(grab("megamillions"))
        else:
            games["megamillions"] = fetch_megamillions_jackpot()
    except Exception as exc:
        errors.append(f"megamillions: {type(exc).__name__}: {exc}")
    payload = {"games": games, "errors": errors}
    os.makedirs(data_dir, exist_ok=True)
    with open(jackpot_path(data_dir), "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)
        fh.write("\n")
    return payload


def logging_closed(target, now=None):
    """True at and after 10 PM ET on the target draw date (the repo's sales cutoff)."""
    now = _as_et(now)
    cutoff = dt.datetime(target.year, target.month, target.day, SALES_CUTOFF_HOUR_ET, 0)
    clock = now.replace(tzinfo=None) if getattr(now, "tzinfo", None) else now
    return clock >= cutoff
