"""Key-number wheels: spread a few strong numbers over the plan's lines in a set pattern.

When the plan plays several lines, choosing "key numbers" (the Consensus vote's top
numbers) and arranging them so that small groups of them always share a line turns
"close" into small wins more often than unrelated lines. It does not change the odds
of any one line, and it is not a promise of a prize.

What a wheel can guarantee depends on the number of lines (checked by search, see
tests/test_wheel.py):

  2 lines: no full guarantee. 6 keys, two lines sharing 4: 14 of the 15 pairs share a line.
  3 lines: 7 keys. If any 2 of the 7 are drawn, one line holds both.
  4 lines: 6 keys for "any 3 drawn -> one line holds all 3", or 8 keys for any 2.
  5+ lines: 7 keys for "any 3 drawn -> one line holds all 3".
"""
import itertools
import random

# (lines) -> (keys, t): t = how many drawn keys are guaranteed to sit together on one line.
# 2 lines: best effort (t=None).
TARGETS = {2: (6, None), 3: (7, 2), 4: (6, 3), 5: (7, 3)}


def _covers(lines, keys, t):
    need = set(itertools.combinations(sorted(keys), t))
    for line in lines:
        need -= set(itertools.combinations(sorted(line), t))
    return not need


def _search(keys, n_lines, t, seed=7, tries=3000):
    """Greedy covering search with random restarts; deterministic for a given seed."""
    keys = sorted(keys)
    need_all = set(itertools.combinations(keys, t))
    blocks = list(itertools.combinations(keys, 5))
    rng = random.Random(seed)
    for _ in range(tries):
        left, chosen = set(need_all), []
        for _ in range(n_lines):
            rng.shuffle(blocks)
            b = max(blocks, key=lambda blk: len(left & set(itertools.combinations(blk, t))))
            chosen.append(tuple(b))
            left -= set(itertools.combinations(b, t))
        if not left:
            return chosen
    return None


def wheel(ranked_whites, ranked_bonus, n_lines):
    """Lines for an n-line plan from numbers ranked best first.

    Returns {"lines": [(whites, bonus)], "keys": [...], "guarantee": text} or None for one line.
    """
    if n_lines < 2:
        return None
    n_lines = min(n_lines, 5)           # more lines than 5 would only repeat
    keys_n, t = TARGETS.get(n_lines, (7, 3))
    keys = sorted(ranked_whites[:keys_n])
    if n_lines == 2:
        a = keys[:4]
        lines = [tuple(sorted(a + [keys[4]])), tuple(sorted(a + [keys[5]]))]
        text = (f"Key numbers {', '.join(f'{k:02d}' for k in keys)}: two lines share four of them, "
                "so 14 of the 15 pairs of key numbers are on the same line. "
                "Two lines can't guarantee more than that.")
    else:
        lines = _search(keys, n_lines, t)
        if lines is None:        # fall back to pairs if the search ever fails
            t = 2
            lines = _search(keys, n_lines, t)
        if n_lines > len(lines or []):
            return None
        text = (f"Key numbers {', '.join(f'{k:02d}' for k in keys)}: if any {t} of them are drawn, "
                f"at least one of these {n_lines} lines holds all {t}.")
    bonuses = []
    for b in ranked_bonus:
        if b not in bonuses:
            bonuses.append(b)
        if len(bonuses) == n_lines:
            break
    while len(bonuses) < n_lines:
        bonuses.append(ranked_bonus[len(bonuses) % len(ranked_bonus)])
    return {"lines": [(list(line), bonuses[i]) for i, line in enumerate(lines)],
            "keys": keys, "guarantee": text, "t": t}


def wheel_names(n_lines):
    return [f"Key-number wheel {i + 1}/{n_lines}" for i in range(n_lines)]
