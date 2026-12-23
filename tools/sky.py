"""The Moon and the planets, by the cartridge's own sums, in the same whole numbers.

A date gives each body a sign, from the lists of days it changed (tools/
sky_signs.txt), and a place on the wheel, from an orbit worked out as the
console does it (tools/elements.json). The sign is exact. The place is rough,
so if it falls outside the sign it is moved to the sign's nearest edge.

An angle is 16 bits, 65536 to the circle. Days are counted in blocks of 16
years from 1900, as if 1900 had a 29 February: so January and February of
1900 are a day later than the rule says.
"""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
BODIES = "SUN MOON MERCURY VENUS MARS JUPITER SATURN URANUS NEPTUNE PLUTO".split()
BLOCK, BLOCKS, TURN = 5844, 13, 65536
CUM = [0, 31, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335]       # days before each month, in a leap year


def date(y, m, d):
    """(block, day in it)."""
    n = y - 1900
    k = n % 16
    day = k * 365 + (k + 3) // 4 + CUM[m - 1] + d - 1
    if k % 4 and m > 2:
        day -= 1
    if n == 0 and m < 3:
        day += 1
    return n // 16, day


# ------------------------------------------------------------------ the lists
SIGNS_AT, EVENTS = {}, {}               # the sign on 1 January 1900; [(day from then, +1 or -1)]
for _l in open(os.path.join(HERE, "sky_signs.txt")):
    if _l[0] != " ":
        _b, _s = _l.split()
        _b = _b.upper()
        SIGNS_AT[_b], EVENTS[_b] = int(_s), []
    else:
        EVENTS[_b] += [(abs(int(v)), -1 if v[0] == "-" else 1) for v in _l.split()]


def blocks(body):
    """For each block: the sign it starts in, and its [(day, +1 or -1)]."""
    out, sign, ev = [], SIGNS_AT[body], EVENTS[body]
    for b in range(BLOCKS):
        a = b * BLOCK - 1
        mine = [(d - a, s) for d, s in ev if a <= d < a + BLOCK]
        out.append((sign, mine))
        sign = (sign + sum(s for _, s in mine)) % 12
    return out


def stream(sign, events):
    """A planet's block in bytes: the sign, then days since the last change, twice, and 1 for a step back.
    127 days or more: $FE, then the days in two bytes, with $80 in the second for a step back. $FF: the end."""
    out, at = [sign], 0
    for d, s in events:
        gap = d - at
        out += [gap * 2 + (s < 0)] if gap < 127 else [0xFE, gap & 255, gap >> 8 | (s < 0) << 7]
        at = d
    return out + [0xFF]


def moon_stream(sign, events):
    """The Moon's block: the first change's day times 16, and the sign; how
    many odd days there are; the odd days; then a bit for each change after
    the first, lowest first: 0 if it came 2 days after the last, 1 if 3.
    A few times it is 1 day: then a change or two is written a day out, and the
    days that makes wrong are listed: the day, and what to add to its sign
    (+ $20, - $40), and $80 if the sign changes on that day."""
    days, odd = [d for d, _ in events], []
    for i in range(1, len(days)):
        if days[i] - days[i - 1] == 1:
            if i + 1 < len(days) and days[i + 1] - days[i] == 3:    # the second a day late
                e = days[i]
                odd += [(e, 0x80), (e + 1, 0x20)]
                days[i] += 1
                continue
            j = i - 1                       # the first a day early, with any before it that are only 2 days on
            while j and days[j] - days[j - 1] == 2:
                j -= 1
            assert days[j] - (days[j - 1] if j else 0) > 0
            for k in range(j, i):
                odd += [(days[k] - 1, 0), (days[k], 0xC0)]
                days[k] -= 1
    out = [days[0] * 16 + sign, len(odd)]
    for d, f in odd:
        out += [d & 255, d >> 8 | f]
    bits = [b - a - 2 for a, b in zip(days, days[1:])]
    assert set(bits) <= {0, 1} and days[0] < 16
    bits += [1] * (-len(bits) % 8)
    return out + [sum(v << k for k, v in enumerate(bits[i:i + 8])) for i in range(0, len(bits), 8)] + [0xFF]


def signs(body, b, n):
    """(the sign at the start of day n of block b, the step it takes that day: 0, 1 or -1), read from the bytes."""
    s = STREAMS[body][b]
    if body != "MOON":
        sign, at, k = s[0], 0, 1
        while s[k] != 0xFF:
            gap, back = s[k] >> 1, s[k] & 1
            if s[k] == 0xFE:
                gap, back = s[k + 1] | (s[k + 2] & 0x7F) << 8, s[k + 2] >> 7
                k += 2
            k += 1
            at += gap
            if at > n:
                break
            step = -1 if back else 1
            if at == n:
                return sign, step
            sign = (sign + step) % 12
        return sign, 0
    at, sign, k = s[0] >> 4, s[0] & 15, 2 + 2 * s[1]
    for v in s[k:]:                     # whole bytes, eight changes at a time
        by = 16 + bin(v).count("1")
        if at + by > n:
            break
        at, sign, k = at + by, (sign + 8) % 12, k + 1
    v = s[k]
    step = 0
    for _ in range(9):
        if at >= n:
            step = int(at == n)
            break
        at, sign, v = at + 2 + (v & 1), (sign + 1) % 12, v >> 1
    for i in range(2, 2 + 2 * s[1], 2):
        if s[i] == n & 255 and s[i + 1] & 31 == n >> 8:
            f = s[i + 1]
            return (sign + (f >> 5 & 1) - (f >> 6 & 1)) % 12, f >> 7
    return sign, step


