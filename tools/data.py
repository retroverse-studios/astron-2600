"""Make the cartridge's pictures and words: build/gen/pics.inc, words.inc and tables.inc.

    python3 tools/data.py OUTFOLDER

pics.inc is a slice with the wheel, the Sun at eight shifts, the twelve signs
for the middle and the days the Sun changed sign. words.inc has the letters of
the middle line (8 by 10) and the small words. A picture is stored a column of
8 dots at a time, bottom row first, as the kernel counts. tables.inc has the
addresses the game looks up, and the names of the words.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from font import cells  # noqa: E402
from ink import does, ink  # noqa: E402
from model import FIRST, SIGNS, STOPS, packed  # noqa: E402
import chart, pairs, qr, readings, sky, title, wheel  # noqa: E402, E401

# The middle line's letters: 7 dots by 5, each row drawn twice.
MED = {
    "0": ".#####. ##...## ##...## ##...## .#####.", "1": "..###.. .####.. ...##.. ...##.. .######",
    "2": "######. .....## .#####. ##..... #######", "3": "######. .....## ..####. .....## ######.",
    "4": "##...## ##...## ####### .....## .....##", "5": "####### ##..... ######. .....## ######.",
    "6": ".#####. ##..... ######. ##...## .#####.", "7": "####### .....## ....##. ...##.. ...##..",
    "8": ".#####. ##...## .#####. ##...## .#####.", "9": ".#####. ##...## .###### .....## .#####.",
    " ": "....... ....... ....... ....... .......", "+": "....... ...##.. .###### ...##.. .......",
    "=": "....... .###### ....... .###### .......", "A": "..###.. .##.##. ##...## ####### ##...##",
    "B": "######. ##...## ######. ##...## ######.", "C": ".###### ##..... ##..... ##..... .######",
    "D": "######. ##...## ##...## ##...## ######.", "E": "####### ##..... #####.. ##..... #######",
    "F": "####### ##..... #####.. ##..... ##.....", "G": ".###### ##..... ##..### ##...## .######",
    "H": "##...## ##...## ####### ##...## ##...##", "I": ".###### ...##.. ...##.. ...##.. .######",
    "J": ".....## .....## .....## ##...## .#####.", "L": "##..... ##..... ##..... ##..... #######",
    "M": "##...## ###.### ##.#.## ##...## ##...##", "N": "##...## ###..## ##.#.## ##..### ##...##",
    "O": ".#####. ##...## ##...## ##...## .#####.", "P": "######. ##...## ######. ##..... ##.....",
    "R": "######. ##...## ######. ##..##. ##...##", "S": ".###### ##..... .#####. .....## ######.",
    "T": ".###### ...##.. ...##.. ...##.. ...##..", "U": "##...## ##...## ##...## ##...## .#####.",
    "V": "##...## ##...## ##...## .##.##. ..###..", "W": "##...## ##...## ##.#.## ###.### ##...##",
    "Y": "##...## .##.##. ..###.. ...##.. ...##..",
    "K": "##...## ##..##. #####.. ##..##. ##...##", "Q": ".#####. ##...## ##.#.## ##..##. .###.##",
    "X": "##...## .##.##. ..###.. .##.##. ##...##", "Z": "####### ....##. ..###.. .##.... #######",
    "-": "....... ....... .#####. ....... .......", "_": "....... ....... ....... ....... #######",
}
MED_ORDER = "0123456789 +=ABCDEFGHIJKLMNOPQRSTUVWXYZ-_"     # tables of addresses stop at Z
MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()


# Every line of small words, centred.
WORDS = [("BORN", "WHEN WERE YOU BORN?"), ("HELP1", "UP, DOWN  CHANGE IT"), ("HELP2", "LEFT, RIGHT  MOVE"), ("HELP3", "FIRE  GO ON"),
         ("SPIN", "WHERE WAS THE SUN?"), ("SUNIN", "THE SUN WAS IN"), ("CUSP", "A CUSP DAY! TWO SIGNS"), ("FRIEND", "YOUR FRIEND'S BIRTHDAY?"),
         ("CHART", "FIRE: YOUR WHOLE SKY"), ("PAIR", "FIRE: YOU TWO TOGETHER")]
CHART_WORDS = ["YOUR SKY THAT DAY", "STICK: LOOK ROUND IT", "FIRE: READ ABOUT IT", "HOLD FIRE: WHAT NEXT?"]
# Under a page. The first says what the other voice is, and is the last when that is the warm one.
HELP_WORDS = ["UP, DOWN: SAY IT PLAIN", "LEFT, RIGHT: NEXT PLANET", "FIRE: BACK TO THE CHART", "HOLD FIRE: WHAT NEXT?", "UP, DOWN: SAY IT KINDLY"]


# What to do next: a list for one person, one while a friend's date is asked for, one for two. What each line does: MeAct in src/menu.inc.
MENU = [[("YOU AND A FRIEND", 0), ("ANOTHER DATE", 1), ("BACK TO YOUR SKY", 2), ("SEND TO MY PHONE", 5)],
        [("YOUR FRIEND'S BIRTHDAY", 0), ("YOUR WHOLE SKY", 3), ("ANOTHER DATE", 1)],
        [("ANOTHER FRIEND", 0), ("YOUR WHOLE SKY", 3), ("BACK TO YOU TWO", 4), ("SEND TO MY PHONE", 5)]]
MENU_HELP = "UP, DOWN   FIRE: CHOOSE"


def med(ch):
    return [[c == "#" for c in row + "."] for row in MED[ch].split() for _ in range(2)]


def columns(grid):
    """A picture's bytes: each column of 8 dots, bottom row first."""
    out = []
    for x in range(0, len(grid[0]), 8):
        for row in reversed(grid):
            out.append(sum(0x80 >> i for i in range(8) if row[x + i]))
    return out


