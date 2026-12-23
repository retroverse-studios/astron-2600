"""Two people compared: the words, and what the cartridge should draw.

    python3 tools/pairs.py OUT.png [YEAR MONTH DAY YEAR MONTH DAY]      pictures to look at

Five bodies of yours are set beside the same five of a friend's: the Sun, the
Moon, Mercury, Venus and Mars. What the tradition asks of each pair is how far
apart their signs are, nought to six round the wheel. Each distance has a name
and a colour here, RELATIONS, and each body has a piece for each, in two
voices. A sixth view has all five lines at once, and a page that counts them.

The sign is the one a body's place falls in, at noon: its stop on the wheel, by sixes.
src/pairs.inc draws the wheel and src/pairpage.inc the page.
"""
import math, sys

import chart
from model import SIGNS

NAMES = ("THE SUN", "THE MOON", "MERCURY", "VENUS", "MARS")
# The name of each distance, its colour, and its kind: easy, sparks or odd.
RELATIONS = [("TWINS", 0x10, 0), ("NEIGHBOURS", 0xA0, 2), ("GOOD FRIENDS", 0xC0, 0), ("SPARKS", 0x40, 1),
             ("IN TUNE", 0x90, 0), ("A PUZZLE", 0x60, 2), ("OPPOSITES", 0x20, 1)]
# The page about all five: three or more of a kind, or none.
TOTALS = [("GOOD WEATHER", 0x90), ("FIREWORKS", 0x40), ("LONG TALKS", 0x60), ("A BIT OF ALL", 0x10)]
VIEWS = 6
LINE_R = 14                             # where a pair's line ends,
WEB_R = (25, 24, 23, 22, 21)            # and the five lines', each its own, so that no two are the same
WEB_WORDS = ["THE FIVE TOGETHER", "STICK: LOOK ROUND IT", "FIRE: READ ABOUT IT", "HOLD FIRE: WHAT NEXT?"]
PAGE_HELP = ["UP, DOWN: SAY IT PLAIN", "LEFT, RIGHT: NEXT PAIR", "FIRE: BACK TO THE WHEEL", "HOLD FIRE: WHAT NEXT?", "UP, DOWN: SAY IT KINDLY"]
TALLY = "EASY 0  SPARKS 0  ODD 0"
TALLY_AT = (5, 15, 22)

