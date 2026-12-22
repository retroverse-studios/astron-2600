"""A sketch, not the game: a whole birth chart in the cartridge's 96 by 80 dots.

    python3 tools/mock_chart.py SKY.txt OUT.png

SKY.txt is what `node tools/sun_days.mjs 1987-07-14T12:00Z` prints: each body
and its place in degrees. The colours obey the console: one to a row.
"""
import math, sys
from PIL import Image
from wheel import GLYPHS, SUN

BODY = {
    "sun": SUN,
    "moon": ["..###..", "...###.", "....##.", "....##.", "....##.", "...###.", "..###.."],
    "mercury": [".#...#.", "..###..", ".#...#.", ".#...#.", "..###..", "...#...", "..###.."],
    "venus": ["..###..", ".#...#.", ".#...#.", "..###..", "...#...", "..###..", "...#..."],
    "mars": ["...####", ".....##", "....#.#", ".###...", "#...#..", "#...#..", ".###..."],
    "jupiter": [".##....", "#..#.#.", "...#.#.", "..#..#.", ".#...#.", "#######", ".....#."],
    "saturn": [".#.....", "####...", ".#.....", ".#.##..", ".##..#.", ".#..#..", ".#...##"],
    "uranus": ["#..#..#", "#..#..#", "#######", "#..#..#", "#..#..#", "..###..", "..###.."],
    "neptune": ["#..#..#", "#..#..#", "#..#..#", ".#####.", "...#...", "..###..", "...#..."],
    "pluto": ["..###..", "#.###.#", "#..#..#", ".#...#.", "..###..", "..###..", "...#..."],
}
sky = [(l.split()[0], float(l.split()[1])) for l in open(sys.argv[1])]
g = [[False] * 96 for _ in range(80)]
CX, CY, OUT, IN = 48, 40, 39.4, 30.4


def at(deg, r):
    a = math.radians(180 + deg)
    return CX + r * math.cos(a), CY - r * math.sin(a)


def stamp(rows, x0, y0, clear=False):
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c == "#":
                g[y0 + y][x0 + x] = True


for y in range(80):
    for x in range(96):
        r = math.hypot(x + .5 - CX, y + .5 - CY)
        g[y][x] = abs(r - OUT) < .55 or abs(r - IN) < .5
for i, rows in enumerate(GLYPHS.values()):
    for k in range(200):
        x, y = at(i * 30, IN + (OUT - IN) * k / 199)
        g[min(79, int(y))][min(95, int(x))] = True
    x, y = at(i * 30 + 15, 35)
    stamp(rows, round(x - 3.5), round(y - 3.5))
taken = []
for name, deg in sky:                           # the first ring in with room for it
    for r in (25, 17, 9):
        x, y = at(deg, r)
        x, y = round(x - 3.5), round(y - 3.5)
        if all(abs(x - a) > 7 or abs(y - b) > 7 for a, b in taken):
            break
    taken.append((x, y))
    stamp(BODY[name], x, y)
RAIN = [(196, 92, 92), (204, 120, 70), (214, 170, 70), (180, 196, 80), (100, 196, 110), (84, 180, 200), (100, 140, 230), (150, 110, 230)]
im = Image.new("RGB", (640, 424), "black")
for y in range(80):
    for x in range(96):
        if g[y][x]:                             # even strips of 8 dots on the first line, odd on the second
            c = RAIN[y // 10]
            top = 52 + y * 4 + (2 if x // 8 % 2 else 0)
            for yy in (top, top + 1):
                for xx in range(4):
                    im.putpixel((128 + x * 4 + xx, yy), c)
im.save(sys.argv[2])
