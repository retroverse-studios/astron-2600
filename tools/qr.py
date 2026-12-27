"""The QR code that carries a report to the web, as src/qr.inc draws it.

    python3 tools/qr.py YYYYMMDD[YYYYMMDD]          print it

Two versions of the standard: 3 (29 by 29) for ASTRON and 4 (33 by 33) for
NUMERON, both with correction level M and one mask, always the same. The link is
in three pieces: the site in capitals, which pack small, then # and then the
date, scrambled. What is after a # is never sent to the web server.

The console keeps the finished code of an empty message, and turns over one
square for each 1 in the data. PATH says which square each bit belongs to, in
the order the console makes them: a block's data, then its correction bytes.
"""
import os, sys

MASK = 0
SIZES = {3: (29, 22, (44,), 26), 4: (33, 26, (32, 32), 18)}   # across, the small eye, data bytes in each block, correction bytes
ALNUM = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:"

EXP = [1]
for _ in range(254):
    v = EXP[-1] << 1
    EXP.append(v ^ 0x11D if v > 255 else v)
LOG = [0] * 256
for _i, _v in enumerate(EXP):
    LOG[_v] = _i
EXP.append(1)


def mul(a, b):
    return EXP[(LOG[a] + LOG[b]) % 255] if a and b else 0


def generator(n):
    """Its coefficients after the leading 1, highest first."""
    g = [1]
    for i in range(n):
        g = [a ^ mul(b, EXP[i]) for a, b in zip(g + [0], [0] + g)]
    return g[1:]


def correction(data, n):
    g, r = generator(n), [0] * n
    for d in data:
        f = d ^ r[0]
        r = [a ^ mul(f, c) for a, c in zip(r[1:] + [0], g)]
    return r


# ------------------------------------------------------------------ the bits
def number(n, bits):
    return f"{n:0{bits}b}"


def alnum(s):
    out = "0010" + number(len(s), 9)
    for i in range(0, len(s), 2):
        p = [ALNUM.index(c) for c in s[i:i + 2]]
        out += number(p[0] * 45 + p[1], 11) if len(p) == 2 else number(p[0], 6)
    return out


def octets(s):
    return "0100" + number(len(s), 8) + "".join(number(ord(c), 8) for c in s)


def digits(s):
    out = "0001" + number(len(s), 10)
    for i in range(0, len(s), 3):
        out += number(int(s[i:i + 3]), (0, 4, 7, 10)[len(s[i:i + 3])])
    return out


def data(bits, size):
    """The message as bytes, filled up as the standard says."""
    bits += "0" * min(4, size * 8 - len(bits))
    assert len(bits) <= size * 8, "too long for this code"
    bits += "0" * (-len(bits) % 8)
    out = [int(bits[i:i + 8], 2) for i in range(0, len(bits), 8)]
    return out + [(0xEC, 0x11)[i % 2] for i in range(size - len(out))]


# ------------------------------------------------------------------ the scrambling
def scramble(plain, key, n):
    """Three symbols picked by chance, and then each one with the scrambled one
    before it and the one three before added, in arithmetic that goes round at n.
    The way back is public, so this keeps a link from being read at a glance. It
    is not a lock: whoever has the link can open it."""
    out = [k % n for k in key]
    for v in plain:
        out.append((v + out[-1] + out[-3]) % n)
    return out


def unscramble(c, n):
    return [(c[i] - c[i - 1] - c[i - 3]) % n for i in range(3, len(c))]


def bits_of(version, strips):
    """The message's bits, from the six strips of a finished code."""
    _, _, blocks, ec = SIZES[version]
    n, p, out = SIZES[version][0], path(version), []
    for b, size in enumerate(blocks):
        at = sum(blocks[:b]) + b * ec
        for spots in p[at:at + size]:
            for r, c in spots:
                k, bit = strip(version, c)
                out.append(str(int(bool(strips[k * n + n - 1 - r] & bit) ^ ((r + c) % 2 == 0))))
    return "".join(out)


# ------------------------------------------------------------------ the squares
def frame(version):
    """The squares every code of this size has: {(row, column): dark}, the mask's own mark among them."""
    n, eye, _, _ = SIZES[version]
    g = {}
    for r0, c0 in ((0, 0), (0, n - 7), (n - 7, 0)):
        for r in range(-1, 8):
            for c in range(-1, 8):
                if 0 <= r0 + r < n and 0 <= c0 + c < n:
                    g[r0 + r, c0 + c] = 0 <= r < 7 and 0 <= c < 7 and max(abs(r - 3), abs(c - 3)) != 2
    for r in range(-2, 3):
        for c in range(-2, 3):
            g[eye + r, eye + c] = max(abs(r), abs(c)) != 1
    for i in range(8, n - 8):
        g[6, i] = g[i, 6] = i % 2 == 0
    f = v = (0b00 << 3) | MASK                  # level M is 00
    for _ in range(10):
        v = v << 1 ^ (0x537 if v & 0x200 else 0)
    f = (f << 10 | v) ^ 0x5412
    a = [(8, c) for c in (0, 1, 2, 3, 4, 5, 7, 8)] + [(r, 8) for r in (7, 5, 4, 3, 2, 1, 0)]
    b = [(r, 8) for r in range(n - 1, n - 8, -1)] + [(8, c) for c in range(n - 8, n)]
    for spots in (a, b):
        for i, at in enumerate(spots):
            g[at] = bool(f >> (14 - i) & 1)
    g[n - 8, 8] = True
    return g


def squares(version):
    """The free squares, in the standard's order."""
    n, used, out, up = SIZES[version][0], frame(version), [], True
    for right in range(n - 1, 0, -2):
        c = right if right > 6 else right - 1
        for r in range(n - 1, -1, -1) if up else range(n):
            out += [(r, k) for k in (c, c - 1) if (r, k) not in used]
        up = not up
    return out


