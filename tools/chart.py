"""The whole chart: 74 rows of 96 dots, under one line of words.

    python3 tools/chart.py OUT.png [YEAR MONTH DAY ...]     pictures to look at

The wheel is drawn as tools/wheel.py's is, larger. A body's symbol goes on the
first of three circles with room for it at its own place; if none has, a stop
along either way, and so on. So in a crowd some are moved: the body chosen has
a mark at the ring, where it really was.
"""
import math, sys
import wheel
from sky import BODIES, body
from model import SIGNS, sun

TOP, ROWS, CX, CY = 6, 74, 48, 37
OUTER, INNER, SIGN_R = 36.4, 26.4, 31.4
RINGS = (20.4, 12.2, 4)
MARK_R = 24.9
PICS = {
    "SUN": wheel.SUN,
    "MOON": ["..###..", "...###.", "....##.", "....##.", "....##.", "...###.", "..###.."],
    "MERCURY": [".#...#.", "..###..", ".#...#.", ".#...#.", "..###..", "...#...", "..###.."],
    "VENUS": ["..###..", ".#...#.", ".#...#.", "..###..", "...#...", "..###..", "...#..."],
    "MARS": ["...####", ".....##", "....#.#", ".###...", "#...#..", "#...#..", ".###..."],
    "JUPITER": [".##....", "#..#.#.", "...#.#.", "..#..#.", ".#...#.", "#######", ".....#."],
    "SATURN": [".#.....", "####...", ".#.....", ".#.##..", ".##..#.", ".#..#..", ".#...##"],
    "URANUS": ["#..#..#", "#..#..#", "#######", "#..#..#", "...#...", "..#.#..", "...#..."],
    "NEPTUNE": ["#..#..#", "#..#..#", "#..#..#", ".#####.", "...#...", "..###..", "...#..."],
    "PLUTO": ["..###..", "#.###.#", "#..#..#", ".#...#.", "..###..", "..###..", "...#..."],
    "MARK": [".......", ".......", "...##..", "...##..", ".......", ".......", "......."],
}


def cosines(r):
    """How far across from the middle each stop is, r out. A quarter further round, it is how far down."""
    return [round(r * math.cos(math.radians(180 + s * 5 + 2.5))) for s in range(72)]


ACROSS = [cosines(r) for r in RINGS + (MARK_R,)]


def corner(ring, stop):
    """The top left dot of a 7 by 7 picture at a stop: x, and the row of the screen."""
    a = ACROSS[ring]
    return CX - 4 + a[stop], TOP + CY - 4 + a[(stop + 18) % 72]


def base():
    """The empty wheel."""
    g = [[False] * 96 for _ in range(ROWS)]
    for y in range(ROWS):
        for x in range(96):
            r = math.hypot(x + .5 - CX, y + .5 - CY)
            g[y][x] = abs(r - OUTER) < .55 or abs(r - INNER) < .5
    for i in range(12):
        for k in range(200):
            a, r = math.radians(180 + i * 30), INNER + (OUTER - INNER) * k / 199
            g[min(ROWS - 1, int(CY - r * math.sin(a)))][min(95, int(CX + r * math.cos(a)))] = True
    for i, rows in enumerate(wheel.GLYPHS.values()):
        a = math.radians(180 + i * 30 + 15)
        wheel.stamp(g, rows, round(CX + SIGN_R * math.cos(a) - 3.5), round(CY - SIGN_R * math.sin(a) - 3.5))
    return g


def place(stop, taken):
    """Where the body at `stop` is drawn: (circle, stop), clear of those taken."""
    for k in range(36):
        for s in ((stop + k) % 72, (stop - k) % 72)[:2 if k else 1]:
            for ring in range(3):
                x, y = corner(ring, s)
                if all(abs(x - a) > 7 or abs(y - b) > 6 for a, b in (corner(*t) for t in taken)):
                    return ring, s
    raise ValueError("no room")


def sky(y, m, d):
    """[(sign at the start of the day, the step that day, stop)] for the ten."""
    sign, cusp, stop = sun(y, m, d)
    return [((sign - 1) % 12, 1, stop) if cusp else (sign, 0, stop)] + [body(b, y, m, d) for b in BODIES[1:]]


def drawn(stops, chosen=None, out=False):
    """The chart with these bodies on it, and where each went. `chosen` has its mark, and blinks: `out` leaves it off."""
    g, taken = base(), []
    for s in stops:
        taken.append(place(s, taken))
    show = [(b, t) for i, (b, t) in enumerate(zip(BODIES, taken)) if not (out and i == chosen)]
    if chosen is not None:
        show.append(("MARK", (3, stops[chosen])))
    for name, at in show:
        x, y = corner(*at)
        for r, row in enumerate(PICS[name]):
            for c, v in enumerate(row):
                g[y - TOP + r][x + c] ^= v == "#"
    return g, taken


if __name__ == "__main__":
    from PIL import Image
    dates = list(zip(*[map(int, sys.argv[2:])] * 3)) or [(1987, 7, 14)]
    im = Image.new("RGB", (100 * len(dates), ROWS))
    for n, d in enumerate(dates):
        g, _ = drawn([s for _, _, s in sky(*d)])
        for y, row in enumerate(g):
            for x, v in enumerate(row):
                if v:
                    im.putpixel((n * 100 + x, y), (255, 230, 150))
    im.resize((im.width * 5, im.height * 5), 0).save(sys.argv[1])