# For each body, a piece for each distance in turn, from the same sign to the one across.
WORDS = [
    [["TWO LAMPS IN ONE WINDOW. YOU KNOW EACH OTHER ON SIGHT, AND LAUGH AT THE SAME BIT.",
      "YOU LIVE NEXT DOOR ON THE WHEEL. ONE LENDS THE SUGAR, THE OTHER BRINGS THE NEWS.",
      "YOU WARM EACH OTHER WITHOUT TRYING. LEAVE THE GATE OPEN.",
      "YOU STRIKE SPARKS. STAND BACK A LITTLE, AND THEY LIGHT THE WHOLE STREET.",
      "THE SAME TUNE IN TWO VOICES. YOU COULD WALK ALL DAY AND NEVER ASK THE WAY.",
      "YOU ARE A RIDDLE TO EACH OTHER. THE BEST FRIENDS ARE NEVER QUITE SOLVED.",
      "YOU STAND ACROSS THE WHEEL, FACE TO FACE. EACH SEES WHAT THE OTHER CANNOT."],
     ["YOU FEEL THE SAME RAIN AT THE SAME TIME. SHARE THE UMBRELLA.",
      "ONE HEART IS A STEP AHEAD OF THE OTHER. HOLD HANDS ON THE STAIRS.",
      "A KIND WORD GOES A LONG WAY BETWEEN YOU, AND IT COMES BACK WITH CAKE.",
      "ONE WANTS TO TALK, ONE WANTS A BATH. DO BOTH, IN EITHER ORDER.",
      "YOU CAN SIT IN ONE ROOM AND SAY NOTHING, AND BOTH FEEL BETTER.",
      "YOUR HEARTS SPEAK TWO LANGUAGES. LEARN TO SAY TEA IN THE OTHER ONE.",
      "WHEN ONE TIDE IS OUT THE OTHER IS IN. BETWEEN YOU THERE IS ALWAYS SEA."],
     ["YOU START THE SAME SENTENCE TOGETHER. LET ONE OF YOU FINISH IT.",
      "ONE THINKS IT, THE NEXT ONE SAYS IT. PASS NOTES.",
      "THE TALK RUNS ON LIKE A BROOK. SOMEBODY SHOULD WATCH THE CLOCK.",
      "YOU ARGUE WELL. GO ON UNTIL ONE OF YOU LAUGHS. IT IS NEVER LONG.",
      "HALF A WORD WILL DO. THE OTHER HALF IS ALREADY ON ITS WAY.",
      "YOU MEAN THE SAME THING AND SAY IT INSIDE OUT. DRAW A PICTURE.",
      "TWO ENDS OF ONE STORY. TELL IT TOGETHER, AND IT HAS A MIDDLE."],
     ["YOU LOVE THE SAME THINGS. BUY TWO, OR LEARN TO SHARE.",
      "WHAT ONE LIKES TODAY THE OTHER WILL LIKE BY SPRING. BE PATIENT.",
      "YOU PICK GOOD PRESENTS FOR EACH OTHER. THE PAPER IS NICE AS WELL.",
      "ONE LOVES RED, ONE LOVES BLUE. PAINT THE DOOR PURPLE AND BE PROUD.",
      "THE SAME SONG MAKES YOU BOTH GO QUIET. SAVE EACH OTHER A SEAT.",
      "YOU WILL NEVER SEE WHAT THEY SEE IN IT. GO ALONG, AND WATCH THEIR FACE.",
      "EACH OF YOU LOVES WHAT THE OTHER FORGOT TO TRY. SWAP PLATES."],
     ["TWO ENGINES, ONE ROAD. AGREE ON WHO STEERS, AND NOTHING WILL STOP YOU.",
      "ONE SETS OFF, THE OTHER LOCKS THE DOOR. IT WORKS OUT WELL.",
      "ONE PUSHES, ONE PULLS, AND THE PIANO IS UPSTAIRS BY NOON.",
      "YOU BOTH WANT TO LEAD THE DANCE. TAKE TURNS, AND MIND THE TOES.",
      "YOU MOVE LIKE TWO OARS OF ONE BOAT. PICK AN ISLAND AND GO.",
      "ONE RUNS, ONE STROLLS. YOU MEET AT THE TOP WITH TWO GOOD STORIES.",
      "YOU PULL OPPOSITE WAYS. THAT IS HOW A TENT STAYS UP."]],
    [["YOU ARE VERY ALIKE. YOU HAVE BOTH POINTED THIS OUT.",
      "YOU HAVE LITTLE IN COMMON BUT A FENCE. IT IS A GOOD FENCE.",
      "YOU GET ON. THERE IS NOTHING TO REPORT.",
      "YOU DISAGREE. YOU ARRANGE TO MEET AND DO IT AGAIN.",
      "YOU AGREE ON EVERYTHING. CHECK THAT ONE OF YOU IS AWAKE.",
      "YOU DO NOT UNDERSTAND EACH OTHER. NEITHER OF YOU HAS SAID SO.",
      "YOU ARE OPPOSITES. ONE OF YOU HAS THE KEYS. IT IS NOT YOU."],
     ["YOU ARE UPSET AT THE SAME TIME. NOBODY IS LEFT TO MAKE THE TEA.",
      "THEY WERE UPSET YESTERDAY. YOU HAVE JUST BEGUN.",
      "YOU ARE KIND TO EACH OTHER. IT IS QUITE SUSPICIOUS.",
      "ONE OF YOU IS FINE. THE OTHER IS ALSO FINE. LEAVE THE ROOM.",
      "YOU NEED NO WORDS. YOU SHOULD STILL ANSWER THE PHONE.",
      "THEY CRIED AT THE FILM. YOU ASKED HOW IT WAS LIT.",
      "ONE FEELS TOO MUCH, ONE TOO LITTLE. THE AVERAGE IS NORMAL."],
     ["YOU BOTH TALK. A THIRD PERSON IS NEEDED TO LISTEN.",
      "THEY HAVE NOT FINISHED. YOU HAVE ALREADY REPLIED.",
      "YOU TALK EASILY. THE BILL CAME AN HOUR AGO.",
      "YOU ARE BOTH RIGHT. IT HAS TAKEN ALL EVENING.",
      "YOU FINISH EACH OTHER'S CROSSWORDS. THIS IS NOT ALWAYS WELCOME.",
      "YOU SAID SEVEN. THEY HEARD ELEVEN. THE TRAIN LEFT AT NINE.",
      "YOU SEE BOTH SIDES. YOU HAVE ONE EACH."],
     ["YOU HAVE THE SAME TASTE. YOU ARE WEARING THE SAME COAT.",
      "THEY LIKED IT FIRST. YOU WILL NOT HEAR THE END OF THIS.",
      "YOU LIKE THE SAME CAFE. YOU LIKE THE SAME TABLE.",
      "YOU HATE THEIR CURTAINS. THEY KNOW. IT WAS YOUR FACE.",
      "YOU BOTH LOVE IT. NOBODY HAS ASKED WHAT IT COSTS.",
      "THEY LIKE JAZZ. YOU HAVE BEEN VERY BRAVE.",
      "THEY EAT THE OLIVES. YOU DO NOT. THIS IS A SOUND BASIS."],
     ["YOU BOTH WANT TO DRIVE. THERE IS ONE WHEEL.",
      "THEY ARE READY. YOU ARE LOOKING FOR A SHOE.",
      "YOU WORK WELL TOGETHER. PEOPLE KEEP ASKING YOU TO MOVE A SOFA.",
      "YOU BUILT THE SHELF. YOU ARE NOT YET SPEAKING. IT IS STRAIGHT.",
      "YOU GET THINGS DONE. SOME OF THEM WERE ASKED FOR.",
      "ONE HAS A PLAN. THE OTHER HAS A HAMMER.",
      "ONE PUSHED, ONE PULLED. THE DOOR SAID SLIDE."]],
]
TOTAL_WORDS = [
    ["YOU TWO ARE EASY COMPANY. PACK A BASKET. THE SUN WILL COME OUT.",
     "PLENTY OF SPARKS. KEEP A BUCKET BY YOU, AND ENJOY THE SHOW.",
     "YOU PUZZLE EACH OTHER. THAT IS WORTH A HUNDRED LONG WALKS.",
     "A LITTLE OF EVERYTHING, LIKE A GOOD SOUP. YOU TWO WILL NEVER BE BORED."],
    ["YOU GET ON WELL. YOU DID NOT NEED A CARTRIDGE FOR THIS.",
     "THERE WILL BE ARGUMENTS. BRING SNACKS.",
     "YOU FIND EACH OTHER ODD. BOTH OF YOU ARE CORRECT.",
     "THE RESULT IS MIXED. SO IS EVERYBODY."],
]


