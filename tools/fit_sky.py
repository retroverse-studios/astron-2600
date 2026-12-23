"""Make tools/sky_signs.txt and tools/elements.json from the app's sky.

    node tools/sky_app.mjs build/sky.bin && python3 tools/fit_sky.py build/sky.bin

sky_signs.txt: for each body but the Sun, the days it changed sign, counted
from 1 January 1900, with a minus sign where it went back a sign.
elements.json: for each body, the numbers of the simple orbit that tools/sky.py
and the cartridge use, fitted to the app's places. An orbit here is a circle
with the Sun off its middle; the Moon is its mean place and three waves.
"""
import json, os, sys
import numpy as np
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
B = "sun moon mercury venus mars jupiter saturn uranus neptune pluto".split()
N, D, J2000 = 73049, np.pi / 180, 36524.0
# where to start: mean place, degrees a day, eccentricity, perihelion, size
START = {"sun": (280.46, .9856474, .0167, 282.9, 1), "mercury": (252.25, 4.0923344, .2056, 77.46, .3871), "venus": (181.98, 1.6021303, .0068, 131.6, .7233),
         "mars": (355.43, .5240208, .0934, 336.0, 1.5237), "jupiter": (34.35, .0830853, .0484, 14.7, 5.2026), "saturn": (50.08, .0334442, .0539, 92.6, 9.55),
         "uranus": (314.05, .0117258, .0473, 170.9, 19.2), "neptune": (304.35, .0059810, .0086, 44.9, 30.1), "pluto": (238.9, .0039757, .2488, 224.1, 39.5)}


def wrap(d):
    return (d + np.pi) % (2 * np.pi) - np.pi


def orbit(p, t):
    """Mean place, its rate, e cos and e sin of the perihelion, and the middle of the circle."""
    w, e = np.arctan2(p[3], p[2]), np.hypot(p[2], p[3])
    m = p[0] + p[1] * t - w
    a = m
    for _ in range(4):
        a = m + e * np.sin(a)
    return np.cos(a + w) - p[4], np.sin(a + w) - p[5]


def fit(f, p0, scale):
    return least_squares(f, p0, x_scale=scale, loss="soft_l1", f_scale=.02).x


def main(path):
    sky = np.fromfile(path).reshape(10, -1)
    with open(os.path.join(HERE, "sky_signs.txt"), "w") as f:
        for i, b in enumerate(B[1:], 1):
            s = (sky[i, ::2] // 30).astype(int)
            f.write(f"{b} {s[0]}\n")
            row = [str(-d if (s[d + 1] - s[d]) % 12 == 11 else d) for d in range(N) if s[d + 1] != s[d]]
            assert row[0] != "0" and all((s[d + 1] - s[d]) % 12 in (0, 1, 11) for d in range(N))
            for k in range(0, len(row), 24):
                f.write("  " + " ".join(row[k:k + 24]) + "\n")
    t, noon, s = np.arange(N, dtype=float), np.radians(sky[:, 1::2][:, :N]), slice(0, N, 7)
    out = {}
    for b, (l0, r, e, w, a) in START.items():
        i, w = B.index(b), w * D
        p0 = np.array([(l0 - r * J2000) * D, r * D, e * np.cos(w), e * np.sin(w), e * np.cos(w), e * np.sin(w), a])
        sun = orbit(out["sun"], t) if out else (0 * t, 0 * t)

        def off(p):
            x, y = orbit(p, t[s])
            return wrap(np.arctan2(y * p[6] + sun[1][s], x * p[6] + sun[0][s]) - noon[i, s])
        scale = np.array([1, 1e-4, 1, 1, 1, 1, a]) * np.maximum(abs(p0), 1e-3)
        scale[1] = 1e-4 * abs(p0[1])
        if b == "sun":              # its size means nothing by itself
            out[b] = list(fit(lambda p: off(np.append(p, 1)), p0[:6], scale[:6])) + [1.0]
        else:
            out[b] = list(fit(off, p0, scale))
    p0 = []                         # the Moon: its place, how far from its nearest point, and twice how far from the Sun
    for l0, r in ((218.316, 13.176396), (134.963, 13.064993), (595.7, 24.381498)):
        p0 += [(l0 - r * J2000) * D, r * D]

    def moon(p):
        a, m, d = (p[k] + p[k + 1] * t[s] for k in (0, 2, 4))
        return wrap(a + p[6] * np.sin(m) + p[7] * np.sin(d - m) + p[8] * np.sin(d) - noon[1, s])
    out["moon"] = list(fit(moon, np.array(p0 + [6.289 * D, 1.274 * D, .658 * D]), np.array([1, 1e-5, 1, 1e-5, 1, 1e-5, .1, .1, .1])))
    json.dump({b: [float(f"{v:.12g}") for v in out[b]] for b in B}, open(os.path.join(HERE, "elements.json"), "w"), indent=1)


main(sys.argv[1])
