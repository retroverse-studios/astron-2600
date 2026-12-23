"""The web page's tab icon: the sign of Leo in dots.

    python3 tools/site_art.py        writes site/assets/icon.svg
"""
import os
from wheel import GLYPHS

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site", "assets")


def runs(g, dx=0, dy=0):
    """A path that covers the lit dots, a run at a time."""
    d = []
    for y, row in enumerate(g):
        x = 0
        while x < len(row):
            n = x
            while n < len(row) and row[n]:
                n += 1
            if n > x:
                d.append(f"M{x + dx:g} {y + dy:g}h{n - x}v1h-{n - x}z")
            x = max(n, x + 1)
    return "".join(d)


def main():
    with open(os.path.join(OUT, "icon.svg"), "w") as f:
        sun = [[c == "#" for c in r] for r in GLYPHS["LEO"]]
        f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 11 11"><rect width="11" height="11" rx="2" fill="#3a2a78"/>'
                f'<path fill="#ffd875" d="{runs(sun, 2, 2)}"/></svg>\n')


if __name__ == "__main__":
    main()
