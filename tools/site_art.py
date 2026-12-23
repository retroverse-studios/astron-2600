"""The web page's picture: the title's stargazer against the dusk, and the zodiac turning.

    python3 tools/site_art.py        writes site/assets/stargazer.svg and icon.svg

The dots are tools/title.py's own. style.css turns the ring of signs.
"""
import math, os
import title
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
    g = title.draw()
    for y in range(title.H):                    # leave the name, the arch and the stars to the page
        for x in range(title.W):
            r = math.hypot(x + .5 - title.CX, y + .5 - title.CY)
            if y < title.GROUND and r > 33.5 or y < 20 or y > 72:
                g[y][x] = False
    stars = [(x, y) for x, y, _ in title.STARS]
    for x, y in stars:
        g[y][x] = False
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if y < 60 and (x, y) == (72, 45):
                g[y + dy][x + dx] = False
    signs = []
    for i, rows in enumerate(GLYPHS.values()):
        a = -30 * i
        signs.append(f'<path transform="rotate({a} 48 66) translate(48 27)" d="{runs([[c == "#" for c in r] for r in rows], -3.5, -3.5)}"/>')
    dots = "".join(f'<path class="star" style="animation-delay:-{i * .7:.1f}s" d="M{x} {y}h1v1h-1z"/>' for i, (x, y) in enumerate(stars))
    with open(os.path.join(OUT, "stargazer.svg"), "w") as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 18 96 53" role="img" aria-label="A stargazer in a wide hat at a telescope on a hill, with the twelve signs of the zodiac turning overhead">'
                '<style>.ring{fill:#ffe9ad;transform-origin:48px 66px;animation:turn 120s linear infinite}.star{fill:#fff;animation:out 7.7s steps(1) infinite}'
                '@keyframes turn{to{transform:rotate(360deg)}}@keyframes out{92%{opacity:0}}@media (prefers-reduced-motion:reduce){.ring,.star{animation:none}}</style>'
                f'<g>{dots}</g><g class="ring">{"".join(signs)}</g><path d="M-400 66h900v6h-900z" fill="#0d1f1c"/><path fill="#0d1f1c" d="{runs(g)}"/></svg>\n')
    with open(os.path.join(OUT, "icon.svg"), "w") as f:
        sun = [[c == "#" for c in r] for r in GLYPHS["LEO"]]
        f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 11 11"><rect width="11" height="11" rx="2" fill="#3a2a78"/>'
                f'<path fill="#ffd875" d="{runs(sun, 2, 2)}"/></svg>\n')


if __name__ == "__main__":
    main()
