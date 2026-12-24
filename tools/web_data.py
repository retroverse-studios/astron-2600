"""What the web page needs to give the cartridge's own report: site/report/data.js.

    python3 tools/web_data.py site/report/data.js
    python3 tools/web_data.py --cases 300           dates and what is right for them, for tests/test_report.mjs

The numbers, the words and the pictures are the cartridge's, from the same
files it is built from. site/report/sky.js does the sums. The cartridge has
only capitals; the page has small letters too, so the words are given both.
"""
import json, random, re, sys

import chart, pairs, readings, sky
from model import DAYS, FIRST, SIGNS

NAMES = {w: w.capitalize() for w in SIGNS + tuple(sky.BODIES) + ("I",)}


def small(text):
    """A capital at the start of each sentence, and for the names."""
    def word(m):
        w = m.group(0)
        return NAMES.get(w, w.lower())
    t = re.sub(r"[A-Z]+", word, text)
    return re.sub(r"(^|[.?!] )([a-z])", lambda m: m.group(1) + m.group(2).upper(), t)


def hexed(grid):
    return ["".join(f"{sum(8 >> i for i in range(4) if row[x + i]):x}" for x in range(0, len(row), 4)) for row in grid]


def moves(body):
    """The sign on 1 January 1900, and the days between its changes: below 0 for a step back."""
    out, at = [], 0
    for day, step in sky.EVENTS[body]:
        out.append((day - at) * step)
        at = day
    if body == "MOON":                          # a digit each, after the first
        assert all(0 < v < 10 for v in out)
        out = "".join(map(str, out))
    return [sky.SIGNS_AT[body], out]


def data():
    order = sky.BODIES
    return {
        "signs": SIGNS, "bodies": order,
        "sunDays": "".join(str(DAYS[y][m] - FIRST[m]) for y in range(1900, 2100) for m in range(12)), "first": FIRST,
        "moves": {b: moves(b) for b in order[1:]},
        "rows": sky.ROWS, "waves": sky.WAVES, "orbits": sky.ORBITS, "sine": sky.SINE, "atan": sky.ATAN,
        "across": chart.ACROSS, "base": hexed(chart.base()), "pics": chart.PICS,
        "intro": [[small(t) for t in v] for v in readings.INTRO],
        "own": [[[small(t) for t in v[b]] for b in readings.OWNERS] for v in readings.OWN],
        "shared": [[small(t) for t in v] for v in readings.SHARED],
        "relations": [[small(n), k] for n, _, k in pairs.RELATIONS], "totals": [small(n) for n, _ in pairs.TOTALS],
        "pairWords": [[[small(t) for t in b] for b in v] for v in pairs.WORDS],
        "totalWords": [[small(t) for t in v] for v in pairs.TOTAL_WORDS],
    }


def cases(n):
    import calendar
    rnd, out = random.Random(2600), []
    some = [(1900, 1, 1), (1900, 2, 28), (1900, 3, 1), (2099, 12, 31), (2000, 2, 29), (1987, 7, 14)]
    while len(some) < n:
        y, m = rnd.randrange(1900, 2100), rnd.randrange(1, 13)
        some.append((y, m, rnd.randrange(1, calendar.monthrange(y, m)[1] + 1)))
    for i, d in enumerate(some):
        s = chart.sky(*d)
        case = {"date": "%d%02d%02d" % d, "sky": s,
                "words": [[" ".join(readings.INTRO[v][b].split() + (readings.OWN[v][sky.BODIES[b]] if b < 5 else readings.SHARED[v])[s[b][0]].split())
                           for b in range(10)] for v in range(2)]}
        if i < 40:
            case["chart"] = hexed(chart.drawn([p for _, _, p in s])[0])
        other = chart.sky(*some[i - 1])
        mine, their = ([p for _, _, p in v][:5] for v in (other, s))
        case["with"] = "%d%02d%02d" % some[i - 1]
        case["pairs"] = [[pairs.page(k, v, mine, their)[1], (pairs.TOTAL_WORDS[v][pairs.total(mine, their)[1]] if k == 5 else
                          pairs.WORDS[v][k][pairs.relation(mine[k], their[k])])] for v in range(2) for k in range(6)]
        case["count"] = pairs.total(mine, their)[0]
        out.append(case)
    return out


if __name__ == "__main__":
    if sys.argv[1] == "--cases":
        print(json.dumps(cases(int(sys.argv[2]))))
    else:
        with open(sys.argv[1], "w") as f:
            f.write("// Made by tools/web_data.py from the cartridge's own tables and words. Do not edit.\nexport default {\n")
            f.write(",\n".join(f"{json.dumps(k)}: {json.dumps(v, separators=(',', ':'))}" for k, v in data().items()) + "\n};\n")
