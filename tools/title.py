"""The title screen: a stargazer at a telescope, under a turning zodiac.

    python3 tools/title.py OUT.png [SCALE]      a look at it, in its colours

96 dots by 80 rows, drawn as shapes. A row has one colour, by the kernel's
zones (ZoneOf in src/cart_fixed.inc): the name is in rows 3-14, the sky from
row 20 has a colour every three rows, the ground starts at row 65, and rows
74-78 are for words. The signs ride under an arch. Each takes a place a
dot further along every few frames, rises on the left and sets on the right,
where the ground hides it. src/title.inc moves them; model() is the same.
"""
import math, sys

from wheel import GLYPHS

W, H = 96, 80
CX, CY = 48, 66                         # the middle of the arch
ARCH, RIDE = 45.4, 39
GROUND = 65                             # the first row that hides a sign
PLACES, APART, SLOTS = 140, 20, 7       # places along the arch, between one sign and the next, and signs that may be up
SAY = ["FIRE: LOOK UP", "WHAT WAS THE SKY DOING", "THE DAY YOU WERE BORN?", "DOWN: HOW IT WORKS"]
SAY_ROW = 74

# The colours: the name's five zones, the top line first, and the sky's twenty.
NAME_HUE = [0x1E, 0x1E, 0x1C, 0x2A, 0x2A]
SKY_HUE = [0x88, 0x88, 0x78, 0x7A, 0x6A, 0x6A, 0x5A, 0x5A, 0x4A, 0x4A, 0x3A, 0x3A, 0x2C, 0x2C, 0x1E, 0xC8, 0xC6, 0xC4, 0x0E, 0x0E]

LETTERS = {                             # 13 by 12
    "A": "....#####.... ...#######... ..###...###.. .###.....###. ###.......### ###.......### ############# ############# ###.......### ###.......### ###.......### ###.......###",
    "S": "..###########  .############ ###.......... ###.......... ###.......... .###########. ..########### ..........### ..........### ..........### ############. ###########..",
    "T": "############# ############# .....###..... .....###..... .....###..... .....###..... .....###..... .....###..... .....###..... .....###..... .....###..... .....###.....",
    "R": "###########.. ############. ###.......### ###.......### ###.......### ############. ###########.. ###...###.... ###....###... ###.....###.. ###......###. ###.......###",
    "O": "..#########.. .###########. ###.......### ###.......### ###.......### ###.......### ###.......### ###.......### ###.......### ###.......### .###########. ..#########..",
    "N": "###.......### ####......### #####.....### ######....### ###.###...### ###..###..### ###...###.### ###....###### ###.....##### ###......#### ###.......### ###.......###",
}
FIGURE = """
.......................
.....######.............
.....#######............
....####.####...........
....###...###...........
....####.#####..........
...############.........
.#################......
####################....
.....#########..........
....######..###.........
....###########.........
....############........
....##########..........
.....########...........
....#..######...........
...###..####....####....
..#####......#######....
..#################.....
.################.......
.############...........
.#####.#######..........
.####...######..........
.#####.#######..........
.#############..........
##########.####.........
#########...###.........
##########.#####........
################........
"""
STARS = [(6, 23, 1), (16, 21, 0), (80, 22, 1), (90, 26, 0), (21, 47, 0), (50, 37, 0), (72, 45, 1), (66, 49, 0), (70, 57, 0), (19, 56, 0)]
TWINKLES = [(6, 23), (80, 22), (50, 37), (72, 45), (70, 57), (21, 47), (16, 21), (90, 26)]      # each goes out for a moment, in turn


def place(p):
    """The top left dot of a sign at place p."""
    if p >= PLACES // 2:
        x, y = place(PLACES - 1 - p)
        return 89 - x, y
    a = math.pi * (p - 69.5) / 120                              # 240 places in a whole turn
    return round(CX - .5 + RIDE * math.sin(a) - 3), round(CY - RIDE * math.cos(a) - 3)


