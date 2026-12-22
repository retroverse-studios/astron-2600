"""Check the cartridge against tools/model.py and tools/wheel.py.

    python3 tests/test_game.py        (after make)

Drives the ROM in the kit's cycle-exact 6507. The cartridge's own look-up is
run for every day from 1900 to 2099. Then a set of dates is entered with the
joystick, all twelve signs and cusp days among them, and what is read off the
screen is compared: the date, the wheel dot for dot with the Sun at every
stop, the sign's name and its picture, and the colour. Then the ways back,
the ends of months, buttons at random, and the checks every kit cartridge
owes: every frame 262 lines, no stray read or write, the stack clear.
"""
import calendar, functools, os, random, sys
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from labtest import Lab, report                 # noqa: E402
from data import MED, MONTHS, columns, med               # noqa: E402
from font import G, uncells                     # noqa: E402
from model import DAYS, SIGNS, STOPS, sun       # noqa: E402
import wheel                                    # noqa: E402

GLYPH = {tuple(rows): ch for ch, rows in G.items()}
MEDIUM = {tuple(map(tuple, med(ch))): ch for ch in reversed(MED)}     # reversed: 0 and O are one shape, read as 0
ROM, SYM = (os.path.join(ROOT, "build", "astron." + e) for e in ("bin", "sym"))
HUE = [0x40, 0x30, 0x20, 0x10, 0xD0, 0xC0, 0xB0, 0xA0, 0x90, 0x70, 0x60, 0x50]
WHEEL, PLACES = wheel.wheel(), wheel.sun_places(STOPS)
LEFT = ("dh", "dm", "du", "dw", "dc", "ds_")


@functools.cache
def picture(stop=None, sign=None):
    g = [row[:] for row in WHEEL]
    if sign is not None:
        for y, row in enumerate(wheel.centre(SIGNS[sign])):
            for x, v in enumerate(row):
                g[23 + y][40 + x] |= v
    if stop is not None:
        wheel.stamp(g, wheel.SUN, *PLACES[stop])
    b = bytes(columns(g))
    return [b[c * 60:c * 60 + 60] for c in range(12)]