def path(version):
    """For each byte in the console's order, its eight squares."""
    _, _, blocks, ec = SIZES[version]
    s, order = squares(version), []
    for b in range(len(blocks)):
        order += [i * len(blocks) + b for i in range(blocks[b])]
        order += [sum(blocks) + i * len(blocks) + b for i in range(ec)]
    return [s[i * 8:i * 8 + 8] for i in order]


def empty(version):
    """The code whose bits are all 0: the frame, and the mask."""
    g = frame(version)
    return g | {(r, c): (r + c) % 2 == 0 for r, c in squares(version)}


def code(version, bits):
    _, _, blocks, ec = SIZES[version]
    g, p, d = empty(version), iter(path(version)), data(bits, sum(blocks))
    for size in blocks:
        block, d = d[:size], d[size:]
        for byte, spots in zip(block + correction(block, ec), p):
            for i, at in enumerate(spots):
                g[at] ^= bool(byte >> (7 - i) & 1)
    n = SIZES[version][0]
    return [[g[r, c] for c in range(n)] for r in range(n)]


# ------------------------------------------------------------------ the console's tables
def strip(version, column):
    """Which of the playfield's six bytes a column is in, and its bit there."""
    x = column + (40 - SIZES[version][0]) // 2
    side, x = divmod(x, 20)
    k, bit = (0, 0x10 << x) if x < 4 else (1, 0x80 >> (x - 4)) if x < 12 else (2, 1 << (x - 12))
    return side * 3 + k, bit


def picture(version, g):
    """The six strips, each from the bottom row up."""
    n = SIZES[version][0]
    out = [0] * (6 * n)
    for r in range(n):
        for c in range(n):
            if g[r][c]:
                k, bit = strip(version, c)
                out[k * n + n - 1 - r] |= bit
    return out


def write(out, version, fixed, var_at, var_len):
    """What changes is var_len bytes, from the one the fixed bits end in. The tables:
    qr_base.inc, for the slice of src/qr.inc, and qr_path.inc, for a slice of its own."""
    n, _, blocks, ec = SIZES[version]
    size = sum(blocks)
    e = empty(version)
    whole = fixed[:len(fixed) // 8 * 8]
    assert var_at == len(whole) // 8
    first = [int(whole[i:i + 8], 2) for i in range(0, len(whole), 8)] + [0] * var_len
    first += [(0xEC, 0x11)[i % 2] for i in range(size - len(first))]
    with open(os.path.join(out, "qr_base.inc"), "w") as f:
        f.write("; made by tools/qr.py. Do not edit.\n")
        f.write(f"QR_N = {n}\nQR_VAR = {var_at}\nQR_VARS = {var_len}\nQR_VAR_BITS = {len(fixed) % 8}\nQR_VAR_HEAD = {int(fixed[len(fixed) // 8 * 8:] or "0", 2)}\nQR_BLOCK = {blocks[0]}\nQR_EC = {ec}\nQR_BYTES = {size + ec * len(blocks)}\n")
        for name, t in (("QrBase", picture(version, [[e[r, c] for c in range(n)] for r in range(n)])), ("QrData", first),
                        ("QrGen", [LOG[v] for v in generator(ec)])):
            f.write(name + "\n")
            bytes_(f, t)
    with open(os.path.join(out, "qr_logs.inc"), "w") as f:
        f.write("; made by tools/qr.py. Do not edit.\nQrExp\n")
        bytes_(f, EXP)
        f.write("QrLog\n")
        bytes_(f, LOG)
    where, bit = [], []
    for spots in path(version):
        for r, c in spots:
            k, b = strip(version, c)
            where.append(k * n + n - 1 - r)
            bit.append(b)
    with open(os.path.join(out, "qr_path.inc"), "w") as f:
        f.write("; made by tools/qr.py. Do not edit.\nQrWhere\n")
        bytes_(f, where)
        f.write("QrBit\n")
        bytes_(f, bit)


def bytes_(f, data):
    for i in range(0, len(data), 16):
        f.write("        .byte " + ",".join(str(b) for b in data[i:i + 16]) + "\n")


# ------------------------------------------------------------------ ASTRON's own
SITE = "HTTPS://ASTRON-2600.RETROVERSE.STUDIO/"
VERSION = 3
FIXED = alnum(SITE) + octets("#")


def tables(out):
    write(out, VERSION, FIXED, len(FIXED) // 8, sum(SIZES[VERSION][2]) - len(FIXED) // 8)


def message(dates, key=(0, 0, 0)):
    """dates: YYYYMMDD, once or twice."""
    return "".join(str(v) for v in scramble([int(c) for c in dates], key, 10))


def unpack(text):
    return "".join(str(v) for v in unscramble([int(c) for c in text], 10))


def read(strips):
    """What a finished code says after the #."""
    b = bits_of(VERSION, strips)
    assert b.startswith(FIXED + "0001"), "not this site's"
    at, out = len(FIXED) + 14, ""
    left = int(b[at - 10:at], 2)
    while left:
        n = min(left, 3)
        out, at, left = out + f"{int(b[at:at + (0, 4, 7, 10)[n]], 2):0{n}d}", at + (0, 4, 7, 10)[n], left - n
    return out


def link(dates, key=(0, 0, 0)):
    return SITE + "#" + message(dates, key)


def astron(text):
    """The code that says this after the #."""
    return code(VERSION, FIXED + digits(text))


if __name__ == "__main__":
    for row in astron(message(sys.argv[1], os.urandom(3))):
        print("".join("##" if v else "  " for v in row))
