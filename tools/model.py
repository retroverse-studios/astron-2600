"""The rules of the cartridge in Python: which sign the Sun was in, and where on the wheel.

The signs are the tropical zodiac's, Aries first. sun_days.txt has the day of
each month, 1900 to 2099, on which the Sun changed sign, in Universal Time. On
that day itself both signs are right, for part of the day each: a cusp.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SIGNS = ("ARIES", "TAURUS", "GEMINI", "CANCER", "LEO", "VIRGO", "LIBRA", "SCORPIO", "SAGITTARIUS", "CAPRICORN", "AQUARIUS", "PISCES")
DAYS = {}
for _l in open(os.path.join(HERE, "sun_days.txt")):
    _y, *_d = map(int, _l.split())
    DAYS[_y] = _d
FIRST = [min(DAYS[y][m] for y in DAYS) for m in range(12)]      # the earliest day in each month
assert all(DAYS[y][m] - FIRST[m] < 4 for y in DAYS for m in range(12)), "two bits a month"
STOPS = 72                              # places on the wheel, 5 degrees apart: 6 to a sign


def sun(y, m, d):
    """(sign, is it a cusp day, the stop on the wheel). On a cusp day the sign is the one it moved into."""
    new, day = (m + 9) % 12, DAYS[y][m - 1]
    if d == day:
        return new, True, new * 6
    if d > day:
        return new, False, new * 6 + 1 + (d - day - 1) // 6
    return (new - 1) % 12, False, (new * 6 - 1 - (day - d - 1) // 6) % STOPS


def packed():
    """Three bytes a year, two bits a month: January in the lowest bits of the first."""
    out = []
    for y in range(1900, 2100):
        for q in range(3):
            out.append(sum((DAYS[y][q * 4 + k] - FIRST[q * 4 + k]) << (2 * k) for k in range(4)))
    return out
