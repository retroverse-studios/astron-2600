# How AI was used to make ASTRON for the Atari 2600

Some people in the Atari 2600 scene would rather not play or support work made with AI. This page is here so they can decide with the facts in front of them. It will be updated as the cartridge is built.

## Where the project is

Build 0.8, made on 2026-12-28: the title screen, a page about how it works, the date, the wheel, the Sun landing on its sign, the whole chart with the Moon and eight planets, a page to read about each, two people compared, and a QR code that opens the report on a phone.

## What generative AI models did

- **Design.** Wrote the brief, the journal and the README. Proposed the wheel, the Sun running round it, both signs taking turns on a cusp day, and the planets coming out one at a time.
- **Code.** Wrote the program in assembly, and the Python that makes its pictures and its lists of days. Worked out the sums that place the Moon and planets. The date entry, the display and the copying routines come from our *NUMERON*, *Many Worlds* and the studio's lab kit, which were also written with generative AI models.
- **Text.** Wrote the words of the pages in both voices, from the common meanings of the signs and planets.
- **Art and sound.** Drew the title's stargazer, the wheel, the signs and the lettering as shapes in a script, and chose the colours and sounds.
- **The code for a phone.** Suggested it, wrote the routine that makes a QR code on the console, and wrote the web page that shows, saves and archives the reports.
- **Web page.** Wrote and built the page. An image model painted its two pictures from written descriptions, which are in [the notes on the art](art/README.md).
- **Manual, box and labels.** Wrote the manual, and looked up its history in the sources it lists. An image model painted the box, and a script sets the lettering.
- **Trailer.** Made with [Trailerwright](https://github.com/retroverse-studios/trailerwright): models wrote the words and the shot list, painted the pictures between the recorded scenes, made the music and spoke the narration.
- **Tests.** Wrote the checks described below.

More than one model may be used as the work goes on.

## What I did

I brought the idea of numerology and astrology cartridges, from our apps NUMERON and ASTRON. I agreed to the order of work and the name. I asked for a simplified chart, perhaps as part of the final report. I agreed to the pages and their two voices, to a stargazer for the title, to painted pictures in place of drawn ones, to comparing two people, and to a larger cartridge for it. I asked whether a report could be got out of the cartridge, and said what the page should do with one: save it, list the others, delete them, and make an archive. I asked for a page about how it works in every Fortune Machine, the same in each, with a colour for each part, and for a code there that opens the manual on a phone. I asked for white words that tell you something and yellow ones for the stick and fire, the same on all five machines.

I am a long-time watcher of the 2600 scene who makes things with AI. I am not an expert on this machine.

## The song

*Two on One Wheel*, the song on the game's page, is not in the cartridge. Generative AI models wrote its words, from the cartridge's manual and README, and made its music and singing. Michael Borck picked it by ear from three takes. [How the song was made](https://third-voice.retroverse.studio/making-of.html) is told in the Third Voice project, which keeps a song for each game.

## What AI did not make

Astrology itself, which is an old tradition with many authors, and its signs. The [Swiss Ephemeris](https://www.astro.com/swisseph/), which our app uses and which the days each body changed sign come from. The sums for their places are fitted to it too. The picture's method comes from the 2600's programmers over many years: the kit's documents say where. The [Stella](https://stella-emu.github.io/) emulator and the [dasm](https://dasm-assembler.github.io/) assembler, which the build uses. The web page plays the cartridge with [6502.ts](https://github.com/6502ts/6502.ts), an emulator by Christian Speckner and contributors (MIT licence).

## How the work is checked

- I will play it in Stella, in the browser, and from a Harmony cartridge on a real Atari 2600, early in the build and again when it is finished. I also have an UnoCart and a Wi-Fi cartridge and plan to test on those.
- I check the work by playing it. I do not review the code line by line; the automated checks below do that job.
- `make test` runs the cartridge in a model of the console's processor. It asks the cartridge for the Sun's sign on every day from 1900 to 2099 and compares the answers with a Python copy of the rules. It enters 20 dates with the joystick, all twelve signs and several cusp days among them, and compares the wheel dot for dot with the Sun at each of its 72 places, and the whole chart as each body comes out and is chosen. It runs the sums for the Moon and planets on over 500 days. It reads all 240 pages off the screen and compares them with the text they were made from. It compares the title dot for dot while the signs go right round. It compares two people with the joystick, reads all 78 pieces of their pages off the screen, and checks the wheel for many more pairs. It makes the code for a phone on 120 dates or pairs of dates and checks every square of it. It also checks every way back to the date, that pressing buttons at random breaks nothing, and that every frame is 262 lines.
- `make test` also compares the web page's report with the same Python on 2,000 dates: the signs, the places, the words and the wheel. It checks saving, deleting and archives too. It checks that the console, the Python and the page scramble a link in the same way. The codes are compared with those of a separate QR library, and pictures of the screen were read by two programs that read such codes.
- `make test-app` compares the Python copy of the sums with the app, for the Moon and eight planets on all 73,049 days. Every sign agrees, and every place is within one step of five degrees. The cartridge's own sums were compared with that copy once on about 6,000 days, and all agreed.
- The Sun's days were compared once with a separate textbook formula. Of 2,400 changes of sign, nine came out a day apart, and each of those was within ten minutes of midnight.
- `tests/test_ink.py` presses buttons at random, reads the small words off the screen, and checks the colour of each line against one rule. The same test is on all five machines.
- `tests/test_how.py` goes to the page about how it works and back 18 times, and compares it with its words, dot by dot and colour by colour. It compares the code for the manual square by square, and a program that reads QR codes reads it.

Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/astron-2600/issues) or send a pull request.

## The project history

Commits made with a model's help carry a co-author line. Treat the whole project as made with AI help.

More of this kind of work is at [2600.retroverse.studio](https://2600.retroverse.studio/) and [worlds.retroverse.studio](https://worlds.retroverse.studio/), and the way of working is the subject of the book [*Design the Game, Direct the AI*](https://michael-borck.github.io/design-the-game-direct-ai/).