STREAMS = {b: [(moon_stream if b == "MOON" else stream)(*x) for x in blocks(b)] for b in BODIES[1:]}

# ------------------------------------------------------------------ the sums
SINE = [round(255 * math.sin((i + .5) * math.pi / 512)) for i in range(256)]            # a quarter of the circle
ATAN = [min(255, round(256 * math.atan((i + .5) / 128) / (math.pi / 4))) for i in range(128)]      # 256 to the eighth


def units(radians):
    return radians * TURN / (2 * math.pi)


def linear(place, rate):
    """A mean place as (at block 0's start, a block's worth, a day's worth in 1/256ths)."""
    return round(units(place - rate)) % TURN, round(units(rate) * BLOCK) % TURN, round(units(rate) * 256)


ROWS, ORBITS = [], {}                   # mean places: the Sun, the Moon's three, then the planets
E = json.load(open(os.path.join(HERE, "elements.json")))
E = {k.upper(): v for k, v in E.items()}
for _b in BODIES:
    _p = E[_b]
    if _b == "MOON":
        ROWS += [linear(_p[k], _p[k + 1]) for k in (0, 2, 4)]
        WAVES = [round(units(v) * 16 / 255) for v in _p[6:]]
        continue
    _w, _e = math.atan2(_p[3], _p[2]), math.hypot(_p[2], _p[3])
    ROWS.append(linear(_p[0], _p[1]))
    # the two sizes, planet and Sun, in small whole numbers of the right ratio, as large as fit
    if _b == "SUN":
        _a, _s = 0, 0
    else:
        _far = lambda a, s: a * (1 + _e) + s * 1.02
        _a, _s = min(((a, s) for a in range(1, 127) for s in range(1, 127) if 90 < _far(a, s) < 127), key=lambda v: abs(math.log(v[0] / v[1] / _p[6])))
    _q = E["SUN"]
    ORBITS[_b] = (round(units(_w)) % TURN, round(units(_e) * 16 / 255), _a, _s,
                  round(-255 * (_a * _p[4] + _s * _q[4])), round(-255 * (_a * _p[5] + _s * _q[5])))


def sine(angle):
    """(size 0-255, is it negative)."""
    i = angle >> 6 & 255
    return SINE[255 - i if angle & 0x4000 else i], bool(angle & 0x8000)


def wave(k, angle, to):
    """to + k sines of the angle, sixteenths."""
    v, neg = sine(angle)
    v = k * v >> 4
    return (to - v if neg else to + v) % TURN


def mean(row, b, n):
    at, block, day = ROWS[row]
    return (at + b * block + (n * day >> 8)) % TURN


def swing(body, row, b, n):
    """Where on its circle a body is, as an angle at the circle's middle."""
    w, k = ORBITS[body][:2]
    m = (mean(row, b, n) - w) % TURN
    a = m
    for _ in range(4):
        a = wave(k, a, m)
    return (a + w) % TURN


def arctan(x, y):
    a, b = abs(x), abs(y)
    big, small = max(a, b), min(a, b)
    while big < 0x4000:
        big, small = big * 2, small * 2
    big, small = big >> 7, small >> 7           # 128-255
    q = min(127, small * 128 // big)
    r = ATAN[q] << 5                            # 8192 to the eighth
    if b > a:
        r = 0x4000 - r
    if x < 0:
        r = 0x8000 - r
    return (-r if y < 0 else r) % TURN


def angle(body, b, n):
    if body == "MOON":
        l, m, d = (mean(r, b, n) for r in (1, 2, 3))
        l = wave(WAVES[0], m, l)
        l = wave(WAVES[1], (d - m) % TURN, l)
        return wave(WAVES[2], d, l)
    i = BODIES.index(body)
    _, _, size, sun, x, y = ORBITS[body]
    for k, a in ((size, swing(body, i + 2, b, n)), (sun, swing("SUN", 0, b, n))):
        v, neg = sine(a)
        y += -k * v if neg else k * v
        v, neg = sine((a + 0x4000) % TURN)
        x += -k * v if neg else k * v
    assert max(abs(x), abs(y)) < 32768
    return arctan(x, y)


def body(name, y, m, d):
    """(sign at the start of the day, the step it takes that day, stop on the wheel 0-71)."""
    b, n = date(y, m, d)
    sign, step = signs(name, b, n)
    stop = angle(name, b, n) * 9 >> 13
    got = stop // 6
    if got != sign and not (step and got == (sign + step) % 12):
        stop = sign * 6 + (5 if (stop - sign * 6) % 72 < 36 else 0)
    return sign, step, stop
