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
from model import FIRST, SIGNS, STOPS, packed  # noqa: E402
import wheel  # noqa: E402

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
         ("SPIN", "WHERE WAS THE SUN?"), ("SUNIN", "THE SUN WAS IN"), ("CUSP", "A CUSP DAY! TWO SIGNS"), ("AGAIN", "FIRE: ANOTHER DATE")]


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


def main(out):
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
    with open(os.path.join(out, "tables.inc"), "w") as f:
        f.write("; made by tools/data.py. Do not edit.\n")
        for i, (name, _) in enumerate(WORDS):
            f.write(f"W_{name} = {i}\n")
        table_(f, "Med", [f"Med+{i * 10}" for i in range(MED_ORDER.index("-"))])
        table_(f, "Word", [f"Words+{i * 24}" for i in range(len(WORDS))])
        table_(f, "WheelCol", [f"Wheel+{c * 60}" for c in range(8)])
        f.write("Mon3\n")
        for m in MONTHS:
            bytes_(f, [MED_ORDER.index(c) for c in m])
        f.write("SignName\n")
        for s in SIGNS:
            bytes_(f, [MED_ORDER.index(c) for c in s.center(12)])
        f.write("SunFirst\n")
        bytes_(f, FIRST)
        places = wheel.sun_places(STOPS)
        f.write("SunX\n")
        bytes_(f, [x for x, _ in places])
        f.write("SunLow\n")            # the kernel's index of the Sun's bottom row
        bytes_(f, [79 - (wheel.TOP + y + 6) for _, y in places])


if __name__ == "__main__":
    main(sys.argv[1])
