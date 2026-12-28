"""Down on the title, and the page that says how the machine works. The same in every Fortune Machine.

    python3 tests/test_how.py       (after make) under a minute

What the display chip is sent is compared with tools/how.py, dot by dot and colour by colour, on every line of the page.
Down again draws the QR code for the manual, and its squares are compared too. If zbarimg is here, it reads them.
Fire and the stick go back. The page is entered and left many times, at different moments, and every frame is 262 lines.
"""
import glob, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "kit", "tools"), os.path.join(ROOT, "tools")]
from labtest import Lab, report     # noqa: E402
import how                          # noqa: E402

SYM, = (p for p in glob.glob(os.path.join(ROOT, "build", "*.sym")) if not os.path.basename(p).startswith("."))
GRP0, GRP1, COLUP0, COLUP1 = 0x1B, 0x1C, 0x06, 0x07
PF0, PF1, PF2 = 0x0D, 0x0E, 0x0F


class How(Lab):
    def sent(self):
        """what one frame sends the display chip: [[(cycle, register, value)] for each line]"""
        out, write, m = {}, self.m.write, self.m

        def spy(addr, v):
            if not addr & 0x1080:
                out.setdefault(m.clk // 76, []).append((m.clk % 76, addr & 0x3F, v))
            write(addr, v)
        m.write = spy
        self.frame()
        del m.write
        return [w for _, w in sorted(out.items())]

    def to(self, room):
        for _ in range(40):
            if self.z("room") == room and not self.z("clearing") and self.z("nextroom") & 0x80:
                return
            self.frame()
        raise AssertionError(f"not in room {room}, but {self.z('room')}")


def squares(g):
    """the QR code, from what the display chip is sent: rows of True for dark, from the top"""
    lines = [w for w in ([(c, r, v) for c, r, v in line if r in (PF0, PF1, PF2)] for line in g.sent()) if len(w) == 6]
    assert len(lines) == 145 and {tuple((c, r) for c, r, _ in w) for w in lines} == {((7, PF0), (14, PF1), (21, PF2), (32, PF0), (42, PF1), (53, PF2))}, len(lines)
    out = []
    for k in range(0, 145, 5):
        assert all(w == lines[k] for w in lines[k:k + 5])
        v = [b for _, _, b in lines[k]]
        half = lambda a, b, c: [a >> i & 1 for i in range(4, 8)] + [b >> i & 1 for i in range(7, -1, -1)] + [c >> i & 1 for i in range(8)]
        row = half(*v[:3]) + half(*v[3:])
        out.append([bool(x) for x in row[5:34]])
        assert not any(row[:5] + row[34:])
    return out


def read(dark):
    """what a phone would make of it"""
    n = len(dark) + 8
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "code.pgm")
        with open(p, "wb") as f:
            f.write(b"P5 %d %d 255\n" % (n * 8, n * 8))
            for y in range(n * 8):
                f.write(bytes(0 if 0 <= y // 8 - 4 < n - 8 and 0 <= x // 8 - 4 < n - 8 and dark[y // 8 - 4][x // 8 - 4] else 255 for x in range(n * 8)))
        return subprocess.run(["zbarimg", "-q", "--raw", p], capture_output=True, text=True).stdout.strip()


def trips(which):
    g, out = How(SYM[:-3] + "bin", SYM), []
    page = g.sym["ROOM_HOW"]
    dots, ink = how.page(os.path.join(ROOT, "words", "how.txt"))
    strips = [[int(r[s:s + 8].replace(".", "0").replace("#", "1"), 2) for s in range(0, 96, 8)] for r in dots]
    backs = [{"fire": True}] + [{"stick": s} for s in "ULR"] + [{"reset": True}, {"select": True}]     # and from the code, down too
    g.frames(260)
    menu, whole = g.z("room"), len(g.picture())     # the title, all drawn
    for i in which:
        for _ in range(60):                         # some titles are a while in lighting up, and do not listen until then
            g.press("D")
            if g.z("room") == page or g.z("nextroom") == page:
                break
            g.frames(6)
        g.to(page)
        g.frames(1 + i % 5)
        lines = [([v for _, r, v in w if r in (GRP0, GRP1)], [(c, v) for c, r, v in w if r in (COLUP0, COLUP1)], [c for c, r, _ in w if r in (GRP0, GRP1)]) for w in g.sent()]
        lines = [x for x in lines if len(x[0]) == 6]
        assert len(lines) == 160, len(lines)
        assert len({tuple(x[2]) for x in lines[::2]}) == len({tuple(x[2]) for x in lines[1::2]}) == 1    # in step with the beam
        for y in range(80):
            even, odd = lines[y * 2], lines[y * 2 + 1]
            assert even[0] == strips[y][0::2] and odd[0] == strips[y][1::2], (y, even[0], odd[0])
            assert [v for _, v in odd[1]] == [ink[y]] * 2 and max(c for c, _ in odd[1]) < 36 and not even[1], (y, odd[1])
            if "#" in dots[y]:
                assert ink[y] == ink[y - 1]         # the colour comes halfway down a row
        assert g.z("room") == page
        g.press("D")                                # the code for the manual, and back from it to the page
        g.frames(1 + i % 3)
        dark = squares(g)
        assert dark == how.code()
        g.press(**(backs + [{"stick": "D"}])[i % 7])
        g.frames(2)
        assert g.z("room") == page and len([w for w in g.sent() if sum(r in (GRP0, GRP1) for _, r, _ in w) == 6]) == 160
        g.press(**backs[i % 6])
        g.to(menu)
        g.frames(3 + i * 7)
        assert g.z("room") == menu
    if shutil.which("zbarimg"):
        got, want = read(dark), how.qr.SITE + how.MANUAL
        out.append((got == want, f"the code reads {got}"))
    g.frames(260)
    now = len(g.picture())
    out.append((abs(now - whole) <= whole // 8 + 60, f"and the title is whole again: {now} dots lit, and {whole} before"))
    out.append((True, f"{len(which)} times to the page and back, by fire, the stick and RESET: every dot and colour of it, in step with the beam"))
    g.finish(out)
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as pool:
        report([r for part in pool.map(trips, [range(k, 18, 3) for k in range(3)]) for r in part])
