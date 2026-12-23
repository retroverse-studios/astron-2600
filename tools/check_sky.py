"""Hold tools/sky.py against the app, every body on every day.

    node tools/sky_app.mjs build/sky.bin && python3 tools/check_sky.py build/sky.bin
"""
import datetime, sys
import numpy as np
import sky

a = np.fromfile(sys.argv[1]).reshape(10, -1)
bad = 0
days = [datetime.date(1900, 1, 1) + datetime.timedelta(n) for n in range(73049)]
for i, b in enumerate(sky.BODIES[1:], 1):
    s = (a[i, ::2] // 30).astype(int)
    noon = a[i, 1::2]
    far, wrong, ang = {}, 0, 0
    for n, d in enumerate(days):
        sign, step, stop = sky.body(b, d.year, d.month, d.day)
        wrong += sign != s[n] or (sign + step) % 12 != s[n + 1]
        k = int(abs((stop - noon[n] // 5 + 36) % 72 - 36))
        far[k] = far.get(k, 0) + 1
        if n % 7 == 0:
            blk = sky.date(d.year, d.month, d.day)
            ang = max(ang, abs((sky.angle(b, *blk) * 360 / 65536 - noon[n] + 180) % 360 - 180))
    bad += wrong + sum(v for k, v in far.items() if k > 1)
    print(f"{b:8} wrong signs {wrong}; places out by 0, 1, 2 stops of 5 degrees: {far.get(0, 0)}, {far.get(1, 0)}, {sum(v for k, v in far.items() if k > 1)}; the sum at most {ang:.1f} degrees out")
print("ALL AS THE APP HAS THEM" if not bad else f"{bad} WRONG")
sys.exit(bool(bad))
