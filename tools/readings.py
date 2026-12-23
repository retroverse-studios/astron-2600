"""The words for the chart: what the tradition says of each body in each sign,
in two voices. The first is a friendly stargazer, the second tells it straight.

A page is six lines of 24 cells, and an M or a W takes two (tools/font.py).
Two lines say what the body stands for, INTRO. The other four are about the
sign. The Sun, the Moon, Mercury, Venus and Mars have their own words for each
of the twelve, OWN. The five beyond them are years in a sign, and share it with
everyone of an age, so they share theirs, SHARED, where "it" is the planet.

Written new for the cartridge, from the tradition's common meanings.
pack() packs them; src/reader.inc unpacks them.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from font import cells  # noqa: E402

VOICES = ("WARM", "DRY")
OWNERS = ("SUN", "MOON", "MERCURY", "VENUS", "MARS")
WIDTH = 24

INTRO = [
    ["THE SUN IS WHO YOU ARE WITH THE CURTAIN UP.",
     "THE MOON IS YOUR HEART, AFTER DARK, IN SLIPPERS.",
     "MERCURY IS HOW YOU THINK AND TALK.",
     "VENUS IS WHAT YOU LOVE, AND HOW YOU LOVE IT.",
     "MARS IS YOUR FIRE, AND WHAT YOU COOK ON IT.",
     "JUPITER IS WHERE LUCK LIKES TO FIND YOU.",
     "SATURN IS THE TEACHER YOU THANK MUCH LATER.",
     "URANUS IS THE BOLT OUT OF A CLEAR BLUE SKY.",
     "NEPTUNE IS A DREAM YOU SHARE WITH YOUR AGE.",
     "PLUTO IS SMALL AND FAR, AND TURNS THINGS OVER."],
    ["THE SUN: WHO YOU ARE. IT IS A LARGE SUBJECT.",
     "THE MOON: HOW YOU FEEL. IT HAS NO AIR.",
     "MERCURY: HOW YOU TALK. OTHERS HAVE NOTES.",
     "VENUS: LOVE. THE PLANET IS HOTTER THAN AN OVEN.",
     "MARS: YOUR TEMPER. THE RED PART IS RUST.",
     "JUPITER: YOUR LUCK. IT IS MOSTLY GAS.",
     "SATURN: HARD WORK. IT DOES HAVE RINGS.",
     "URANUS: SURPRISES. IT IS LYING ON ITS SIDE.",
     "NEPTUNE: DREAMS. ONE VISITOR SO FAR, IN 1989.",
     "PLUTO: DEEP CHANGE. IT WAS DEMOTED IN 2006."],
]

# Aries, Taurus, Gemini, Cancer, Leo, Virgo, Libra, Scorpio, Sagittarius, Capricorn, Aquarius, Pisces
OWN = [
    {"SUN": ["YOU ARE FIRST THROUGH THE DOOR, AND YOU HOLD IT OPEN FOR THE REST OF US.",
             "YOU ARE THE OAK IN THE FIELD. PEOPLE COME TO YOU FOR SHADE, AND FOR CAKE.",
             "YOU ARE TWO PEOPLE, BOTH GOOD COMPANY. THEY FINISH EACH OTHER'S JOKES.",
             "YOU CARRY YOUR HOME WITH YOU, AND THERE IS ALWAYS ROOM IN IT FOR ONE MORE.",
             "THE ROOM WARMS UP WHEN YOU WALK IN. SAVE A LITTLE OF THAT GLOW FOR YOURSELF.",
             "YOU SEE THE LOOSE THREAD, AND YOU MEND IT BEFORE ANYONE KNOWS. I KNOW.",
             "YOU MAKE THINGS FAIR, AND YOU MAKE THEM LOVELY. THE TABLE IS SET FOR TWO.",
             "STILL WATER, AND A LANTERN FAR DOWN IN IT. FEW SEE IT. THEY NEVER FORGET.",
             "YOUR ARROW IS ALREADY IN THE AIR. YOU WILL FIND OUT WHERE IT LANDS BY RUNNING.",
             "ONE STEP, THEN ONE MORE. ONE DAY YOU TURN ROUND, AND THERE IS THE WHOLE VALLEY.",
             "YOU LIVE A LITTLE IN THE FUTURE. SEND US A POSTCARD. TELL US TO BRING A COAT.",
             "YOU HEAR THE SEA IN EVERY SHELL, AND A STORY IN EVERY STRANGER."],
     "MOON": ["YOUR FEELINGS ARRIVE LIKE FIREWORKS: LOUD, BRIGHT, AND OVER BY SUPPER.",
              "A SOFT CHAIR, A FULL PANTRY, A HAND TO HOLD. YOUR HEART KNOWS WHAT IT NEEDS.",
              "YOU TALK YOUR WAY TO WHAT YOU FEEL. RING A FRIEND. PUT THE KETTLE ON.",
              "THE MOON IS AT HOME HERE. YOU FEEL THE TIDE TURN BEFORE THE SEA DOES.",
              "YOUR HEART HAS A STAGE AND A SPOTLIGHT, AND IT CLAPS LOUDEST FOR FRIENDS.",
              "YOU SAY I LOVE YOU BY FIXING THE BICYCLE. THEY HEAR IT. TRUST ME.",
              "A CROSS WORD IN THE NEXT ROOM CAN SPOIL YOUR TEA. YOU BRING THE PEACE BACK.",
              "YOU FEEL IT ALL, RIGHT DOWN TO THE ROOTS. LET ONE PERSON HOLD THE LAMP.",
              "WHEN YOU ARE SAD, YOU NEED A HORIZON. WHEN YOU ARE HAPPY, YOU NEED TWO.",
              "YOU KEEP YOUR HEART IN A GOOD STRONG BOX. GIVE SOMEBODY THE SPARE KEY.",
              "YOU LOVE THE WHOLE WORLD. IT IS ALSO ALL RIGHT TO LOVE THE CAT BEST.",
              "YOU CRY AT WEDDINGS, FILMS AND GOOD BREAD. NEVER BE SORRY FOR IT."],
     "MERCURY": ["YOU SAY IT FIRST AND THINK OF IT SECOND, AND IT IS OFTEN RIGHT.",
                 "YOU CHEW A THOUGHT UNTIL IT IS DONE. THEN IT STAYS TRUE FOR YEARS.",
                 "AT HOME HERE, AND TALKING TO THE POSTMAN. ASK ANYTHING. IT KNOWS A BIT OF IT.",
                 "YOU REMEMBER WHAT PEOPLE SAID, AND HOW THEIR VOICE SOUNDED WHEN THEY SAID IT.",
                 "YOU TELL IT SO WELL THAT THOSE WHO WERE THERE WISH THEY HAD BEEN.",
                 "AT HOME HERE, WITH A SHARP PENCIL. YOU FIND THE ONE WORD THAT IS WRONG.",
                 "YOU CAN SEE IT FROM THEIR SIDE. THEN YOU WALK ROUND AND SEE IT FROM THE BACK.",
                 "YOU HEAR THE THING NOBODY SAID. YOU WOULD MAKE A FINE DETECTIVE.",
                 "YOU THINK IN MAPS. THE STORY WANDERS, BUT OH, THE PLACES IT GOES.",
                 "FEW WORDS, WELL BUILT. YOU COULD STAND A HOUSE ON ONE OF THEM.",
                 "YOUR MIND JUMPS A FENCE, AND THE REST OF US GO LOOKING FOR THE GATE.",
                 "YOU THINK IN PICTURES AND TUNES. HUM IT TO US. WE WILL UNDERSTAND."],
     "VENUS": ["YOU FALL IN LOVE LIKE A DIVE INTO A LAKE. IT IS COLD. IN YOU GO AGAIN.",
               "AT HOME HERE. GOOD BREAD, SOFT WOOL, SLOW DANCING, AND ALL THE TIME THERE IS.",
               "MAKE YOU LAUGH AND THEY ARE HALF WAY THERE. WRITE YOU A LETTER, AND THEY HAVE WON.",
               "YOU LOVE LIKE A LIT WINDOW ON A WET NIGHT. PEOPLE CROSS TOWN FOR IT.",
               "YOU LOVE WITH FLOWERS, SONGS AND A PARADE. LET THEM MAKE A FUSS OF YOU TOO.",
               "YOU LEARN HOW THEY TAKE THEIR TEA. THAT IS A LOVE POEM, AND YOU WRITE IT DAILY.",
               "AT HOME HERE, WITH CANDLES. YOU MAKE A PLAIN TUESDAY LOOK LIKE A PAINTING.",
               "ALL OR NOTHING, AND NEVER NOTHING. YOU LOVE LIKE THE SEA LOVES THE SHORE.",
               "LOVE IS A TICKET FOR TWO, WITH THE PLACE LEFT BLANK. BRING A GOOD WALKER.",
               "YOU LOVE SLOWLY, AND FOR GOOD. YOU ARE THERE WHEN THE SNOW COMES.",
               "FIRST A FRIEND, THEN A MYSTERY. YOU LOVE PEOPLE FOR THEIR ODD CORNERS.",
               "YOU LOVE LIKE A SONG HALF HEARD FROM A BOAT. KEEP ONE HAND ON THE RAIL."],
     "MARS": ["AT HOME HERE, WITH ITS BOOTS ON. POINT YOU AT A HILL, AND THE HILL WORRIES.",
              "SLOW TO START, AND THEN NOTHING STOPS YOU. MOUNTAINS LEARNED IT FROM YOU.",
              "YOU FIGHT WITH WORDS, AND YOU JUGGLE WHILE YOU DO IT. PICK ONE BALL.",
              "YOU ARE GENTLE, UNTIL SOMEBODY HURTS YOUR FRIENDS. THEN THERE ARE PINCERS.",
              "YOU DO IT WITH A FLOURISH. IF A THING IS WORTH DOING, IT IS WORTH A DRUM ROLL.",
              "A LIST, A CLEAN BENCH, A STEADY HAND. YOU MOVE THE WORLD ONE SCREW AT A TIME.",
              "YOU WIN BY BEING CHARMING. THEY SHAKE YOUR HAND AND THANK YOU FOR IT.",
              "A QUIET FIRE THAT NEVER GOES OUT. WHAT YOU START AT NIGHT IS DONE BY DAWN.",
              "YOU LEAP. THE NET HAS NOT LET YOU DOWN YET. WAVE TO US ON THE WAY PAST.",
              "YOU TAKE THE STAIRS, ALL OF THEM, AND YOU STILL HAVE BREATH TO SING AT THE TOP.",
              "YOU FIGHT FOR PEOPLE YOU HAVE NEVER MET. ONE DAY THEY WILL BUY YOU A PIE.",
              "YOU GO ROUND THE ROCK, AS WATER DOES. ASK THE ROCK WHO WON."]},
    {"SUN": ["YOU GO FIRST. SOMETIMES IT IS NOT A RACE. YOU WIN ANYWAY.",
             "YOU ARE NOT STUBBORN. YOU HAVE SIMPLY FINISHED CHANGING YOUR MIND.",
             "YOU KNOW A LITTLE ABOUT EVERYTHING. YOU HAVE BEGUN TO TELL US.",
             "YOU HAVE A HARD SHELL AND A DRAWER FULL OF OLD LETTERS.",
             "YOU DO NOT NEED ATTENTION. YOU HAVE JUST NEVER TRIED WITHOUT IT.",
             "YOU HAVE FOUND A MISTAKE IN THIS ALREADY. PLEASE WRITE IT DOWN.",
             "YOU WILL DECIDE SOON. YOU HAVE BEEN SAYING SO SINCE LUNCH.",
             "YOU ARE NOT SECRETIVE. YOU WOULD RATHER NOT SAY WHY.",
             "YOU TELL THE TRUTH. NOBODY HAD ASKED, BUT NOW THEY KNOW.",
             "YOU WERE BORN AGED FORTY. IT GETS EASIER FROM THERE.",
             "YOU ARE NOT LIKE OTHER PEOPLE. ONE IN TWELVE OF THEM SAYS THE SAME.",
             "YOU WERE LISTENING. YOU WERE JUST NOT LISTENING HERE."],
     "MOON": ["YOU ARE NOT ANGRY. YOU WERE, BUT THAT WAS A MINUTE AGO.",
              "YOU FEEL BETTER AFTER LUNCH. SO DOES EVERYONE. YOU ADMIT IT.",
              "YOU HAVE TWO FEELINGS ABOUT THIS, AND THEY ARE NOT SPEAKING.",
              "YOU ARE FINE. YOU SAID SO FROM UNDER THE BLANKET.",
              "YOU HAVE FEELINGS. THE BACK ROW HAS HEARD THEM.",
              "YOU WORRY IN ALPHABETICAL ORDER. IT IS VERY TIDY.",
              "YOU KEEP THE PEACE. IT WAS YOUR TURN TO CHOOSE THE FILM, THOUGH.",
              "YOU FORGIVE. THE DATE, THE TIME AND THE WEATHER ARE ON FILE.",
              "YOU DEAL WITH FEELINGS BY BOOKING A TRAIN.",
              "YOU HAVE SET ASIDE TIME FOR FEELINGS. IT IS A THURSDAY, IN MARCH.",
              "YOU HAVE STUDIED FEELINGS. YOU SAY THEY ARE VERY INTERESTING.",
              "THAT MAY NOT BE YOUR MOOD. CHECK WHO IS SITTING NEXT TO YOU."],
     "MERCURY": ["YOU FINISH OTHER PEOPLE'S SENTENCES. SOME HAD A DIFFERENT END.",
                 "YOU ARE THINKING ABOUT IT. WE CAN COME BACK ON MONDAY.",
                 "YOU HAD A POINT. IT WAS FOUR SUBJECTS AGO.",
                 "YOU REMEMBER WHAT WAS SAID IN 1994, AND WHO WAS EATING WHAT.",
                 "YOU HAVE AN OPINION. IT COMES WITH GESTURES.",
                 "YOU CORRECT MENUS. THE CHEF HAS BEEN TOLD.",
                 "ON THE ONE HAND, YES. ON THE OTHER HAND, THERE IS ANOTHER HAND.",
                 "YOU ASK ONE QUESTION. IT IS THE ONE THEY HOPED YOU WOULD NOT ASK.",
                 "YOU GIVE THE BIG PICTURE. THE TIME AND ADDRESS WERE ALSO NEEDED.",
                 "YOU SAID IT ONCE. IT WAS IN THE MINUTES.",
                 "YOUR IDEA IS AHEAD OF ITS TIME. IT IS ALSO AHEAD OF THE BUDGET.",
                 "YOU GAVE DIRECTIONS. THEY WERE BEAUTIFUL. NOBODY ARRIVED."],
     "VENUS": ["YOU LIKE THE CHASE. IT HELPS TO TELL THE OTHER PERSON.",
               "YOU HAVE GOOD TASTE. IT IS NOT CHEAP, BUT IT LASTS.",
               "YOU LIKE A CLEVER TALKER. THIS EXPLAINS SOME OF THEM.",
               "YOU SHOW LOVE WITH SOUP. THERE IS A GREAT DEAL OF SOUP.",
               "YOU LIKE TO BE ADORED. IT IS GOOD TO HAVE A HOBBY.",
               "YOU HAVE A LIST OF WHAT YOU WANT. IT HAS FOOTNOTES.",
               "YOU ARE IN LOVE WITH LOVE. LOVE HAS NOT CONFIRMED THE DATE.",
               "YOU DO NOT DO SMALL TALK. THE FIRST DATE RAN FOR NINE HOURS.",
               "YOU NEED SPACE. YOU HAVE CHOSEN QUITE A LOT OF IT.",
               "YOU CHECKED THE REFERENCES. THEN YOU WERE ROMANTIC.",
               "YOU SAID YOU WERE JUST FRIENDS. YOU MEANT IT KINDLY. IT DID NOT HELP.",
               "YOU SAW THE GOOD IN THEM. SOMEBODY HAD TO GO AND LOOK."],
     "MARS": ["YOU ACT AT ONCE. THE INSTRUCTIONS WERE ON THE OTHER SIDE.",
              "YOU CANNOT BE HURRIED. PEOPLE HAVE TRIED. THEY ARE OLDER NOW.",
              "YOU HAVE STARTED SEVEN THINGS. THIS IS THE EIGHTH.",
              "YOU ARE NOT CROSS. YOU ARE JUST PUTTING THE PLATES AWAY LOUDLY.",
              "YOU WILL DO THE DISHES IF SOMEBODY WATCHES.",
              "YOU DID IT AGAIN, PROPERLY, AFTER THEY HAD GONE HOME.",
              "YOU HATE A FIGHT. YOU HAVE ARGUED THIS POINT FOR AN HOUR.",
              "YOU HAVE A PLAN. YOU SMILED WHEN YOU SAID IT. PEOPLE LEFT.",
              "YOU AIM HIGH. THE SHED WAS IN THE WAY.",
              "YOU RELAXED ONCE, FOR PRACTICE. YOU HAVE THE CERTIFICATE.",
              "YOU BROKE THE RULE ON PRINCIPLE. IT WAS A RULE ABOUT BINS.",
              "YOU WERE GOING TO DO IT. THEN THERE WAS A CLOUD."]},
]

SHARED = [
    ["IN ARIES IT RUNS AHEAD, THEN TURNS AND WAVES FOR YOU TO CATCH UP.",
     "IN TAURUS IT PLANTS A TREE, AND STAYS TO SEE IT FLOWER.",
     "IN GEMINI IT ARRIVES AS NEWS, A LETTER, OR A STRANGER ON A TRAIN.",
     "IN CANCER IT COMES IN BY THE KITCHEN DOOR AND STAYS FOR SUPPER.",
     "IN LEO IT WEARS GOLD AND BRINGS A BAND. STAND WHERE IT CAN SEE YOU.",
     "IN VIRGO IT HIDES IN SMALL JOBS DONE WELL. LOOK CLOSELY. THERE IT IS.",
     "IN LIBRA IT COMES IN TWO HALVES. SOMEONE ELSE IS HOLDING THE OTHER.",
     "IN SCORPIO IT DIGS DEEP, AND COMES UP WITH TREASURE AND SOME MUD.",
     "IN SAGITTARIUS IT IS OVER THE NEXT HILL. PACK A LUNCH AND GO AND SEE.",
     "IN CAPRICORN IT CLIMBS SLOWLY, AND THE VIEW IS WORTH THE WAIT.",
     "IN AQUARIUS IT HAS A NEW IDEA, AND WANTS EVERYONE TO HAVE ONE TOO.",
     "IN PISCES IT COMES BY WATER, BY MUSIC, OR IN THE MIDDLE OF A NAP."],
    ["IN ARIES IT IS EARLY. NOBODY ELSE IS READY.",
     "IN TAURUS IT IS SLOW. WE ARE TOLD THIS IS ON PURPOSE.",
     "IN GEMINI IT KEEPS CHANGING THE SUBJECT.",
     "IN CANCER IT STAYS AT HOME. THERE IS A LOT TO BE SAID FOR THAT.",
     "IN LEO IT WOULD LIKE YOU TO NOTICE. YOU NEED NOT SAY ANYTHING.",
     "IN VIRGO IT HAS READ THE SMALL PRINT. IT HAS SOME QUESTIONS.",
     "IN LIBRA IT CAN SEE BOTH SIDES. THIS TAKES ALL AFTERNOON.",
     "IN SCORPIO IT KNOWS SOMETHING. IT WILL NOT SAY WHAT.",
     "IN SAGITTARIUS IT HAS GONE OUT. THERE IS NO NOTE.",
     "IN CAPRICORN IT IS AT WORK. PLEASE LEAVE A MESSAGE.",
     "IN AQUARIUS IT HAS A THEORY. THERE ARE DIAGRAMS.",
     "IN PISCES IT HAS FORGOTTEN WHAT IT CAME IN FOR."],
]


def wrap(text, most, least=1):
    """The lines of a piece of a page, as the reader sees them."""
    out = [""]
    for word in text.split():
        longer = (out[-1] + " " + word).strip()
        if len(cells(longer)) <= WIDTH:
            out[-1] = longer
        else:
            out.append(word)
    assert least <= len(out) <= most and all(len(cells(x)) <= WIDTH for x in out), (len(out), text)
    return out


def groups():
    """Fourteen lists of pieces, each a list of lines: for each voice the openings, the five bodies' own, and the shared."""
    out = []
    for v in range(2):
        out.append([wrap(t, 2, 2) for t in INTRO[v]])
        out += [[wrap(t, 4) for t in OWN[v][b]] for b in OWNERS]
        out.append([wrap(t, 4) for t in SHARED[v]])
    assert [len(g) for g in out] == [10, 12, 12, 12, 12, 12, 12] * 2
    return out