def draw():
    g = [[False] * W for _ in range(H)]

    def put(x, y, v=True):
        if 0 <= x < W and 0 <= y < H:
            g[y][x] = v
    for i, ch in enumerate("ASTRON"):
        for r, row in enumerate(LETTERS[ch].split()):
            for c, v in enumerate(row):
                if v == "#":
                    put(2 + i * 16 - i // 3 + c, 3 + r)
    for y in range(20, GROUND):
        for x in range(W):
            r = math.hypot(x + .5 - CX, y + .5 - CY)
            if abs(r - ARCH) < .55:
                put(x, y)
    for x, y, big in STARS:
        put(x, y)
        if big:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                put(x + dx, y + dy)
    # The hill, and the ground.
    for y in range(60, 73):
        for x in range(W):
            if y >= GROUND + 1 or y >= 63 + ((x - 47.5) / 20) ** 2:
                put(x, y)
    for x, y in ((8, 69), (21, 68), (33, 70), (47, 68), (60, 70), (73, 68), (86, 70)):
        for dx in range(3):
            put(x + dx, y, False)
    # The telescope: a tube that widens, a ring near the end, and three legs.
    ax, ay, bx, by = 41, 50, 62, 40
    n = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / n, (by - ay) / n
    for y in range(H):
        for x in range(W):
            t, s = (x - ax) * ux + (y - ay) * uy, abs((y - ay) * ux - (x - ax) * uy)
            if 0 <= t <= n and s <= (1.1 if t < 6 else 2.2 if t < 16 else 3.3) and not 16 <= t < 17.2:
                put(x, y)
    for k in range(19):
        for x in (53 - k * 5 / 18, 53 + k * 7 / 18):
            put(round(x), 46 + k)
            put(round(x) + 1, 46 + k)
    for r, row in enumerate(FIGURE.split(), 1):
        for c, v in enumerate(row):
            if v == "#":
                put(25 + c, 36 + r)
    return g


def sign_at(g, name, p):
    """Turn over the dots of a sign at place p, but not behind the ground."""
    x0, y0 = place(p)
    for y, row in enumerate(GLYPHS[name]):
        for x, c in enumerate(row):
            if c == "#" and y0 + y < GROUND:
                g[y0 + y][x0 + x] ^= True


def model(head, phases, out=None):
    """The picture with sign `head` the last to rise, each slot at its own phase, and a star out."""
    g = draw()
    names = list(GLYPHS)
    for k, ph in enumerate(phases):
        sign_at(g, names[(head - k) % 12], k * APART + ph)
    if out is not None:
        x, y = TWINKLES[out]
        g[y][x] ^= True
    return g


def look(path, scale=8):
    from PIL import Image
    from font import G, cells
    hue = [(150, 150, 150), (232, 200, 70), (220, 140, 60), (230, 100, 70), (220, 80, 80), (210, 90, 190), (180, 100, 230),
           (130, 110, 240), (90, 130, 240), (80, 160, 230), (70, 190, 190), (80, 200, 120), (110, 200, 80), (160, 190, 60), (190, 160, 60), (220, 150, 70)]
    g = model(4, [8] * SLOTS)
    t = cells(SAY[2])
    for i, ch in enumerate(t):
        for r in range(5):
            for c in range(4):
                g[SAY_ROW + r][(24 - len(t)) // 2 * 4 + i * 4 + c] = G[ch][r][c] == "#"
    im = Image.new("RGB", (W, H))
    for y in range(H):
        col = NAME_HUE[0] if y < 6 else NAME_HUE[1 + (y - 6) // 3] if y < 18 else 0 if y < 20 else SKY_HUE[(y - 20) // 3]
        k = (col & 15) / 11 + .1
        for x in range(W):
            if g[y][x]:
                im.putpixel((x, y), tuple(min(255, int(v * k)) for v in hue[col >> 4]))
    im.resize((int(W * scale * .86), H * scale), 0).save(path)


if __name__ == "__main__":
    look(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 8)
