"""The wheel: 60 rows of 96 dots, the bottom three quarters of the picture.

    python3 tools/wheel.py OUT.png [2]     a picture of the shapes, to look at

Twelve signs round a ring, Aries at the left and on round anticlockwise, as a
chart is drawn. The Sun runs inside the ring. The dots are close to square.
"""
import math, sys

TOP = 20                                # the picture row the wheel starts at
CX, CY = 48, 30                         # its middle, in dots from its own top left
OUTER, INNER, SIGN_R, SUN_R = 29.4, 19.4, 24.4, 14.5

GLYPHS = {
    "ARIES":       [".##.##.", "#..#..#", "#..#..#", "...#...", "...#...", "...#...", "...#..."],
    "TAURUS":      ["#.....#", ".#...#.", "..###..", ".#...#.", ".#...#.", ".#...#.", "..###.."],
    "GEMINI":      ["#######", "..#.#..", "..#.#..", "..#.#..", "..#.#..", "..#.#..", "#######"],
    "CANCER":      [".#####.", "#.#...#", ".#.....", ".......", ".....#.", "#...#.#", ".#####."],
    "LEO":         ["..###..", ".#...#.", ".#...#.", "..#.#..", "##..#..", "##..#.#", "....##."],
    "VIRGO":       ["##.#...", "#.#.#..", "#.#.##.", "#.#.#.#", "#.#.##.", "#.#.#..", "...#.#."],
    "LIBRA":       ["..###..", ".#...#.", ".#...#.", "###.###", ".......", "#######", "......."],
    "SCORPIO":     ["##.#...", "#.#.#..", "#.#.#..", "#.#.#..", "#.#.#.#", "#.#.###", "....###"],
    "SAGITTARIUS": ["...####", ".....##", "....#.#", "#..#..#", ".##....", ".##....", "#..#..."],
    "CAPRICORN":   ["#..#...", "#.#.#..", "##..#..", "#...##.", "#...#.#", "....##.", "..##..."],
    "AQUARIUS":    [".#...#.", "#.#.#.#", "...#...", ".......", ".#...#.", "#.#.#.#", "...#..."],
    "PISCES":      ["#.....#", ".#...#.", ".#...#.", "#######", ".#...#.", ".#...#.", "#.....#"],
}
SUN = ["..###..", ".#...#.", "#.....#", "#..#..#", "#.....#", ".#...#.", "..###.."]


def at(degrees, r):
    """Where `degrees` of the zodiac falls, r dots from the middle."""
    a = math.radians(180 + degrees)
    return CX + r * math.cos(a), CY - r * math.sin(a)


def wheel():
    g = [[False] * 96 for _ in range(60)]
    for y in range(60):
        for x in range(96):
            r = math.hypot(x + .5 - CX, y + .5 - CY)
            if abs(r - OUTER) < .55 or abs(r - INNER) < .5:
                g[y][x] = True
    for i in range(12):
        for k in range(200):                    # a line between each sign and the next
            x, y = at(i * 30, INNER + (OUTER - INNER) * k / 199)
            g[min(59, max(0, int(y)))][min(95, max(0, int(x)))] = True
    for i, rows in enumerate(GLYPHS.values()):
        x, y = at(i * 30 + 15, SIGN_R)
        stamp(g, rows, round(x - 3.5), round(y - 3.5))
    return g


def stamp(g, rows, x0, y0):
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c == "#":
                g[y0 + y][x0 + x] = True


def sun_places(stops):
    """The top left dot of the Sun at each stop, from the wheel's own top."""
    return [tuple(round(v - 3.5) for v in at(i * 360 / stops, SUN_R)) for i in range(stops)]


def centre(name):
    """A sign for the middle of the wheel: 16 dots by 14 rows, columns 5 and 6."""
    return [[c == "#" for c in "." + "".join(ch * 2 for ch in r) + "."] for r in GLYPHS[name] for _ in range(2)]


if __name__ == "__main__":
    from PIL import Image
    im = Image.new("RGB", (96 * 13, 60), "black")
    for n in range(13):
        g = wheel()
        if n:
            name = list(GLYPHS)[n - 1]
            for y, row in enumerate(centre(name)):
                for x, v in enumerate(row):
                    if v:
                        g[23 + y][40 + x] = True
            stamp(g, SUN, *sun_places(72)[(n - 1) * 6 + 3])
        for y, row in enumerate(g):
            for x, v in enumerate(row):
                if v:
                    im.putpixel((n * 96 + x, y), (255, 230, 150))
    rows = Image.new("RGB", (96 * 5, 180))
    for n in range(13):
        rows.paste(im.crop((n * 96, 0, n * 96 + 96, 60)), (n % 5 * 96, n // 5 * 60))
    rows.resize((rows.width * 4, rows.height * 4), 0).save(sys.argv[1])
