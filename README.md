# ASTRON for the Atari 2600

An astrology toy for the **Atari 2600**. Enter a birth date, and the Sun runs round a wheel of twelve signs and stops where it was that day. Then the Moon and eight planets come out, one at a time, on a whole chart. Choose one and read its page, in a warm voice or a dry one. Then add a friend's birthday and see the two of you on one wheel. A companion to [NUMERON](https://numeron-2600.retroverse.studio/).

The positions are real. The meaning belongs to the tradition, and there is no scientific evidence that astrology works. It is for fun, and nothing here predicts anything.

**Status, 2026-12-28:** build 0.8. It has the title screen, the date, the wheel, the Sun, the whole chart and its pages, two people compared, and a QR code that takes the report to a phone.

![The title: a stargazer at a telescope, and the signs going over](art/title.png)

![The whole chart for 13 July 1987, in the cartridge](art/chart.png)

![Two people: how far apart their Moons are](art/pair.png)

![A page: Venus in Cancer, in the warm voice](art/page.png)

## Play it

It plays in your browser at [astron-2600.retroverse.studio](https://astron-2600.retroverse.studio/).

[`downloads/astron.bin`](downloads/astron.bin) is a 64K cartridge of type 3E: `stella -bs 3E downloads/astron.bin`.

- **The title.** Fire goes on. Down shows how it works, on one page, and down again draws a QR code that opens the manual on a phone. If nothing is touched for two minutes, the title comes back.
- **The date.** Up and down change the day, the month or the year; hold to go faster. Left and right move between them. Fire goes on.
- **The Sun.** Fire hurries it.
- **The answer.** Fire goes on to the whole chart. If the Sun changed sign that day, both signs take turns.
- **The chart.** Fire hurries the planets out. Then the stick goes round them: the one chosen blinks, and a small mark at the ring shows where it really was, since in a crowd some symbols are moved to make room. Fire opens the page about it.
- **A page.** Up and down change the voice, warm or dry. If the body changed sign that day, they go on to the second sign too. Left and right go to the next body. Fire goes back to the chart.
- **What next.** Hold fire for a second on the chart or a page: a friend, another date, back, or send it to a phone.
- **Send to my phone.** The console draws a QR code. It opens [the report page](https://astron-2600.retroverse.studio/report.html), which works out the same report from the date in the link. The date is scrambled there, so nobody reads it at a glance; whoever has the link can open it. Reports can be named, saved, printed, deleted and archived there, and are kept only in that browser.
- **You and a friend.** Enter their date. Then the Sun, Moon, Mercury, Venus and Mars of you both come up in pairs, with a line between them, and last all five lines at once. The stick goes round them, and fire opens the page about one. Hold fire for what next.
- RESET and SELECT go back to a new date.

[`MANUAL.md`](MANUAL.md) is the manual. It is on the site too, [to read or print](https://astron-2600.retroverse.studio/manual.html), with [the box and labels](https://astron-2600.retroverse.studio/#print).

## Build

Needs dasm and Python 3.11 or later. `make` builds it, and `make test` checks it and the report page (Node as well). `make test-app` compares every body on every day with the ASTRON app (Node, and the app's repository, built, beside this one).

## Read

| File | What |
| --- | --- |
| [`BRIEF.md`](BRIEF.md) | What it is, what is proposed, and the order of work |
| [`src/title.inc`](src/title.inc), [`src/game.inc`](src/game.inc), [`src/chart.inc`](src/chart.inc), [`src/reader.inc`](src/reader.inc), [`src/ephem.inc`](src/ephem.inc) | The program: the title, the date and the Sun, the whole chart, its pages, and the sums for the Moon and planets |
| [`src/menu.inc`](src/menu.inc), [`src/pairs.inc`](src/pairs.inc), [`src/pairpage.inc`](src/pairpage.inc) | What next, two people on one wheel, and their pages |
| [`src/qr.inc`](src/qr.inc), [`tools/qr.py`](tools/qr.py) | The QR code on the console, and the same in Python, with how it is made |
| [`site/report/`](site/report/) | The report page: the cartridge's sums in the browser, and the shelf of saved reports |
| [`tools/pairs.py`](tools/pairs.py) | The words for two people, and the same wheel in Python |
| [`tools/readings.py`](tools/readings.py) | The words of the pages, and how they are packed |
| [`tools/title.py`](tools/title.py) | The title's picture, and the way the signs go over it |
| [`tools/wheel.py`](tools/wheel.py) | The wheel and the twelve signs |
| [`tools/model.py`](tools/model.py), [`tools/sun_days.txt`](tools/sun_days.txt) | The rules, and the days the Sun changed sign |
| [`tools/sky.py`](tools/sky.py), [`tools/chart.py`](tools/chart.py) | The same sums and the same chart in Python, with how they work |
| [`kit/KIT.md`](kit/KIT.md) | The studio's lab kit, which it is built on |
| [`JOURNAL.md`](JOURNAL.md) | How it came about, step by step |
| [`AI-USE.md`](AI-USE.md) | What generative AI models made, what Michael did, and how the work is checked |

## Who made this, and how

I have followed the Atari 2600 scene for years and I am not an expert on this machine. The program, its pictures and sounds, and the documents here were made by generative AI models under my direction. I brought the idea and I choose what it becomes. [`AI-USE.md`](AI-USE.md) has the details.

## Licence

Code under the MIT licence ([`LICENSE`](LICENSE)). Documents under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
