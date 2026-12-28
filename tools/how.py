"""The page that says how the machine works, as a picture for src/how.inc. The same in every Fortune Machine.

    python3 tools/how.py OUT.inc            the picture and its colours, for the cartridge
    python3 tools/how.py OUT.png WORDS...   how it will look, for each words/how.txt given

Three parts, each a heading and two lines, and a line at the bottom. Behind it is the QR code for the manual. words/how.txt has them. The letters are the
cartridge's own, set close together, so that a line holds about 26 of them and not 24.
"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools")]
from font import G, HALVES                  # noqa: E402
import qr                                   # noqa: E402

WIDE, HIGH = 96, 80
PARTS = [(0x1A, 0x1E), (0x9A, 0x9E), (0xCA, 0xCE)]     # yellow, blue, green: the heading, and its two lines
FOOT = 0x1C                             # yellow: what the stick and fire do. tools/ink.py has the rule
FOOT_WORDS = ("FIRE: BACK", "DOWN: MANUAL")
MANUAL = "manual.html"                      # on the cartridge's own site. The site packs small in capitals, but a page's name cannot be


def glyph(ch):
    """A letter's five rows, with no blank columns at its sides."""
    rows = ["".join(p) for p in zip(*(G[c] for c in HALVES.get(ch, ch)))]
    if ch == " ":
        return [".."] * 5
    lit = [i for i in range(len(rows[0])) if any(r[i] == "#" for r in rows)]
    return [r[lit[0]:lit[-1] + 1] for r in rows]


def line(text):
    rows = [".".join(p) for p in zip(*map(glyph, text))]
    assert len(rows[0]) <= WIDE, f"{text!r} is {len(rows[0])} dots wide, not {WIDE}"
    return rows


def parts(path):
    text = "\n".join(r for r in open(path).read().splitlines() if not r.startswith("#"))
    out = [p.splitlines() for p in text.strip().split("\n\n")]
    assert len(out) == 3 and all(len(p) == 3 for p in out), path
    return out


def page(path):
    """-> 80 rows of 96 dots, and each row's colour"""
    dots, ink = [["."] * WIDE for _ in range(HIGH)], [FOOT] * HIGH

    def put(text, y, x, colour):
        for k, r in enumerate(line(text)):
            dots[y + k][x:x + len(r)] = r
            ink[y + k] = colour
    y = 1
    for (head, body), (first, *rest) in zip(PARTS, parts(path)):
        put(first, y, 0, head)
        put(rest[0], y + 7, 0, body)
        put(rest[1], y + 14, 0, body)
        y += 24
    put(FOOT_WORDS[0], y + 1, 0, FOOT)
    put(FOOT_WORDS[1], y + 1, WIDE - len(line(FOOT_WORDS[1])[0]), FOOT)
    for r in range(HIGH - 2, -1, -1):       # the colour comes halfway down its row, so the blank row above has it already
        if "#" not in dots[r]:
            ink[r] = ink[r + 1]
    return ["".join(r) for r in dots], ink


def code():
    """the squares of the QR code, from the top row: always the same, since the address is"""
    return qr.code(3, qr.alnum(qr.SITE) + qr.octets(MANUAL))


def main(out):
    dots, ink = page(os.path.join(ROOT, "words", "how.txt"))
    with open(out, "w") as f:
        f.write("; Made by tools/how.py. Do not edit. Twelve strips of 8 dots, the bottom row first, three to a page\n")
        for s in range(12):
            if s % 3 == 0:
                f.write("        ALIGN 256\n")
            put(f, f"How{s}", [int(r[s * 8:s * 8 + 8].replace(".", "0").replace("#", "1"), 2) for r in reversed(dots)])
        f.write("        ALIGN 256\n")
        put(f, "HowInk", ink[::-1])
        g = code()
        f.write(f"; The manual's address as a QR code: six strips of playfield, each from the bottom row up\nHOW_N = {len(g)}\n")
        put(f, "HowCode", qr.picture(3, g))
        f.write("        IF >HowCode != >[* - 1]\n            ECHO \"the manual's code crosses a page\"\n            ERR\n        ENDIF\n")


def put(f, name, vals):
    f.write(name + "\n" + "".join("        .byte " + ",".join(f"${v:02X}" for v in vals[i:i + 16]) + "\n" for i in range(0, len(vals), 16)))


def look(out, paths):
    from PIL import Image
    from palette import rgb
    im = Image.new("RGB", (len(paths) * 420 - 20, 350), "#444")
    for n, p in enumerate(paths):
        dots, ink = page(p)
        one = Image.new("RGB", (100, 84))
        for y, r in enumerate(dots):
            for x, d in enumerate(r):
                if d == "#":
                    one.putpixel((x + 2, y + 2), rgb(ink[y]))
        im.paste(one.resize((400, 336), 0), (n * 420, 7))
    im.save(out)


if __name__ == "__main__":
    look(sys.argv[1], sys.argv[2:]) if sys.argv[1].endswith(".png") else main(sys.argv[1])