def line(text):
    t = cells(text)
    assert len(t) <= 24, text
    return (" " * ((24 - len(t)) // 2) + t).ljust(24)


def bytes_(f, vals):
    for i in range(0, len(vals), 16):
        f.write("        .byte " + ",".join(f"${v:02X}" for v in vals[i:i + 16]) + "\n")


def table_(f, name, exprs):
    """The addresses exprs as two tables, low bytes and high."""
    for half, op in (("Lo", "<"), ("Hi", ">")):
        f.write(f"{name}{half}\n")
        for i in range(0, len(exprs), 12):
            f.write("        .byte " + ",".join(f"{op}({e})" for e in exprs[i:i + 12]) + "\n")


def lists(out, room):
    """The days each body changed sign. They fill slices 4 to 8 and what is left of 9, after the
    chart's wheel; the rest goes in the ends of slices 2 and 1, and in 20. A list may not cross from one
    slice to the next. eph_tables.inc says where each starts."""
    bins = [(f"Lists{i}", f"[SL_LISTS+{i}]", 2048) for i in range(5)]
    bins += [("Lists5", "[SL_LISTS+5]", 2048 - 10 * chart.ROWS), ("ListsW", "SL_WORDS", room), ("ListsP", "SL_PICS", 380), ("ListsX", "SL_MORE", 900)]
    todo = sorted(((len(s), b, k) for b in sky.STREAMS for k, s in enumerate(sky.STREAMS[b])), reverse=True)
    held, where = [[] for _ in bins], {}
    for n, b, k in todo:
        i = next(i for i, s in enumerate(held) if len(s) + n <= bins[i][2])
        where[b, k] = i, len(held[i])
        held[i] += sky.STREAMS[b][k]
    for i, (label, _, _) in enumerate(bins):
        with open(os.path.join(out, label.lower() + ".inc"), "w") as f:
            f.write(f"; made by tools/data.py from tools/sky.py. Do not edit.\n{label}\n")
            bytes_(f, held[i])
    with open(os.path.join(out, "chart_wheel.inc"), "w") as f:
        f.write("; made by tools/data.py from tools/chart.py. Do not edit.\nChartPic\n")
        bytes_(f, columns([row[8:88] for row in chart.base()]))
    with open(os.path.join(out, "atan.inc"), "w") as f:
        f.write("; made by tools/data.py from tools/sky.py. Do not edit.\nAtanTab\n")
        bytes_(f, sky.ATAN)
    with open(os.path.join(out, "eph_tables.inc"), "w") as f:
        f.write("; made by tools/data.py from tools/sky.py. Do not edit.\n")
        at = [where[b, k] for b in sky.STREAMS for k in range(sky.BLOCKS)]
        for name, e in (("ListLo", [f"<[{bins[i][0]}+{o}]" for i, o in at]), ("ListHi", [f"[[>[{bins[i][0]}+{o}]]&7]|[{bins[i][1]}*8]" for i, o in at])):
            f.write(name + "\n")
            for j in range(0, len(e), 6):
                f.write("        .byte " + ", ".join(e[j:j + 6]) + "\n")
        for name, k, shift in (("RowLo", 0, 0), ("RowHi", 0, 8), ("BlockLo", 1, 0), ("BlockHi", 1, 8), ("Day0", 2, 0), ("Day1", 2, 8), ("Day2", 2, 16)):
            f.write(name + "\n")
            bytes_(f, [r[k] >> shift & 255 for r in sky.ROWS])
        for name, k, shift in (("OrbWLo", 0, 0), ("OrbWHi", 0, 8), ("OrbE", 1, 0), ("OrbA", 2, 0), ("OrbS", 3, 0), ("OrbXLo", 4, 0), ("OrbXHi", 4, 8), ("OrbYLo", 5, 0), ("OrbYHi", 5, 8)):
            f.write(name + "\n")
            bytes_(f, [o[k] >> shift & 255 for o in sky.ORBITS.values()])
        for i, w in enumerate(sky.WAVES):
            f.write(f"WAVE{i} = {w}\n")
        f.write("SineTab\n")
        bytes_(f, sky.SINE)


def texts(out):
    """readings.inc, the tables that unpack the pages' words, and the words themselves: a group may not
    cross from one slice to the next. They fill slices 12 and 13, what is left of 11 and some of 20."""
    chars, pairs, packed = readings.pack()
    packed = [sum(h, []) for g in packed for h in (g[:6], g[6:])]
    bins = [("Text0", "SL_TEXT", 2048), ("Text1", "[SL_TEXT+1]", 2048), ("TextR", "SL_READ", 400), ("TextX", "SL_MORE", 1148)]
    held, where = [[] for _ in bins], {}
    for n, k in sorted(((len(g), k) for k, g in enumerate(packed)), reverse=True):
        i = min((bins[i][2] - len(s) - n, i) for i, s in enumerate(held) if len(s) + n <= bins[i][2])[1]     # the tightest fit
        where[k] = i, len(held[i])
        held[i] += packed[k]
    print("the pages' words:", sum(map(len, packed)), "bytes and", 2 * len(pairs), "of pairs;", [b[2] - len(h) for b, h in zip(bins, held)], "left")
    for i, (label, _, _) in enumerate(bins):
        with open(os.path.join(out, label.lower() + ".inc"), "w") as f:
            f.write(f"; made by tools/data.py from tools/readings.py. Do not edit.\n{label}\n")
            bytes_(f, held[i])
    with open(os.path.join(out, "readings.inc"), "w") as f:
        f.write(f"; made by tools/data.py from tools/readings.py. Do not edit.\nCODE1 = {len(chars) + 2}\nLetters\n")
        bytes_(f, [0x80, 0x80] + [ord(c) for c in chars])
        for name, k in (("PairA", 0), ("PairB", 1)):
            f.write(name + "\n")
            bytes_(f, [p[k] for p in pairs])
        at = [(bins[where[k][0]], where[k][1]) for k in range(len(packed))]
        for name, e in (("GroupLo", [f"<[{b[0]}+{o}]" for b, o in at]), ("GroupHi", [f"[[>[{b[0]}+{o}]]&7]|[{b[1]}*8]" for b, o in at])):
            f.write(name + "\n")
            for i in range(0, len(e), 7):
                f.write("        .byte " + ", ".join(e[i:i + 7]) + "\n")
        f.write("HelpWords\n")
        for w in HELP_WORDS:
            bytes_(f, [ord(c) for c in line(w)])
        f.write('        include "textr.inc"\n')


def title_pic(out):
    """The title screen: its picture, the signs, the way they go and its words."""
    with open(os.path.join(out, "title_pic.inc"), "w") as f:
        f.write("; made by tools/data.py from tools/title.py. Do not edit.\n")
        f.write(f"TI_APART = {title.APART}\nTI_PLACES = {title.PLACES}\nTI_SLOTS = {title.SLOTS}\nTI_GROUND = {80 - title.GROUND}\n")
        assert [does(t) for t in title.SAY] == [True, False, False, True]      # src/title.inc goes by this
        f.write(f"TI_SAYS = {len(title.SAY)}\nTI_SAY_ROW = {title.SAY_ROW}\nTI_STARS = {len(title.TWINKLES)}\n")
        table_(f, "TiCol", [f"TitlePic+{c * 80}" for c in range(12)])
        at = [title.place(p) for p in range(title.PLACES // 2)]
        stars = title.TWINKLES
        for name, vals in (("TiX", [x for x, _ in at]), ("TiLow", [79 - y - 6 for _, y in at]),
                           ("SlotAt", [k * title.APART for k in range(title.SLOTS)]),
                           ("StarCol", [x // 8 for x, _ in stars]), ("StarLow", [79 - y for _, y in stars]), ("StarDot", [0x80 >> x % 8 for x, _ in stars]),
                           ("TiName", title.NAME_HUE), ("TiSky", title.SKY_HUE),
                           ("TiSigns", [int(r.replace("#", "1").replace(".", "0") + "0", 2) for g in wheel.GLYPHS.values() for r in reversed(g)]),
                           ("TiSay", [ord(c) for w in title.SAY for c in line(w)]), ("TitlePic", columns(title.draw()))):
            f.write(name + "\n")
            bytes_(f, vals)


def pairs_(out):
    """Two people compared: the menu's words, the wheel's tables, the page's, and the words."""
    with open(os.path.join(out, "sun_first.inc"), "w") as f:
        f.write("; made by tools/data.py. Do not edit.\nSunFirst\n")
        bytes_(f, FIRST)
    with open(os.path.join(out, "menu_words.inc"), "w") as f:
        f.write("; made by tools/data.py. Do not edit.\nMeName\n")
        bytes_(f, [MED_ORDER.index(c) for c in "WHAT NEXT".center(12)])
        f.write("MeAct\n")
        full = [m + [("", 0)] * (4 - len(m)) for m in MENU]
        bytes_(f, [a for m in full for _, a in m])
        table_(f, "MeWord", [f"MeWords+{i * 24}" for i in range(13)])
        f.write("MeWords\n")
        for w in [w for m in full for w, _ in m] + [MENU_HELP]:
            bytes_(f, [ord(c) for c in line(w)])
    with open(os.path.join(out, "pairs_wheel.inc"), "w") as f:
        f.write("; made by tools/data.py from tools/pairs.py. Do not edit.\n")
        rings = (chart.RINGS[0], chart.RINGS[2], pairs.LINE_R) + pairs.WEB_R
        table_(f, "TwRing", [f"TwAcross+{i * 72}" for i in range(len(rings))])
        f.write("TwAcross\n")
        for r in rings:
            bytes_(f, [chart.CX + v for v in chart.cosines(r)])
        f.write("TwSymbols\n")
        for name in sky.BODIES[:5]:
            bytes_(f, [int(r.replace("#", "1").replace(".", "0") + "0", 2) for r in reversed(chart.PICS[name])])
        f.write("TwHue\n")
        bytes_(f, [h for _, h, _ in pairs.RELATIONS])
    gs = [[readings.wrap(t, 4) for t in pairs.pieces()]]
    chars, pair, packed = readings.pack(gs)
    half = [cells(" " + s).ljust(12) for s in SIGNS] + ["YOURS IN".rjust(12), "THEIRS IN".rjust(12)]
    half += [cells(n + ": ").rjust(12) for n in pairs.NAMES] + [cells(n).ljust(12) for n, _, _ in pairs.RELATIONS]
    half += [h for w in pairs.WEB_WORDS for h in (line(w)[:12], line(w)[12:])]
    assert all(len(h) == 12 for h in half), half
    bins, held, at = (2048 - 12 * len(half), 2048 - 24 * 11), [[], []], []
    for p in packed[0]:
        p = p[1:]                       # no lengths: there is a table
        i = 0 if len(held[0]) + len(p) <= bins[0] else 1
        at.append((i, len(held[i])))
        held[i] += p
    assert len(held[1]) <= bins[1]
    print("the pairs' words:", sum(map(len, held)), "bytes and", 2 * len(pair), "of pairs")
    for i in range(2):
        with open(os.path.join(out, f"ptext{i}.inc"), "w") as f:
            f.write("; made by tools/data.py from tools/pairs.py. Do not edit.\n")
            if not i:
                f.write("TwWords\n")       # 12 letters each: see TwSay in src/pairs.inc
                for h in half:
                    bytes_(f, [ord(c) for c in h])
            else:
                for name, words in (("PgTops", ["YOU TWO: " + n for n in pairs.NAMES] + ["YOU TWO, ALL TOGETHER"]), ("PgHelp", pairs.PAGE_HELP)):
                    f.write(name + "\n")
                    for w in words:
                        bytes_(f, [ord(c) for c in line(w)])
            f.write(f"PText{i}\n")
            bytes_(f, held[i])
    with open(os.path.join(out, "pairpage_tables.inc"), "w") as f:
        f.write(f"; made by tools/data.py from tools/pairs.py. Do not edit.\nPCODE1 = {len(chars) + 2}\nPgLetters\n")
        bytes_(f, [0x80, 0x80] + [ord(c) for c in chars])
        for name, k in (("PgPairA", 0), ("PgPairB", 1)):
            f.write(name + "\n")
            bytes_(f, [p[k] for p in pair])
        e = [f"PText{i}+{o}" for i, o in at]
        for name, vals in (("PieceLo", [f"<[{x}]" for x in e]), ("PieceHi", [f"[[>[{x}]]&7]|[[SL_PWORDS+{i}]*8]" for x, (i, _) in zip(e, at)])):
            f.write(name + "\n")
            for i in range(0, len(vals), 6):
                f.write("        .byte " + ", ".join(vals[i:i + 6]) + "\n")
        f.write("PgNames\n")
        for n, *_ in pairs.RELATIONS + pairs.TOTALS:
            bytes_(f, [MED_ORDER.index(c) for c in n.center(12)])
        f.write("PgHue\n")
        bytes_(f, [r[1] for r in pairs.RELATIONS + pairs.TOTALS])
        f.write("PgKind\n")
        bytes_(f, [k for _, _, k in pairs.RELATIONS])
        for name, words in (("PgTally", [pairs.TALLY.ljust(24)]), ("PgPre", ["YOURS:  THEIRS: "])):
            f.write(name + "\n")
            for w in words:
                bytes_(f, [ord(c) for c in w])


def main(out):
    texts(out)
    pairs_(out)
    qr.tables(out)
    title_pic(out)
    with open(os.path.join(out, "pics.inc"), "w") as f:
        f.write("; made by tools/data.py from tools/wheel.py and tools/sun_days.txt. Do not edit.\nWheel\n")
        bytes_(f, columns([row[16:80] for row in wheel.wheel()]))       # columns 2 to 9
        f.write("SunPic\n")
        for shift in range(8):
            g = [[False] * 16 for _ in range(7)]
            wheel.stamp(g, wheel.SUN, shift, 0)
            bytes_(f, columns(g))
        f.write("SignPic\n")
        for name in SIGNS:
            bytes_(f, columns(wheel.centre(name)))
        f.write("SunDays\n")
        bytes_(f, packed())
    with open(os.path.join(out, "words.inc"), "w") as f:
        f.write("; made by tools/data.py. Do not edit.\nMed\n")
        for ch in MED_ORDER:
            bytes_(f, columns(med(ch)))
        f.write("Words\n")
        for _, text in WORDS:
            bytes_(f, [ord(c) for c in line(text)])
        f.write("HalfLine\n")           # 12 letters each: see ChLine in src/chart.inc
        half = [cells(b + " IN").rjust(12) for b in sky.BODIES] + ["THEN IN".rjust(12)] + [cells(" " + s).ljust(12) for s in SIGNS]
        half += [h for w in CHART_WORDS for h in (line(w)[:12], line(w)[12:])]
        assert all(len(h) == 12 for h in half), half
        for h in half:
            bytes_(f, [ord(c) for c in h])
    lists(out, 2048 - 10 * len(MED_ORDER) - 24 * len(WORDS) - 12 * len(half))
    with open(os.path.join(out, "chart_pics.inc"), "w") as f:
        f.write("; made by tools/data.py from tools/chart.py. Do not edit.\nAcross\n")
        bytes_(f, [chart.CX - 4 + v for ring in chart.ACROSS for v in ring])
        f.write("Symbols\n")
        for name in sky.BODIES + ["MARK"]:
            bytes_(f, [int(r.replace("#", "1").replace(".", "0") + "0", 2) for r in reversed(chart.PICS[name])])
    with open(os.path.join(out, "tables.inc"), "w") as f:
        f.write("; made by tools/data.py. Do not edit.\n")
        for i, (name, _) in enumerate(WORDS):
            f.write(f"W_{name} = {i}\n")
        f.write("        MAC HEAD_INKS           ; the colour of each, on the top line\n        .byte " + ", ".join(f"${ink(t):02X}" for _, t in WORDS) + "\n        ENDM\n")
        table_(f, "Med", [f"Med+{i * 10}" for i in range(MED_ORDER.index("-"))])
        table_(f, "Word", [f"Words+{i * 24}" for i in range(len(WORDS))])
        table_(f, "WheelCol", [f"Wheel+{c * 60}" for c in range(8)])
        f.write("Mon3\n")
        for m in MONTHS:
            bytes_(f, [MED_ORDER.index(c) for c in m])
        f.write("SignName\n")
        for s in SIGNS:
            bytes_(f, [MED_ORDER.index(c) for c in s.center(12)])
        places = wheel.sun_places(STOPS)
        f.write("SunX\n")
        bytes_(f, [x for x, _ in places])
        f.write("SunLow\n")            # the kernel's index of the Sun's bottom row
        bytes_(f, [79 - (wheel.TOP + y + 6) for _, y in places])


if __name__ == "__main__":
    main(sys.argv[1])
