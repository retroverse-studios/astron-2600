# ASTRON for the Atari 2600: brief

Written 2026-12-23. The second of two small cartridges, after [NUMERON](https://numeron-2600.retroverse.studio/). Michael agreed to a folder of its own, to the first piece, and to the name on 2026-12-22 and 23. Everything marked *proposed* is open.

## What it is

An astrology toy. Enter a birth date and see where the sky's bodies were on the zodiac, as a small chart. Then read what the tradition says about it. It is a small relative of the ASTRON app.

The positions are real astronomy. The meanings belong to the tradition, and nothing here predicts anything.

## The chart

Michael asked on 2026-12-23 whether a simplified chart could be drawn, perhaps as part of the final report. Yes, and the first piece has the wheel: twelve signs round a ring, with the Sun inside it. The dots of this display are close to square, so it is round.

*Proposed* for the whole chart, sketched in `art/chart-sketch.png` by `tools/mock_chart.py`:

- The wheel fills the screen, and the ten bodies go inside it, each with its own sign.
- A row of the picture has one colour, so a planet cannot have a colour of its own beside another. The chart is a rainbow by rows, or one colour.
- At this size planets near each other crowd. So the chart comes with a list, and the joystick steps through the planets: the one chosen blinks, and its name and sign are shown.
- The chart opens the report. Each body then has its page or two.
- No houses, no rising sign and no lines between planets. The first two need a birth time and place.

## What needs a time of birth

Everything but the Moon moves slowly enough that a date will usually do. The Moon spends about two and a half days in a sign, so on many dates it changes sign. The cartridge would say so, as it does for the Sun on a cusp day.

## The sums

- **The Sun.** The day of each month on which it changed sign, 1900 to 2099, comes from the app's engine (the Swiss Ephemeris) through `tools/sun_days.mjs`. It packs to 600 bytes. Days are in Universal Time, so a birthday the day before or after a cusp may belong to it, in some time zones. The cartridge does not say that yet.
- **The rest.** The same way: lists of when each changes sign. A rough guess for all of them is 20K to 40K, most of it the Moon. Not measured. NUMERON's fortunes took 12K, so a 64K cartridge is likely.
- **The licence.** The app is under the AGPL. This repository holds none of its code: the script asks the app for days, and the days are kept here. Check before publishing.

## Controls

As in NUMERON: the joystick and fire do everything, fire goes on, fire held for a second goes back, and RESET and SELECT have in-game ways to do the same.

## Order of work

1. The date, the wheel, and the Sun landing on its sign. Built 2026-12-23, build 0.1. Michael plays it and judges it before more is built.
2. The Moon and the planets: measure the lists, then the whole chart. *Proposed.*
3. The menu and the readings, for each body and sign. *Proposed.*
4. Two people compared. *Proposed.*
5. The title screen, the manual, the box and the page.