def relation(a, b):
    """The distance between two stops, by their signs."""
    d = (b // 6 - a // 6) % 12
    return min(d, 12 - d)


def total(mine, their):
    """How many are easy, sparks and odd, and which page that makes."""
    kinds = [RELATIONS[relation(a, b)][2] for a, b in zip(mine, their)]
    n = [kinds.count(k) for k in range(3)]
    return n, next((k for k in range(3) if n[k] >= 3), 3)


def pieces():
    """All 78, as the cartridge counts them: a voice's five by seven, then its four."""
    return [t for v in range(2) for t in [t for b in WORDS[v] for t in b] + TOTAL_WORDS[v]]


def page(view, voice, mine, their):
    """(the top line, the big name, six lines, the hue, the two signs or None)"""
    from readings import wrap
    if view < 5:
        r = relation(mine[view], their[view])
        a, b = mine[view] // 6, their[view] // 6
        name, hue, _ = RELATIONS[r]
        first, text, signs = ["YOURS:  " + SIGNS[a], "THEIRS: " + SIGNS[b]], WORDS[voice][view][r], (a, b)
        top = "YOU TWO: " + NAMES[view]
    else:
        n, k = total(mine, their)
        name, hue = TOTALS[k]
        t = list(TALLY)
        for at, c in zip(TALLY_AT, n):
            t[at] = str(c)
        first, text, signs, top = ["".join(t), ""], TOTAL_WORDS[voice][k], None, "YOU TWO, ALL TOGETHER"
    lines = first + wrap(text, 4)
    return top, name, lines + [""] * (6 - len(lines)), hue, signs


# ---------------------------------------------------------------- the wheel
def end(r, stop):
    """A line's end: x, and the row of the chart."""
    a = chart.cosines(r)
    return chart.CX + a[stop], chart.CY + a[(stop + 18) % 72]


def line(g, r, a, b):
    """Turn over the dots from stop a to stop b, r out."""
    (x, y), (x2, y2) = end(r, a), end(r, b)
    dx, dy = abs(x2 - x), abs(y2 - y)
    sx, sy = 1 if x2 >= x else -1, 1 if y2 >= y else -1
    major, minor = max(dx, dy), min(dx, dy)
    err = major >> 1
    for _ in range(major + 1):
        g[y][x] ^= True
        err -= minor
        slip = err < 0
        if slip:
            err += major
        if dx >= dy:
            x += sx
            y += sy * slip
        else:
            y += sy
            x += sx * slip


def drawn(view, mine, their):
    """The wheel in one view: a pair and its line, or all five lines."""
    g = chart.base()
    if view == 5:
        for r, a, b in zip(WEB_R, mine, their):
            line(g, r, a, b)
        return g
    a, b = mine[view], their[view]
    (x, y), (x2, y2) = chart.corner(0, a), chart.corner(0, b)
    apart = abs(x - x2) > 7 or abs(y - y2) > 6
    if not apart:                               # no room side by side: the friend's goes to the middle, with no line
        x2, y2 = chart.corner(2, b)
    for cx, cy in ((x, y), (x2, y2)):
        for r, row in enumerate(chart.PICS[chart.BODIES[view]]):
            for c, v in enumerate(row):
                g[cy - chart.TOP + r][cx + c] ^= v == "#"
    if apart:
        line(g, LINE_R, a, b)
    return g


if __name__ == "__main__":
    from PIL import Image
    v = list(map(int, sys.argv[2:])) or [1962, 2, 4, 1987, 7, 14]
    mine, their = ([s for _, _, s in chart.sky(*d)][:5] for d in (v[:3], v[3:]))
    im = Image.new("RGB", (300, 150))
    for n in range(6):
        for y, row in enumerate(drawn(n, mine, their)):
            for x, d in enumerate(row):
                if d:
                    im.putpixel((n % 3 * 100 + x, n // 3 * 76 + y), (255, 230, 150))
    im.resize((1500, 750), 0).save(sys.argv[1])
    for n in range(6):
        print(*page(n, n % 2, mine, their), sep="\n  ")
