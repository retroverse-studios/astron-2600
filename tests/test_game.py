"""Check the cartridge against tools/model.py and tools/wheel.py.

    python3 tests/test_game.py [lookup] [dates] [pages] [title] [pairs] [odds] [sums]        (after make)

Drives the ROM in the kit's cycle-exact 6507. The cartridge's own look-up is
run for every day from 1900 to 2099. Then a set of dates is entered with the
joystick, all twelve signs and cusp days among them, and what is read off the
screen is compared: the date, the wheel dot for dot with the Sun at every
stop, the sign's name and its picture, and the colour. Then the whole chart,
as each of the ten bodies comes out, dot for dot, and as the stick goes round
them. All 240 pages are read off the screen, and some reached with the
joystick, from the chart and back. The chart's sums are run by themselves for more days, against
tools/sky.py, which tools/check_sky.py holds against the app. The title
is compared dot for dot as its signs go right round. Two people are
compared, from the menu to the wheel and all 78 pieces of their pages. Then the ways back,
the ends of months, buttons at random, and the checks every kit cartridge
owes: every frame 262 lines, no stray read or write, the stack clear.
"""
import calendar, datetime, functools, os, random, sys
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from labtest import Lab, report                 # noqa: E402
from data import CHART_WORDS, HELP_WORDS, MED, MENU, MENU_HELP, MONTHS, columns, med               # noqa: E402
from font import G, uncells                     # noqa: E402
from model import DAYS, SIGNS, STOPS, sun       # noqa: E402
import chart, pairs, qr, readings, sky, title, wheel                        # noqa: E402, E401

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
    def begin(self):
        """Past the title, to the date."""
        while self.z("room") != 3 or self.z("clearing") or self.z("tcols") or self.z("tput"):
            self.frame()
        self.press(fire=True)
        self.to_date()

    def to_date(self):
        for _ in range(200):
            self.frame()
            if self.z("room") == 0 and not self.z("clearing"):
                break
        else:
            raise AssertionError("the title does not go on to the date")
        self.settle()

    def frame(self, *a, **k):
        assert self.n < 9000, "a test has lost its way"
        super().frame(*a, **k)

    def grid(self):
        lit = self.picture()
        return [[(x, y) in lit for x in range(96)] for y in range(80)]

    def shows(self, want):
        """Is the wheel, rows 20 to 79, just this?"""
        ram = self.m.e3ram[0]
        return all(ram[c // 3 * 256 + c % 3 * 81:][:60] == b for c, b in enumerate(want))

    def top(self, row=0):
        """The small words whose top is at this row."""
        g = self.grid()[row:]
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


SKY = ("esign", "eflag", "estop")


def sums(dates):
    """ephem.inc by itself: every body on each date, and how long its longest piece takes."""
    g = Quick(ROM, SYM)
    g.begin()
    m, sym, wrong, longest = g.m, g.sym, [], 0
    ram = lambda v: sym[v] & 0x7F
    back = sym["Return"]
    need = sym["EPH_TICKS"] * 64

    def run():
        nonlocal longest
        for _ in range(60):
            if m.ram[ram("estep")] == 0xFF:
                return
            m.push(back - 1 >> 8)
            m.push(back - 1 & 0xFF)
            m.pc, t = sym["FarEph"], m.clk
            while m.pc & 0x1FFF != back & 0x1FFF:
                m.step()
            longest = max(longest, m.clk - t)
        raise AssertionError("the sums do not end")
    for y, mo, d in dates:
        m.ram[ram("yr")], m.ram[ram("mon")], m.ram[ram("eday")] = y - 1900, mo, d
        m.ram[ram("estep")] = sym["ES_DATE"]
        run()
        for i, b in enumerate(sky.BODIES[1:], 1):
            m.ram[ram("body")], m.ram[ram("estep")] = i, 0
            run()
            got = tuple(m.ram[ram(v)] for v in SKY)
            sign, step, stop = sky.body(b, y, mo, d)
            if got != (sign, {0: 0, 1: 0x10, -1: 0x30}[step], stop):
                wrong.append((y, mo, d, b, got, (sign, step, stop)))
    return wrong, longest, need


def days(n):
    """Dates to try the sums on: the ends of each block and of February, the Moon's odd days, and n at random."""
    out = {(y, m, d) for y in range(1900, 2100) for m, d in ((1, 1), (12, 31)) if y % 16 in (11, 12)} | {(1900, 2, 28), (1900, 3, 1), (2000, 2, 29), (2099, 12, 31)}
    start = datetime.date(1900, 1, 1)
    moon = [d for d, _ in sky.EVENTS["MOON"]]
    odd = [a + k for a, b in zip(moon, moon[1:]) if b - a == 1 for k in (-1, 0, 1, 2)]
    rnd = random.Random(12)
    for k in odd + [rnd.randrange(73049) for _ in range(n)]:
        t = start + datetime.timedelta(k)
        out.add((t.year, t.month, t.day))
    return sorted(out)


def lookup():
    """The cartridge's Lookup, called for every day of 200 years."""
    g = Quick(ROM, SYM)
    g.begin()
    m, sym, wrong, n = g.m, g.sym, [], 0
    ram = lambda v: sym[v] & 0x7F
    m.ram[ram("curslice")] = sym["SL_LOOK"]
    m.write(0x3F, sym["SL_LOOK"])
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


PAGES = [[[readings.page(v, b, s) for s in range(12)] for b in range(10)] for v in range(2)]


def same(got, want):
    """Is this what the screen says? O and 0 are one shape."""
    return got.replace("O", "0") == want.replace("O", "0")


def is_page(g, body, sign, voice, expect):
    """All of a page: its words, name, picture and colours."""
    for _ in range(40):
        if g.z("cstep") == g.sym["RS_END"]:
            break
        g.frame()
    g.frame()
    what = f"the page {sky.BODIES[body]} {SIGNS[sign]} {readings.VOICES[voice]}"
    lines = [g.top(20 + 6 * i) for i in range(6)]
    expect(f"{what} reads {lines}", all(map(same, lines, PAGES[voice][body][sign])))
    expect(f"{what} is headed {g.top()} {g.middle()}", same(g.top(), sky.BODIES[body] + " IN") and same(g.middle(), SIGNS[sign].center(12)))
    grid, pic = g.grid(), wheel.centre(SIGNS[sign])
    expect(f"{what}, its picture", all(grid[57 + y][x] == (40 <= x < 56 and pic[y][x - 40]) for y in range(14) for x in range(96)))
    expect(f"{what}, the rows between", not any(any(grid[y]) for y in (5, 6, 7, 18, 19, 56, 71, 72, 73, 79)))
    zc = [g.z("zc", i) for i in range(26)]
    lit = [i for i in range(12) if zc[i] & 0x0F]
    expect(f"{what}, its colours {zc}", lit == list(range(12)) and all(z & 0xF0 == HUE[sign] for z in zc[4:17]) and not any(z & 0xF0 for z in zc[:4]))


def pages(voice):
    """Every page in one voice, by asking the cartridge for each. And how long its longest line takes to unpack."""
    g, wrong = Quick(ROM, SYM), []

    def expect(what, ok):
        if not ok:
            wrong.append(what)
    g.begin()
    g.enter(1987, 7, 14)
    g.press(fire=True)
    g.press(fire=True)
    while g.z("state") != 2:
        g.frame()
    g.press(fire=True)
    g.press(fire=True)
    while g.z("cstep") != g.sym["CS_DONE"]:
        g.frame()
    g.press("R")
    g.press(fire=True)
    g.frames(12)
    expect("in the reader", g.z("room") == 2)
    m, sym, step, longest, at = g.m, g.sym, g.m.step, [0], []

    def timed():
        if m.pc == sym["Unpack"] and g.z("curslice") == sym["SL_READ"]:
            at[:] = [m.clk, m.sp]
        step()
        if at and (m.sp - at[1]) & 0xFF == 2:
            longest[0] = max(longest[0], m.clk - at.pop(0))
            at.clear()
    m.step = timed
    if voice:
        g.press("D")
    poke = lambda v, x, i=0: m.ram.__setitem__((sym[v] & 0x7F) + i, x)
    for b in range(10):
        for s in range(12):
            poke("sgn", s, b)
            poke("csel", (b - 1) % 10)
            g.press("R")
            g.n = 100
            is_page(g, b, s, voice, expect)
    need = sym["UNP_TICKS"] * 64
    out = [(not wrong, f"all 120 pages in the {readings.VOICES[voice]} voice {wrong[:3]}"),
           (0 < longest[0] <= need, f"their longest line takes {longest[0]} cycles to unpack, and asks for {need}")]
    rest = []
    g.finish(rest)
    return out + [r for r in rest if not r[0]]


def read(g, places, stops, at, expect):
    """From the chart to the page about body `at`, round a few pages, and back."""
    def signs(b):
        sign, step, _ = places[b]
        return (sign, (sign + step) % 12) if step else (sign,)
    turn, voice = 0 if g.z("csel") == 0xFF else g.z("cturn"), g.z("cusp") >> 6 & 1
    g.press(fire=True)
    g.frames(12)
    expect("in the reader", g.z("room") == 2)
    is_page(g, at, signs(at)[turn], voice, expect)
    for i, want in enumerate((HELP_WORDS[4] if voice else HELP_WORDS[0], *HELP_WORDS[1:4])):
        expect(f"the help {i} reads {g.top(74)}", same(g.top(74), want))
        g.frames(153)
    for stick in "DDDDUURDRUL":
        n = len(signs(at))
        if stick in "RL":
            at, turn = (at + (1 if stick == "R" else -1)) % 10, 0
        else:
            k = (turn * 2 + voice + (1 if stick == "D" else -1)) % (2 * n)
            turn, voice = k >> 1, k & 1
        g.press(stick)
        is_page(g, at, signs(at)[turn], voice, expect)
    g.press(fire=True)
    n = 0
    while g.z("room") != 1 or g.z("cstep") != g.sym["CS_DONE"] or g.z("cl") or g.z("csel") != at:
        g.frame()
        n += 1
        assert n < 200, f"{g.z('room')} {g.z('cstep')} {g.z('csel')} {at} the chart does not come back"
    expect(f"back on the chart in {n} frames", n < 45)
    while g.z("cw") % 32 >= 18:
        g.frame()
    g.frames(2)
    expect(f"the chart again, {sky.BODIES[at]} chosen", g.grid()[6:] == chart.drawn(stops, at)[0])
    expect(f"and its line, {g.top()}", same(g.top(), f"{sky.BODIES[at]} IN {SIGNS[places[at][0]]}"))
    return at


def whole(g, date, expect):
    """The whole chart: each body as it comes out, and then round them with the stick."""
    places = chart.sky(*date)
    stops = [s for _, _, s in places]
    g.frames(12)
    expect("in the chart", g.z("room") == 1)
    out = -1

    def line(b, then=False):
        sign, step, _ = places[b]
        words, s = ("THEN", (sign + step) % 12) if then else (sky.BODIES[b], sign)
        return f"{words} IN {SIGNS[s]}", s

    def is_up(b, then=False):
        words, s = line(b, then)
        expect(f"the line reads {g.top()!r}, not {words}", same(g.top(), words))
        expect(f"the colour for {words}", all(g.z("zc", i) & 0xF0 == HUE[s] for i in range(26) if i != 20))
    if date[2] % 4 == 0:
        g.press(fire=True)                      # hurry
    for n in range(1500):
        if g.z("cstep") == g.sym["CS_DONE"]:
            break
        g.frame()
        if g.z("cstep") == g.sym["CS_WAIT"] and not g.z("cl") and g.z("body") != out:
            out = g.z("body")
            g.frame()
            if g.z("cstep") != g.sym["CS_DONE"]:               # hurried, the last one's line is gone at once
                is_up(out)
            grid, _ = chart.drawn(stops[:out + 1])
            expect(f"the chart with {out + 1} on it", g.grid()[6:] == grid)
    expect(f"only {out + 1} bodies came out", out == 9)
    g.frames(6)
    expect(f"the chart's words, {g.top()}", g.top() == "YOUR SKY THAT DAY")
    g.frames(150)
    expect(f"the chart's words, {g.top()}", g.top() == "STICK: LOOK ROUND IT")
    g.frames(150)
    expect(f"the chart's words, {g.top()}", g.top() == "FIRE: READ ABOUT IT")
    g.frames(150)
    expect(f"the chart's words, {g.top()}", g.top() == CHART_WORDS[3])
    at = None
    if date[1] % 3 == 0:                        # with none chosen, the Sun's page
        at = read(g, places, stops, 0, expect)
    for k in range(13 if date in CASES[:4] else 3):         # all the way round, and back, on a few
        stick = "RRDRDRRRRRRLU"[k]
        at = (0 if at is None else (at + 1) % 10) if stick in "RD" else (at - 1) % 10
        g.press(stick)
        g.frames(8)
        is_up(at)
        seen = []
        for off in (False, True, False):
            while (g.z("cw") % 32 >= 20) != off:
                g.frame()
            g.frames(3)
            seen.append(g.grid()[6:] == chart.drawn(stops, at, off)[0])
        expect(f"{sky.BODIES[at]} chosen, blinking: {seen}", all(seen))
        g.frames(150 - g.z("cw") + 8)
        is_up(at, places[at][1] != 0)
        if places[at][1]:
            if date[1] % 2:                     # to the page from the second sign
                at = read(g, places, stops, at, expect)
                continue
            g.frames(150)
            is_up(at)
    read(g, places, stops, at, expect)
    if date[2] % 2:                             # and leave from the page
        g.press(fire=True)
        g.frames(12)


def hold(g):
    """Fire for a second, which opens the menu."""
    for _ in range(66):
        g.frame(fire=True)
    for _ in range(40):
        g.frame()
        if g.z("room") == 4 and not g.z("clearing") and g.z("mstep") == g.sym["MS_END"]:
            break
    else:
        raise AssertionError("no menu")
    g.frames(2)


def menu(g):
    """The menu's lines, and its help."""
    assert same(g.middle(), "WHAT NEXT".center(12)), g.middle()
    return [t for t in (g.top(r) for r in (29, 38, 47, 56)) if t] + [g.top(74)]


def choose(g, which, action):
    at = [a for _, a in MENU[which]].index(action)
    assert g.z("mlist") == which
    for _ in range(at):
        g.press("D")
    assert g.z("msel") == at and [g.z("zc", z) for z in (3, 6, 9, 12)] == [0x1C if i == at else 0x08 for i in range(4)]
    g.press(fire=True)
    g.frames(12)


SAID = []                                       # what each code said after the #


def is_code(g, dates, expect, back=True):
    """The code for a phone, from the menu: every square of it. Then the menu again."""
    n = qr.SIZES[qr.VERSION][0]
    for _ in range(60):
        if g.z("room") == 7 and not g.z("clearing") and g.z("qready") and g.z("qstep") == g.sym["QS_DONE"]:
            break
        g.frame()
    plain, drawn, ok = "".join(f"{y}{m:02d}{d:02d}" for y, m, d in dates), bytes(g.m.e3ram[g.sym["RAM_QR"]][:6 * n]), False
    try:
        text = qr.read(drawn)                   # what it says, and then the dates out of that
        ok = qr.unpack(text) == plain and plain[:8] not in text and drawn == bytes(qr.picture(qr.VERSION, qr.astron(text)))
        SAID.append(text)
    except (AssertionError, IndexError, ValueError):
        pass
    expect(f"the code for {dates}", ok)
    g.frames(3)
    if back:
        g.press(fire=True)
        g.frames(12)
        expect("the menu after the code", g.z("room") == 4 and same(g.middle(), "WHAT NEXT".center(12)))


def timed(g, names):
    """The longest each of these routines takes, in cycles, from now on."""
    m, step, at, took, now = g.m, g.m.step, {g.sym[n] & 0xFFFF: n for n in names}, dict.fromkeys(names, 0), []

    def timing():
        if not now and m.pc in at and g.z("room") == 7:
            now.extend((at[m.pc], m.clk, m.sp))
        step()
        if now and m.sp > now[2]:
            took[now[0]] = max(took[now[0]], m.clk - now[1])
            now.clear()
    m.step = timing
    return took


def codes(seed):
    """Any dates at all, put in the cartridge's hands, and every way out of the code."""
    g, wrong, rnd = Quick(ROM, SYM), [], random.Random(seed)
    SAID.clear()

    def expect(what, ok):
        if not ok:
            wrong.append(what)

    def poke(name, *vals):
        for i, v in enumerate(vals):
            g.m.ram[(g.sym[name] & 0x7F) + i] = v
    g.begin()
    to_chart(g, (1987, 7, 14))
    hold(g)
    took = timed(g, ("QrCopy", "QrDigits", "QrBits", "QrByte"))
    keep, some = g.m.e3ram[g.sym["RAM_KEEP"]], [(1900, 1, 1), (2099, 12, 31), (1999, 12, 31), (2000, 1, 1)] if not seed else []
    while len(some) < 40:
        y, m = rnd.randrange(1900, 2100), rnd.randrange(1, 13)
        some.append((y, m, rnd.randrange(1, calendar.monthrange(y, m)[1] + 1)))
    for i, (y, m, d) in enumerate(some):
        g.n = 100
        two = i % 2 and some[i - 1]
        keep[g.sym["K_FRIEND"]] = 2 if two else 0
        poke("mon", m)
        poke("yr", y - 1900)
        poke("eday", d)
        if two:
            keep[g.sym["K_DATE"]:g.sym["K_DATE"] + 4] = bytes((two[2], two[1], two[0] - 1900, two[2]))
        poke("nextroom", 4)                     # the menu afresh, with its list
        g.frames(16)
        kept = [g.z("day", k) for k in range(g.sym["ROOM1_END"] - g.sym["day"])]
        choose(g, 2 if two else 0, 5)
        if i % 5 == 4:                          # out again before it is finished
            g.frame(fire=True)
            g.frames(14)
            expect("the menu, in a hurry", g.z("room") == 4)
            choose(g, 2 if two else 0, 5)
        is_code(g, ([two] if two else []) + [(y, m, d)], expect)
        same_ = [k for k, v in enumerate(kept) if g.z("day", k) != v and g.sym["day"] + k not in
                 [g.sym[s] + j for s, n in (("sfx", 2), ("sfxt", 2), ("msel", 1), ("mstep", 1), ("mlist", 1)) for j in range(n)]]
        expect(f"the variables as they were {same_}", not same_)
    how = ("select", "reset", "idle")[seed % 3]
    choose(g, g.z("mlist"), 5)
    is_code(g, ([two] if two else []) + [(y, m, d)], expect, back=False)
    if how == "idle":
        poke("idle", g.sym["IDLE_TURNS"] - 1)
        g.frames(270)
        expect("the title, when left alone", g.z("room") == 3)
    else:
        g.press(**{how: True})
        g.frames(12)
        expect(f"{how} goes to the date", g.z("room") == 0 and keep[g.sym["K_FRIEND"]] == 0)
    keys = len({t[:3] for t in SAID})
    out = [(not wrong, f"the code for a phone, {len(some)} times, and out by {how} {wrong[:3]}"), (keys * 10 >= len(SAID) * 8, f"{len(SAID)} codes were scrambled {keys} ways")]
    needs = [g.rom[g.sym["SL_QR"] * 2048 + (g.sym["QrNeed"] & 0x7FF) + i] for i in range(1, 5)]
    out += [(took[k] <= (n - 1) * 64, f"{k} takes {took[k]} cycles at most, and asks for {n * 64}") for k, n in zip(took, needs)]
    rest = []
    g.finish(rest)
    return out + [r for r in rest if not r[0]]


def standard():
    """tools/qr.py against another maker of QR codes, if this computer has it."""
    try:
        import qrcode
        from qrcode.util import MODE_8BIT_BYTE, MODE_ALPHA_NUM, MODE_NUMBER, QRData
    except ImportError:
        return [(True, "the codes were not compared with the qrcode library's: it is not here")]
    ok, rnd = True, random.Random(1)
    for i in range(60):
        dates = "".join(f"{rnd.randrange(1900, 2100)}{rnd.randrange(1, 13):02d}{rnd.randrange(1, 29):02d}" for _ in range(1 + i % 2))
        text = qr.message(dates, [rnd.randrange(256) for _ in range(3)])
        q = qrcode.QRCode(qr.VERSION, qrcode.constants.ERROR_CORRECT_M, border=0, mask_pattern=qr.MASK)
        for part, mode in ((qr.SITE, MODE_ALPHA_NUM), ("#", MODE_8BIT_BYTE), (text, MODE_NUMBER)):
            q.add_data(QRData(part.encode(), mode))
        q.make(fit=False)
        ok &= [[bool(v) for v in r] for r in q.get_matrix()] == qr.astron(text) and qr.unpack(text) == dates
    return [(ok, "60 codes from tools/qr.py are the qrcode library's, square for square")]


def played(date):
    """One date with the joystick, from the start to the answer and back."""
    y, m, d = date
    sign, cusp, stop = sun(y, m, d)
    g, wrong = Quick(ROM, SYM), []

    def expect(what, ok):
        if not ok:
            wrong.append(f"{date} {what}")
    g.begin()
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
    answer((sign - 1) % 12 if cusp else sign, "FIRE: YOUR WHOLE SKY")
    g.frames(150)
    answer(sign, first)
    g.press(fire=True)
    whole(g, date, expect)
    how = d % 3
    if how == 0:
        hold(g)
        expect(f"the menu {menu(g)}", menu(g) == [w for w, _ in MENU[0]] + [MENU_HELP])
        choose(g, 0, 5)
        is_code(g, [date], expect)
        if m % 2:                                  # back to the chart as it was, and here again
            choose(g, 0, 2)
            while g.z("cstep") != g.sym["CS_DONE"] or g.z("cl"):
                g.frame()
            g.frames(4)
            at, places = g.z("csel"), chart.sky(*date)
            while g.z("cw") % 32 >= 18:
                g.frame()
            g.frames(2)
            expect("the chart again after the menu", at < 10 and g.grid()[6:] == chart.drawn([s for _, _, s in places], at)[0])
            hold(g)
        choose(g, 0, 1)
    elif how == 1:
        g.press(reset=True)
    else:
        g.press(select=True)
    g.frames(12)
    g.settle()
    expect("back to the date", g.z("room") == 0 and g.z("state") == 0 and g.middle() == shown(y, m, d) and g.shows(picture()) and not any(v for row in g.grid()[18:20] for v in row[88:]))
    out = [(not wrong, f"{y}-{m:02d}-{d:02d} {'CUSP ' if cusp else ''}{SIGNS[sign]}: {n} frames to the answer {wrong[:4]}")]
    rest = []
    g.finish(rest)
    return out + [r for r in rest if not r[0]]


def to_answer(g, date):
    g.enter(*date)
    g.press(fire=True)
    g.press(fire=True)
    while g.z("state") != 2:
        g.frame()


def to_chart(g, date):
    to_answer(g, date)
    g.press(fire=True)
    g.press(fire=True)
    while g.z("cstep") != g.sym["CS_DONE"]:
        g.frame()
    g.frames(40)                                # a press in the first half second is not heard


def still(g):
    """Until the view wanted is drawn, with its words."""
    for _ in range(200):
        if g.z("wstep") == 2 and not g.z("vph") and g.z("von") == g.z("vwant") and not g.z("wline"):
            g.frame()
            return
        g.frame()
    raise AssertionError("the view is never drawn")


def is_view(g, view, mine, their, turn, expect):
    what = f"view {view} of {mine} {their}, line {turn}"
    expect(what + ", the wheel", g.grid()[6:] == pairs.drawn(view, mine, their))
    if view == 5:
        want = pairs.WEB_WORDS[turn]
    else:
        name, hue, _ = pairs.RELATIONS[pairs.relation(mine[view], their[view])]
        want = (f"{pairs.NAMES[view]}: {name}", f"YOURS IN {SIGNS[mine[view] // 6]}", f"THEIRS IN {SIGNS[their[view] // 6]}")[turn]
        expect(what + ", its colour", all(g.z("zc", i) & 0xF0 == hue for i in range(26) if i != 20))
    expect(what + f", its words {g.top()}", same(g.top(), want))


def is_pair_page(g, view, voice, mine, their, expect):
    for _ in range(60):
        if g.z("room") == 6 and not g.z("clearing") and g.z("pstep") == g.sym["PS_END"]:
            break
        g.frame()
    g.frame()
    top, name, want, hue, signs = pairs.page(view, voice, mine, their)
    what = f"the page {view} {voice} {name} {mine} {their}"
    lines = [g.top(20 + 6 * i) for i in range(6)]
    expect(f"{what} reads {lines}", all(map(same, lines, want)))
    expect(f"{what} is headed {g.top()} {g.middle()}", same(g.top(), top) and same(g.middle(), name.center(12)))
    grid, blank = g.grid(), [[False] * 16] * 14
    left, right = [wheel.centre(SIGNS[s]) for s in signs] if signs else (blank, blank)
    expect(f"{what}, its pictures", all(grid[57 + y] == [False] * 24 + left[y] + [False] * 16 + right[y] + [False] * 24 for y in range(14)))
    zc = [g.z("zc", i) for i in range(26)]
    expect(f"{what}, its colours {zc}", all(z & 0x0F for z in zc[:12]) and all(z & 0xF0 == hue for z in zc[4:17]) and not any(z & 0xF0 for z in zc[:4]))


def friends(one, two, how):
    """Two dates with the joystick: the menu, the friend's date, the views, some pages, and one way out."""
    g, wrong = Quick(ROM, SYM), []

    def expect(what, ok):
        if not ok:
            wrong.append(what)
    mine, their = ([s for _, _, s in chart.sky(*d)][:5] for d in (one, two))
    g.begin()
    to_chart(g, one)
    if how % 2:                                 # from a page, in the dry voice
        g.press("R")
        g.frames(5)
        g.press(fire=True)
        g.frames(20)
        g.press("D")
        g.frames(20)
    voice = how % 2
    hold(g)
    choose(g, 0, 0)
    g.settle()
    expect(f"the friend's date is asked for {g.top()}", g.z("room") == 0 and same(g.top(), "YOUR FRIEND'S BIRTHDAY?"))
    g.press(select=True)                        # thought better of it, and then thought again
    g.frames(30)
    expect(f"the menu {menu(g)}", menu(g) == [w for w, _ in MENU[1]] + [MENU_HELP])
    if how == 2:
        choose(g, 1, 3)
        while g.z("cstep") != g.sym["CS_DONE"]:
            g.frame()
        g.frames(40)
        expect("the first person's sky again", g.z("room") == 1 and g.grid()[6:] == chart.drawn([s for _, _, s in chart.sky(*one)])[0])
        hold(g)
        choose(g, 0, 0)
    else:
        choose(g, 1, 0)
    g.settle()
    to_answer(g, two)
    g.frames(200)
    expect(f"the answer says {g.top()}", same(g.top(), "FIRE: YOU TWO TOGETHER"))
    g.n = 100
    g.press(fire=True)
    for v in range(6):                          # they come by themselves, or hurried
        while g.z("von") != v or g.z("room") != 5:
            g.frame()
        still(g)
        expect(f"the places {mine} {their}", [g.z("mine", i) for i in range(5)] == mine and [g.z("their", i) for i in range(5)] == their)
        is_view(g, v, mine, their, 0, expect)
        if how % 2 and v < 5:
            g.press(fire=True)
    at = 5
    for stick in "RRDLURR":
        at = (at + (1 if stick in "RD" else -1)) % 6
        g.press(stick)
        still(g)
        is_view(g, at, mine, their, 0, expect)
    for turn in (*range(1, 3 if at < 5 else 4), 0):
        g.frames(152 - g.z("wtime"))
        is_view(g, at, mine, their, turn, expect)
        g.frames(2)
    g.press(fire=True)
    is_pair_page(g, at, voice, mine, their, expect)
    for i, want in enumerate((pairs.PAGE_HELP[4] if voice else pairs.PAGE_HELP[0], *pairs.PAGE_HELP[1:4])):
        expect(f"the help {i} reads {g.top(74)}", same(g.top(74), want))
        g.frames(153)
    for stick in "RDRULLLR":
        if stick in "UD":
            voice ^= 1
        else:
            at = (at + (1 if stick == "R" else -1)) % 6
        g.press(stick)
        is_pair_page(g, at, voice, mine, their, expect)
    g.press(fire=True)
    still(g)
    expect("back on the wheel", g.z("room") == 5)
    is_view(g, at, mine, their, 0, expect)
    g.n = 100
    hold(g)
    expect(f"the menu {menu(g)}", menu(g) == [w for w, _ in MENU[2]] + [MENU_HELP])
    choose(g, 2, 5)
    is_code(g, [one, two], expect)
    choose(g, 2, 4)                             # back to the two, and to the menu from a page
    still(g)
    is_view(g, at, mine, their, 0, expect)
    g.press(fire=True)
    is_pair_page(g, at, voice, mine, their, expect)
    if how in (0, 3):                           # someone else
        hold(g)
        choose(g, 2, 0)
        g.settle()
        to_answer(g, one)
        g.press(fire=True)
        for _ in range(12):
            g.frames(40)
            g.press(fire=True)
            if g.z("wseen"):
                break
        while g.z("vwant") != 0:
            g.press("R")
        still(g)
        is_view(g, 0, mine, mine, 0, expect)    # yourself: every pair is in one place
    elif how == 1:
        hold(g)
        choose(g, 2, 3)
        while g.z("cstep") != g.sym["CS_DONE"]:
            g.frame()
        g.frames(12)
        expect("the first person's whole sky", g.z("room") == 1 and g.grid()[6:] == chart.drawn([s for _, _, s in chart.sky(*one)])[0])
        g.press("R")
        g.press(fire=True)
        g.frames(20)
        is_page(g, 0, chart.sky(*one)[0][0], voice, expect)
        expect("and it is still their date", (g.z("eday"), g.z("mon"), g.z("yr")) == (one[2], one[1], one[0] - 1900))
    if how == 2:
        hold(g)
        choose(g, 2, 3)
        while g.z("cstep") != g.sym["CS_DONE"]:
            g.frame()
        g.frames(60)
        hold(g)
        choose(g, 0, 1)
    else:
        g.press(**{"reset" if how else "select": True})
        g.frames(12)
    g.settle()
    expect(f"another date, for one person {g.top()}", g.z("room") == 0 and g.z("state") == 0 and same(g.top(), "WHEN WERE YOU BORN?") and g.shows(picture()))
    out = [(not wrong, f"{one} and {two}: views, pages and back {wrong[:3]}")]
    rest = []
    g.finish(rest)
    return out + [r for r in rest if not r[0]]


def any_two(seed):
    """Any places at all, put in the cartridge's hands: every piece of the pages, and the wheel for each."""
    g, wrong, rnd, seen = Quick(ROM, SYM), [], random.Random(seed), set()

    def expect(what, ok):
        if not ok:
            wrong.append(what)
    g.begin()
    to_chart(g, (1987, 7, 14))
    hold(g)
    choose(g, 0, 0)
    g.settle()
    to_answer(g, (1962, 2, 4))
    g.press(fire=True)
    while not g.z("wseen") or g.z("room") != 5:
        g.press(fire=True)
    still(g)
    voice, longest = 0, {}
    m, sym, step, on = g.m, g.sym, g.m.step, {}
    ask = {"TwView": "TWVIEW_TICKS", "TwHalf": "TWHALF_TICKS", "PgLine": "UNP_TICKS", "PgPic": "PIC_TICKS", "PgName": "NAME_TICKS", "PgHelpUnit": "LINE_TICKS"}
    where = {(5 if n[0] == "T" else 6, sym[n]): n for n in ask}

    def timed():
        n = where.get((g.z("room"), m.pc))
        if n:
            on[n] = m.clk, m.sp
        step()
        for n, (clk, sp) in list(on.items()):
            if (m.sp - sp) & 0xFF == 2:
                longest[n] = max(longest.get(n, 0), m.clk - clk)
                del on[n]
    m.step = timed
    for n in range(42):
        view, rel = n % 6, (n // 6 + seed) % 7
        mine, their = [rnd.randrange(72) for _ in range(5)], [rnd.randrange(72) for _ in range(5)]
        if view < 5:
            sign = (mine[view] // 6 + rnd.choice((rel, -rel))) % 12
            their[view] = sign * 6 + rnd.randrange(6)
        g.n = 100
        g.press(fire=True)
        while g.z("room") != 6 or g.z("clearing"):
            g.frame()
        for i in range(5):
            m.ram[(sym["mine"] & 0x7F) + i], m.ram[(sym["their"] & 0x7F) + i] = mine[i], their[i]
        m.ram[sym["csel"] & 0x7F] = (view - 1) % 6
        g.press("R")
        for _ in range(2):
            is_pair_page(g, view, voice, mine, their, expect)
            seen.add((voice, view, pairs.page(view, 0, mine, their)[1]))
            g.press("U")
            voice ^= 1
        is_pair_page(g, view, voice, mine, their, expect)
        g.press(fire=True)
        while g.z("room") != 5 or g.z("clearing"):
            g.frame()
        still(g)
        is_view(g, view, mine, their, 0, expect)
        g.press("R")
        still(g)
        is_view(g, (view + 1) % 6, mine, their, 0, expect)
    out = [(not wrong, f"any two people, {seed} {wrong[:3]}")]
    for n, t in longest.items():
        out.append((t <= sym[ask[n]] * 64, f"{n} takes {t} cycles at most, and asks for {sym[ask[n]] * 64}"))
    rest = []
    g.finish(rest)
    return out + [r for r in rest if not r[0]], seen


def opening():
    """The title: up out of the dark, every sign right round, the stars, the words, and on to the date and back."""
    g, wrong, seen, said, out = Quick(ROM, SYM), [], set(), set(), []

    def expect(what, ok):
        if not ok:
            wrong.append(what)

    def lit():
        return [g.z("zc", 20 + i) for i in range(5)] + [g.z("zc", i) for i in range(20)]
    full, n = title.NAME_HUE + title.SKY_HUE, 0
    while g.z("room") != 3 or g.z("clearing") or g.z("tcols") or g.z("tput"):
        expect("the title is dark until it is drawn", not any(lit()))
        g.frame()
        n += 1
        assert n < 100, "the title is not drawn"
    while g.z("iris") < 20:
        g.frame()
        n += 1
    out.append((n < 90, f"the title is up in {n} frames"))
    g.frame()
    expect(f"its colours {lit()}", lit() == full[:-2] + [0x1C] * 2)        # the first words are about fire, so they are yellow
    for i in range(1900):
        # What the last picture showed: the signs already moved on, and the star.
        g.shot = None
        frame_signs(g)
        slot, tph, h, star, gone = g.shot
        want = title.model(h, [tph + (k < slot) for k in range(title.SLOTS)], star)
        expect(f"the title at {h} {tph} {slot} {star}", g.seen_grid[:73] == want[:73])
        seen.add((h, tph))
        if star is not None:
            said.add(star)
        expect("no sign is missing while the picture is up", not gone)
    out.append((len(seen) == 240, f"the signs go right round, {len(seen)} places of 240"))
    out.append((said == set(range(len(title.TWINKLES))), f"every star goes out in its turn {sorted(said)}"))
    words = []
    for _ in range(560):
        g.frame()
        if not g.z("thalf") and g.top(74) not in words:
            words.append(g.top(74))
        if not g.z("thalf") and g.z("tt") > 2:
            expect(f"the colour of {g.top(74)}", set(lit()[-2:]) == {0x1C if ":" in g.top(74) else 0x0E})
    out.append((sorted(words) == sorted(title.SAY), f"the title says {words}"))
    out.append((not wrong, f"the title, dot for dot {wrong[:3]}"))
    g.finish(out)
    return out


def onward(how):
    """From the title to the date with fire, RESET or SELECT; then two minutes alone somewhere, and the title again."""
    g, out = Quick(ROM, SYM), []
    while g.z("room") != 3 or g.z("clearing") or g.z("tcols") or g.z("tput"):
        g.frame()
    while g.z("iris") < 20:
        g.frame()
    g.press(**{how: True})
    m = 0
    while g.z("room") == 3:
        g.frame()
        m += 1
        assert m < 200, "the title does not go on"
    g.to_date()
    out.append((40 < m < 100 and g.middle() == shown(1980, 1, 1) and g.shows(picture()), f"{how} goes on to the date in {m} frames"))
    g.enter(1950, 5, 6)
    if how != "fire":                           # left alone at the date, or at the answer, or on a page
        g.press(fire=True)
        g.press(fire=True)
        while g.z("state") != 2:
            g.frame()
    if how == "select":
        g.press(fire=True)
        g.press(fire=True)
        while g.z("cstep") != g.sym["CS_DONE"]:
            g.frame()
        g.press("R")
        g.press(fire=True)
        g.frames(20)
        g.press("D")
        out.append((g.z("room") == 2 and bool(g.z("cusp") & 0x40), "in the reader, dry"))
    g.n, m, at = 100, 0, g.z("room")
    while g.z("room") != 3:
        g.frame()
        m += 1
        assert m < 8000, "it never goes back to the title"
    out.append((6900 < m < 7200, f"left alone in room {at}, back to the title after {m} frames"))
    while g.z("iris") < 20 or g.z("clearing"):
        g.frame()
    out.append((g.z("cusp") == 0 and (g.z("day"), g.z("mon"), g.z("yr")) == (1, 1, 80), "and it starts afresh"))
    g.finish(out)
    return out


def frame_signs(g):
    """A frame, and what the signs and the star were, and the picture, as the beam started on it."""
    m, step, top = g.m, g.m.step, g.sym["AsS"] & 0xFFFF

    def look():
        if m.pc == top and g.shot is None:
            g.shot = g.z("tslot"), g.z("tph"), g.z("thead"), g.z("tstar") if g.z("tout") else None, g.z("tgone")
            g.seen_grid = g.grid()
        step()
    m.step = look
    g.frame()
    m.step = step


def odds():
    """The ends of months, the words that take turns, holding fire, and buttons at random."""
    out, g = [], Quick(ROM, SYM)
    g.begin()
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
    for back in ("reset", "select"):
        g.enter(1900, 2, 28)
        g.press(fire=True)
        g.frames(4)
        g.press(fire=True)
        while g.z("state") != 2:
            g.frame()
        g.press(**{back: True})
        g.settle()
        out.append((g.z("state") == 0, f"{back.upper()} goes back from the answer to the date"))
    g.enter(1900, 2, 28)
    g.press(fire=True)
    while g.z("state") != 2:
        g.frame()
    g.press(fire=True)
    g.frames(60)
    g.press(select=True)
    g.frames(12)
    g.settle()
    out.append((g.z("room") == 0 and g.middle() == shown(1900, 2, 28), "SELECT while the chart is filling goes back to the date"))
    rnd = random.Random(7)
    for _ in range(700):
        k = rnd.random()
        for _ in range(rnd.choice((1, 2, 3, 9))):
            g.frame(rnd.choice(("", "U", "D", "L", "R")), k < .3, .3 < k < .32, .32 < k < .34)
    g.frames(20)
    if g.z("room") or g.z("state"):
        g.press(reset=True)
        g.frames(12)
    g.settle()
    out.append((g.shows(picture()), "after buttons at random, the date and a clean wheel"))
    g.finish(out)
    return out


def mash(seed):
    """Buttons at random on the chart and its pages, and then a page and the chart as they should be."""
    date = (1962, 2, 4)
    g, wrong, rnd, seen = Quick(ROM, SYM), [], random.Random(seed), set()

    def expect(what, ok):
        if not ok:
            wrong.append(what)

    def to_chart():
        g.enter(*date)
        g.press(fire=True)
        g.press(fire=True)
        while g.z("state") != 2:
            g.frame()
        g.press(fire=True)
        g.press(fire=True)
        while g.z("cstep") != g.sym["CS_DONE"]:
            g.frame()
    g.begin()
    to_chart()
    for _ in range(600):
        fire = rnd.random() < .25
        for _ in range(rnd.choice((1, 1, 2, 3, 12))):
            g.frame(rnd.choice(("", "U", "D", "L", "R")), fire)
        seen.add(g.z("room"))
    g.frames(40)
    if g.z("room") == 0:
        to_chart()
    if g.z("room") == 2:
        g.press(fire=True)
        g.frames(40)
    places = chart.sky(*date)
    g.press("R")
    g.frames(4)
    at = g.z("csel")
    read(g, places, [s for _, _, s in places], at, expect)
    out = [(not wrong and {1, 2} <= seen, f"buttons at random on the chart and its pages, {seed} {wrong[:3]}")]
    rest = []
    g.finish(rest)
    return out + [r for r in rest if not r[0]]


CASES = [(1987, 7, 14), (1900, 1, 1), (2099, 12, 31), (1980, 2, 29), (2000, 8, 23)]
CASES += [(1950 + 9 * i, i + 1, DAYS[1950 + 9 * i][i] + k) for i, k in zip(range(12), (0, 1, -1, 5, 0, 7, -8, 0, 7, -2, 3, 0))]
CASES += [(1961 + i, (i + 3) % 12 + 1, 8) for i in set(range(12)) - {sun(*c)[0] for c in CASES}]        # every sign is played

PARTS = ("lookup", "dates", "pages", "title", "pairs", "phone", "odds", "sums")
TWOS = [((1962, 2, 4), (1987, 7, 14)), ((1900, 1, 1), (2099, 12, 31)), ((1987, 7, 14), (1987, 7, 18)), ((1980, 2, 29), (2000, 8, 23))]


def main(parts):
    """All the parts, or those named. JOBS says how many run at once."""
    results = []
    with ProcessPoolExecutor(int(os.environ.get("JOBS", max(2, (os.cpu_count() or 4) - 1)))) as pool:
        jobs = {}
        if "lookup" in parts:
            jobs["lookup"] = [pool.submit(lookup)]
        if "odds" in parts:
            jobs["odds"] = [pool.submit(odds)] + [pool.submit(mash, s) for s in range(4)]
        if "title" in parts:
            jobs["title"] = [pool.submit(opening)] + [pool.submit(onward, how) for how in ("fire", "reset", "select")]
        if "pairs" in parts:
            jobs["pairs"] = [pool.submit(friends, *t, i) for i, t in enumerate(TWOS)]
        if "phone" in parts:
            jobs["phone"] = [pool.submit(standard)] + [pool.submit(codes, s) for s in range(3)]
        anyone = [pool.submit(any_two, s) for s in range(7)] if "pairs" in parts else []
        if "pages" in parts:
            jobs["pages"] = [pool.submit(pages, v) for v in range(2)]
        if "dates" in parts:
            jobs["dates"] = [pool.submit(played, c) for c in CASES]
        some = days(int(os.environ.get("DAYS", 400)))
        c = [pool.submit(sums, some[i::12]) for i in range(12)] if "sums" in parts else []
        for name in PARTS:
            for f in jobs.get(name, ()):
                results += f.result()
        c = [f.result() for f in c]
        seen = set()
        for f in anyone:
            r, s = f.result()
            results += r
            seen |= s
        if anyone:
            results.append((len(seen) == 78, f"{len(seen)} pieces of the pairs' words, of 78, read off the screen"))
    if c:
        wrong, longest, need = sum((w for w, _, _ in c), []), max(t for _, t, _ in c), c[0][2]
        results.append((not wrong, f"the sums: nine bodies on {len(some)} days {wrong[:3]}"))
        results.append((longest <= need, f"their longest piece takes {longest} cycles, and asks for {need}"))
    results.append(({sun(*c)[0] for c in CASES} == set(range(12)), "every sign is among the dates played"))
    report(results)


if __name__ == "__main__":
    asked = sys.argv[1:] or PARTS
    assert set(asked) <= set(PARTS), f"the parts are {PARTS}"
    main(asked)