def page(voice, body, sign):
    """A page's six lines: body 0-9, sign 0-11."""
    g = groups()[voice * 7:][:7]
    lines = g[0][body] + g[1 + min(body, 5)][sign]
    return lines + [""] * (6 - len(lines))


# ---------------------------------------------------------------- packing
# 0 is the full stop that ends every piece, and 1 ends a line. The next codes are the characters in use, and the
# rest are pairs of codes, which may be pairs themselves.
def pack(gs=None):
    """(the characters, the pairs, the fourteen groups, each a list of pieces as bytes: a length first)"""
    gs = [["\n".join(p) for p in g] for g in gs or groups()]
    assert all(p[-1] == "." for g in gs for p in g)
    gs = [[cells(p[:-1]) for p in g] for g in gs]
    chars = sorted({c for g in gs for p in g for c in p} - {"\n"})
    code = {"\n": 1, **{c: i + 2 for i, c in enumerate(chars)}}
    todo = [[code[c] for c in p] for g in gs for p in g]
    first, pairs = len(chars) + 2, []
    for new in range(first, 256):
        count = {}
        for x in todo:
            i = 0
            while i < len(x) - 1:
                p = (x[i], x[i + 1])
                if 1 not in p:
                    count[p] = count.get(p, 0) + 1
                    i += p[0] == p[1]
                i += 1
        best = max(count, key=lambda p: (count[p], p))
        if count[best] < 4:                     # it costs two bytes itself
            break
        pairs.append(best)
        for k, x in enumerate(todo):
            out, i = [], 0
            while i < len(x):
                if tuple(x[i:i + 2]) == best:
                    out.append(new)
                    i += 2
                else:
                    out.append(x[i])
                    i += 1
            todo[k] = out
    it = iter(todo)
    packed = [[[len(x) + 1] + x + [0] for _ in g for x in [next(it)]] for g in gs]
    return chars, pairs, packed


if __name__ == "__main__":
    chars, pairs, packed = pack()
    text = sum(len(cells(" ".join(p))) for g in groups() for p in g)
    print(len(chars), "characters,", len(pairs), "pairs,", sum(len(x) for g in packed for x in g), "bytes in groups of", [sum(map(len, g)) for g in packed], "from", text)