class Game(Lab):
    def frame(self, *a, **k):
        assert self.n < 6000, "a test has lost its way"
        super().frame(*a, **k)

    def grid(self):
        lit = self.picture()
        return [[(x, y) in lit for x in range(96)] for y in range(80)]

    def shows(self, want):
        """Is the wheel, rows 20 to 79, just this?"""
        ram = self.m.e3ram[0]
        return all(ram[c // 3 * 256 + c % 3 * 81:][:60] == b for c, b in enumerate(want))

    def top(self):
        g = self.grid()
        cell = [tuple("".join("#" if v else "." for v in g[r][c * 4:c * 4 + 4]) for r in range(5)) for c in range(24)]
        return uncells("".join(GLYPH.get(c, "?") for c in cell)).strip()

    def middle(self):
        g = self.grid()
        return "".join(MEDIUM.get(tuple(tuple(g[8 + r][c * 8:c * 8 + 8]) for r in range(10)), "?") for c in range(12))

    def settle(self):
        for _ in range(60):
            self.frame()
            if not any(self.z(v) for v in LEFT):
                return
        raise AssertionError("still drawing after 60 frames")

    def enter(self, y, m, d):
        for f, name, want, n in ((1, "mon", m, 12), (2, "yr", y - 1900, 200), (0, "eday", d, calendar.monthrange(y, m)[1]), (2, None, 0, 0)):
            while self.z("field") != f:
                self.press("R" if self.z("field") < f else "L")
            while name and self.z(name) != want:
                up, down = (want - self.z(name)) % n, (self.z(name) - want) % n
                stick = "U" if up <= down else "D"
                if min(up, down) > 12:                  # hold it, and let go in time
                    while min((want - self.z(name)) % n, (self.z(name) - want) % n) > 2:
                        self.frame(stick)
                    self.frames(2)
                else:
                    self.press(stick)


class Quick(Game):
    """A game that jumps over the picture: 80 rows of 152 cycles, whatever is
    drawn, which a Game runs in full. One frame in 25 is run in full here
    too, to see that the jump lands where the kernel does. The kit's waits for
    the timer are cut short by whole turns of their loop."""

    def __init__(self, *a):
        super().__init__(*a)
        self.jump()

    def jump(self):
        m, step, top, end = self.m, self.m.step, self.sym["AsS"] & 0xFFFF, self.sym["HiOff"] & 0xFFFF
        due = [None]
        fixed = m.rom[-2048:]
        waits = {0xF800 + i for i in range(2040) if fixed[i:i + 4] == b"\xAD\x84\x02\x30" and fixed[i + 5:i + 7] == b"\xD0\xF9"}
        assert len(waits) == 2, "the kit's two waits for the timer"

        def quick():
            if m.pc == top and due[0] is None:
                due[0] = m.clk + 80 * 152 + 2
                if self.n % 25:
                    m.clk, m.pc, m.a, m.y = due[0], end, 0, 0xFF
                    due[0] = None
            elif m.pc == end:
                assert m.clk == due[0] or due[0] is None, "the picture did not take 80 rows of 152 cycles"
                due[0] = None
            elif m.pc in waits:                 # lda INTIM, bmi, bne: 9 cycles a turn, and nothing else happens
                left = m._timer_expires_at() - m.clk
                if m.t_armed and left > 300:
                    m.clk += (left - 200) // 9 * 9
            step()
        m.step = quick


def shown(y, m, d):
    a = f"{d:2d} {MONTHS[m - 1]} {y} ".replace("O", "0")
    return a


def lookup():
    """The cartridge's Lookup, called for every day of 200 years."""
    g = Quick(ROM, SYM)
    g.frames(30)
    m, sym, wrong, n = g.m, g.sym, [], 0
    ram = lambda v: sym[v] & 0x7F
    m.write(0x3F, g.z("curslice"))
    back = sym["Return"]
    for y in range(1900, 2100):
        for mo in range(1, 13):
            for d in range(1, calendar.monthrange(y, mo)[1] + 1):
                m.ram[ram("yr")], m.ram[ram("mon")], m.ram[ram("eday")] = y - 1900, mo, d
                m.push(back - 1 >> 8)
                m.push(back - 1 & 0xFF)
                m.pc = sym["Lookup"]
                while m.pc & 0x1FFF != back & 0x1FFF:
                    m.step()
                n += 1
                got = m.ram[ram("sign")], bool(m.ram[ram("cusp")]), m.ram[ram("stop")]
                if got != sun(y, mo, d):
                    wrong.append((y, mo, d, got))
    return [(not wrong and n == 73049, f"the sign, the cusp and the place on the wheel for all {n} days {wrong[:3]}")]


def played(date):
    """One date with the joystick, from the start to the answer and back."""
    y, m, d = date
    sign, cusp, stop = sun(y, m, d)
    g, wrong = Quick(ROM, SYM), []

    def expect(what, ok):
        if not ok:
            wrong.append(f"{date} {what}")
    g.frames(30)
    expect("the first screen " + g.middle(), g.middle() == shown(1980, 1, 1) and g.shows(picture()))
    g.enter(y, m, d)
    g.settle()
    expect("the date reads " + g.middle(), g.middle() == shown(y, m, d))
    hurry = d % 2
    g.press(fire=True)
    seen, n = [], 0
    while g.z("state") == 1:
        if hurry and n == 60:
            g.press(fire=True)
        g.frame()
        n += 1
        at = g.z("at")
        if not g.z("ds_") and not g.z("dc") and at != 0xFF and at not in seen:
            seen.append(at)
            expect(f"the wheel with the Sun at {at}", g.shows(picture(at)))
    expect(f"the Sun took {n} frames", n < 160 if hurry else 200 < n < 460)
    if not hurry:
        expect(f"the Sun stopped at only {len(seen)} places", len(seen) == STOPS)

    def answer(s, words):
        got = g.top(), g.middle()
        expect(f"the answer reads {got}", got == (words, SIGNS[s].center(12).replace("O", "0")))
        expect("the answer's picture", g.shows(picture(stop, s)))
        expect("the answer's colour", all(g.z("zc", i) & 0xF0 == HUE[s] for i in range(20)))
    first = "A CUSP DAY! TWO SIGNS" if cusp else "THE SUN WAS IN"
    g.frames(40)
    answer(sign, first)
    g.frames(150)
    answer((sign - 1) % 12 if cusp else sign, "FIRE: ANOTHER DATE")
    g.frames(150)
    answer(sign, first)
    how = d % 3
    if how == 0:
        g.press(fire=True)
    elif how == 1:
        g.press(reset=True)
    else:
        g.press(select=True)
    g.settle()
    expect("back to the date", g.z("state") == 0 and g.middle() == shown(y, m, d) and g.shows(picture()))
    out = [(not wrong, f"{y}-{m:02d}-{d:02d} {'CUSP ' if cusp else ''}{SIGNS[sign]}: {n} frames to the answer {wrong[:4]}")]
    rest = []
    g.finish(rest)
    return out + [r for r in rest if not r[0]]


def odds():
    """The ends of months, the words that take turns, holding fire, and buttons at random."""
    out, g = [], Quick(ROM, SYM)
    g.frames(30)
    g.enter(1980, 1, 31)
    g.press("R")
    while g.z("field") != 1:
        g.press("L")
    g.press("U")
    g.settle()
    out.append((g.middle() == shown(1980, 2, 29), "31 January becomes 29 February in 1980"))
    g.enter(1900, 2, 28)
    g.settle()
    out.append((g.middle() == shown(1900, 2, 28), "and there is no 29 February in 1900"))
    words = set()
    for _ in range(700):
        g.frame()
        if not g.z("dh"):
            words.add(g.top())
    out.append((words == {"WHEN WERE YOU BORN?", "UP, DOWN  CHANGE IT", "LEFT, RIGHT  MOVE", "FIRE  GO ON"}, f"the top line takes turns {sorted(words)}"))
    g.press(fire=True)
    g.frames(30)
    for _ in range(70):
        g.frame(fire=True)
    g.frames(20)
    out.append((g.z("state") == 0, "holding fire while the Sun runs goes back to the date"))
    rnd = random.Random(7)
    for _ in range(700):
        k = rnd.random()
        for _ in range(rnd.choice((1, 2, 3, 9))):
            g.frame(rnd.choice(("", "U", "D", "L", "R")), k < .3, .3 < k < .32, .32 < k < .34)
    g.frames(20)
    if g.z("state"):
        g.press(reset=True)
    g.settle()
    out.append((g.shows(picture()), "after buttons at random, the date and a clean wheel"))
    g.finish(out)
    return out


CASES = [(1987, 7, 14), (1900, 1, 1), (2099, 12, 31), (1980, 2, 29), (2000, 8, 23)]
CASES += [(1950 + 9 * i, i + 1, DAYS[1950 + 9 * i][i] + k) for i, k in zip(range(12), (0, 1, -1, 5, 0, 7, -8, 0, 7, -2, 3, 0))]
CASES += [(1961 + i, (i + 3) % 12 + 1, 8) for i in set(range(12)) - {sun(*c)[0] for c in CASES}]        # every sign is played

if __name__ == "__main__":
    with ProcessPoolExecutor(int(os.environ.get("JOBS", 6))) as pool:
        a, b = pool.submit(lookup), pool.submit(odds)
        results = sum(pool.map(played, CASES), []) + b.result() + a.result()
    results.append(({sun(*c)[0] for c in CASES} == set(range(12)), "every sign was played"))
    report(results)
