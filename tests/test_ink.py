"""The colours of the small words, by the one rule of tools/ink.py. The same file is on every Fortune Machine.

    python3 tests/test_ink.py     (after make) about a minute

Random buttons, and then every line of small words that stands still is read off the screen, with the colour that the
display chip was sent for it. A line about the stick or fire is yellow. No other line at the top or bottom is, but the
chosen one of a list, and the rest of that list are grey.
"""
import os, random, sys
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "kit", "tools"), os.path.join(ROOT, "tools")]
from labtest import Lab, report             # noqa: E402
from font import G, uncells                 # noqa: E402
from ink import DOES, OTHER, TELLS, does    # noqa: E402

NAME = os.path.basename(ROOT).split("-")[0]
ROM, SYM = (os.path.join(ROOT, "build", f"{NAME}.{e}") for e in ("bin", "sym"))
KEY = {tuple(sum(8 >> i for i, ch in enumerate(r) if ch == "#") for r in rows): c for c, rows in G.items()}
TOP = 57                                    # the line of the screen where the picture's first row is: two lines to a row
LISTS = {
    "numeron": ["TELL MY FORTUNE", "TELL ME STRAIGHT", "NUMBERS IN MY NAME", "MATCH WITH A FRIEND", "SEE THE SUMS AGAIN", "SOMEONE ELSE'S TURN", "SEND TO MY PHONE",
                "TELL OUR FORTUNE", "ANOTHER FRIEND", "BACK TO ME", "WHAT DOES IT SAY?", "FIVE OLD SYSTEMS", "ANOTHER NAME", "GO BACK"],
    "astron": ["YOU AND A FRIEND", "ANOTHER DATE", "BACK TO YOUR SKY", "SEND TO MY PHONE", "YOUR FRIEND'S BIRTHDAY", "YOUR WHOLE SKY", "ANOTHER FRIEND", "BACK TO YOU TWO"],
    "arcanon": ["SEND TO MY PHONE", "SHUFFLE AGAIN"],
}.get(NAME, [])


def lines(g):
    """-> {row: words}: every line of small words in the picture"""
    ram, out, r = g.m.e3ram[0], {}, 0
    if not any(ram[:1024]):
        return out
    cols = [[ram[(n // 3) * 256 + (n % 3) * 81 + 79 - row] for n in range(12)] for row in range(80)]
    while r < 75:
        rows = cols[r:r + 5]
        if any(rows[0]) or any(rows[2]):
            cell = [KEY.get(tuple(b[c // 2] >> (0 if c % 2 else 4) & 15 for b in rows), "\0") for c in range(24)]
            text = uncells("".join(cell)).strip()
            if "\0" not in cell and len(text) > 2:
                out[r] = text
                r += 5
                continue
        r += 1
    return out


def inks(g):
    """-> {line of the screen: (the colour of the sprites as its first dots are sent, and the dots)} for one frame"""
    m, write, out, now = g.m, g.m.write, {}, [0]
    start = m.clk // 76

    def spy(addr, v):
        if not addr & 0x1080:
            if addr & 0x3F == 6:
                now[0] = v
            elif addr & 0x3F in (0x1B, 0x1C):
                out.setdefault(m.clk // 76 - start, (now[0], []))[1].append(v)
        write(addr, v)
    m.write = spy
    g.frame()
    del m.write
    return out


def play(seed):
    g, rng, seen, wrong = Lab(ROM, SYM), random.Random(seed * 7919 + 26), set(), []
    g.frames(130)
    while g.n < 3300:
        if rng.random() < .75 and g.n > 300:
            way = rng.choice(["fire"] * 6 + list("UDLRLR") + ["hold"])
            for _ in range(45 if way == "hold" else 3):
                g.frame(stick=way if len(way) == 1 else "", fire=len(way) > 1)
        g.frames(rng.choice((25, 40, 70)))
        now = lines(g)
        g.frames(8)
        if now != lines(g) or not now:
            continue
        ink = inks(g)
        if lines(g) != now:
            continue
        room, chosen = g.z("room"), []
        for r, text in now.items():
            strips = [g.m.e3ram[0][(n // 3) * 256 + (n % 3) * 81 + 77 - r] for n in range(12)]
            c, dots = ink.get(TOP + 2 * r + 4, (0, []))
            if not c or sorted(dots) not in (sorted(strips[::2]), sorted(strips[1::2])):
                continue                        # in the dark, or behind something else
            seen.add((room, text, c))
            if text in LISTS:
                chosen += [text] * (c >> 4 == 1)
                ok = c >> 4 == 1 or c == OTHER
            elif does(text):
                ok = c == DOES
            else:                               # white, or one of the reading's colours. A sign of ASTRON's may be yellow too
                ok = c != OTHER and (c >> 4 != 1 or NAME == "astron" and r not in (0, 74))
            if not ok:
                wrong.append((room, r, text, hex(c)))
        if len(chosen) > 1:
            wrong.append(("two chosen", chosen))
    out = []
    g.finish(out)
    return seen, wrong, out


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as pool:
        done = list(pool.map(play, range(6)))
    seen, wrong = set().union(*(d[0] for d in done)), sorted({str(w) for d in done for w in d[1]})
    if "-v" in sys.argv:
        print("\n".join(f"{room} ${c:02X} {t}" for room, t, c in sorted(seen)))
    say = [t for _, t, _ in seen if does(t)]
    report([(not wrong, f"{len({t for _, t, _ in seen})} lines of words, each in the colour of its kind" + "".join("\n        " + w for w in wrong[:20])),
            (len(set(say)) > 3 and any(c == TELLS for _, _, c in seen), f"{len(set(say))} of them about the stick and fire")] + [r for d in done for r in d[2]])
