# ASTRON for the Atari 2600: brief

Written 2026-12-23. The second of two small cartridges, after [NUMERON](https://numeron-2600.retroverse.studio/). Michael agreed to a folder of its own, to the first piece, and to the name on 2026-12-22 and 23. Everything marked *proposed* is open.

## What it is

An astrology toy. Enter a birth date and see where the sky's bodies were on the zodiac, as a small chart. Then read what the tradition says about it. It is a small relative of the ASTRON app.

The positions are real astronomy. The meanings belong to the tradition, and nothing here predicts anything.

## The chart

Michael asked on 2026-12-23 whether a simplified chart could be drawn, perhaps as part of the final report. Yes, and the first piece has the wheel: twelve signs round a ring, with the Sun inside it. The dots of this display are close to square, so it is round.

The whole chart, built 2026-12-23, after a sketch (`art/chart-sketch.png`):

- One line of words, and a wheel under it that fills the rest of the screen. The ten bodies go inside, each with its own symbol.
- They come out one at a time, each with a note, its sign's name, and its sign's colour over the whole wheel. When all are out, the wheel is a rainbow. A row of the picture has one colour, so a planet cannot have a colour of its own beside another.
- The stick goes round them. The one chosen blinks. Where planets crowd, some symbols are moved, so the one chosen has a mark at the ring where it really was.
- Fire on a body opens its page, and fire there comes back.
- No houses, no rising sign and no lines between planets. The first two need a birth time and place.

## Two people

Built 2026-12-23. Fire held on the chart or a page asks what next, and one answer is a friend.

- The Sun, Moon, Mercury, Venus and Mars of the two are set side by side on one wheel, with a line between each pair. The sixth view has all five lines.
- What counts is how far apart the signs are, nought to six: twins, neighbours, good friends, sparks, in tune, a puzzle, opposites. Each has a colour.
- Each body has a piece for each distance, in both voices: 70, and 8 for all five together. That page counts easy, sparks and odd. There is no score out of a hundred.
- The slow five are left out, since friends of an age share them.
- The words are for friends as well as couples.

## The code for a phone

Built 2026-12-24. Michael asked whether a report could be got out of the cartridge, and agreed to a QR code that opens the cartridge's own site.

- The code holds the site's address, a #, and one date or two, as digits. They are scrambled since build 0.7: three digits from the clock go first, and each one after has the scrambled one before it and the one three before added, less the tens. It keeps a link from being read at a glance, and is not a lock. It is version 3 of the standard, 29 squares across, at correction level M, with one mask always.
- The console starts from the code of an empty message, and turns over a square for each 1 in the real one. The correction bytes are worked out with tables of logs. It takes about half a second.
- The squares are playfield, solid and dark on a light screen: the wheel's picture has dark lines through it, which a camera would not like. The room has a display routine of its own, run from the cartridge's RAM.
- The page does the cartridge's sums again, in the browser, from the same tables and words. A report is kept as its dates and a name, in the browser's storage. An archive is a file of them, with the words written out.
- *To be tried with a phone:* a television, and a console.

## The title

Built 2026-12-23. A stargazer looks through a telescope at dusk while the twelve signs go over, rising on the left and setting on the right. It pairs with NUMERON's fortune teller. Fire sends a rainbow up the sky, and then the date is asked for. Two minutes with nothing touched brings the title back, and the next person starts afresh.

## What needs a time of birth

Everything but the Moon moves slowly enough that a date will usually do. The Moon spends about two and a half days in a sign, so on many dates it changes sign. Then its line takes turns, as in "MOON IN LEO" and "THEN IN VIRGO". The chart puts each body where it was at noon, Universal Time.

## The pages

Built 2026-12-23. Michael agreed to two voices, warm and dry, as in NUMERON.

- A page has two lines about the body, and up to four about its sign. Up and down change the voice, left and right the body.
- The Sun, the Moon, Mercury, Venus and Mars have their own words in every sign: 120 pieces over the two voices.
- Jupiter, Saturn, Uranus, Neptune and Pluto stay in a sign for a year or many years, so everyone of an age has the same. They share one piece for each sign, after an opening of their own.
- That makes 240 pages from 164 pieces, in 5.3K. Words of their own for the slow five as well would have needed about 2K more, and there would be no room for a title.

## The sums

- **The Sun.** The day of each month on which it changed sign, 1900 to 2099, comes from the app's engine (the Swiss Ephemeris) through `tools/sun_days.mjs`. It packs to 600 bytes. Days are in Universal Time, so a birthday the day before or after a cusp may belong to it, in some time zones. The cartridge does not say that yet.
- **The rest: signs.** Lists of the days each changed sign, 1900 to 2099, from the same engine: 13K in all, 4K of it the Moon's 32,084 changes at a bit each. The signs are exact to the day.
- **The rest: places.** Worked out on the console, from a small orbit for each planet and three waves for the Moon, fitted to the engine's places. The worst is under 3 degrees out, Mars. The chart's steps are 5 degrees, and every body is within one step on every day.
- **The size.** It was 32K up to build 0.4, and is 64K now. The readings left one slice of 2K empty, and the title fills it. Two people compared needed more, and Michael agreed on 2026-12-23 to a larger one. 8 slices of 2K are empty. Forum posts put a Harmony's limit at 32K of ROM, and an UnoCart's at 64K. *To be tried on both.* `downloads/astron-0.4-32k.bin` is the last at 32K, to compare.
- **The licence.** The app is under the AGPL. This repository holds none of its code: the script asks the app for days, and the days are kept here. Checked on 2026-12-23, before publishing: no code of the app's or of the Swiss Ephemeris is here, only dates, signs and fitted numbers. Two scripts in `tools/` call the app if it is beside this folder, and the cartridge does not need them.

## Controls

As in NUMERON: the joystick and fire do everything, fire goes on, fire held for a second asks what next, and RESET and SELECT have in-game ways to do the same.

## Order of work

1. The date, the wheel, and the Sun landing on its sign. Built 2026-12-23, build 0.1. Michael: "Looks great, please keep going."
2. The Moon, the planets and the whole chart. Built 2026-12-23, build 0.2.
3. The readings, for each body and sign, opened from the chart. Built 2026-12-23, build 0.3.
4. Two people compared. Built 2026-12-23, build 0.5.
5. The title screen. Built 2026-12-23, build 0.4.
6. The web page. Built 2026-12-23.
7. The manual, the box and the labels. Made 2026-12-24.
8. The code for a phone, and the report page. Built 2026-12-24, build 0.6.
9. A page about how it works, behind down on the title, the same in every Fortune Machine, with a QR code behind it for the manual. Built 2026-12-28, build 0.8.
