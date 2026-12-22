# How AI was used to make ASTRON for the Atari 2600

Some people in the Atari 2600 scene would rather not play or support work made with AI. This page is here so they can decide with the facts in front of them. It will be updated as the cartridge is built.

## Where the project is

Build 0.1, made on 2026-12-23: the date, the wheel, and the Sun landing on its sign.

## What generative AI models did

- **Design.** Wrote the brief, the journal and the README. Proposed the wheel, the Sun running round it, and both signs taking turns on a cusp day.
- **Code.** Wrote the program in assembly, and the Python that makes its pictures. The date entry, the display and the copying routines come from our *NUMERON*, *Many Worlds* and the studio's lab kit, which were also written with generative AI models.
- **Art and sound.** Drew the wheel, the signs and the lettering as shapes in a script, and chose the colours and sounds.
- **Tests.** Wrote the checks described below.

More than one model may be used as the work goes on.

## What I did

I brought the idea of numerology and astrology cartridges, from our apps NUMERON and ASTRON. I agreed to the order of work and the name. I asked for a simplified chart, perhaps as part of the final report.

I am a long-time watcher of the 2600 scene who makes things with AI. I am not an expert on this machine.

## What AI did not make

Astrology itself, which is an old tradition with many authors, and its signs. The [Swiss Ephemeris](https://www.astro.com/swisseph/), which our app uses and which the Sun's days come from. The picture's method comes from the 2600's programmers over many years: the kit's documents say where. The [Stella](https://stella-emu.github.io/) emulator and the [dasm](https://dasm-assembler.github.io/) assembler, which the build uses.

## How the work is checked

- I will play it in Stella, in the browser, and from a Harmony cartridge on a real Atari 2600, early in the build and again when it is finished. I also have an UnoCart and a Wi-Fi cartridge and plan to test on those.
- I check the work by playing it. I do not review the code line by line; the automated checks below do that job.
- `make test` runs the cartridge in a model of the console's processor. It asks the cartridge for the Sun's sign on every day from 1900 to 2099 and compares the answers with a Python copy of the rules. It enters 20 dates with the joystick, all twelve signs and several cusp days among them, and compares the wheel dot for dot with the Sun at each of its 72 places. It also checks every way back to the date, that pressing buttons at random breaks nothing, and that every frame is 262 lines.
- The Sun's days were compared once with a separate textbook formula. Of 2,400 changes of sign, nine came out a day apart, and each of those was within ten minutes of midnight.

Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/astron-2600/issues) or send a pull request.

## The project history

Commits made with a model's help carry a co-author line. Treat the whole project as made with AI help.

More of this kind of work is at [2600.retroverse.studio](https://2600.retroverse.studio/) and [worlds.retroverse.studio](https://worlds.retroverse.studio/), and the way of working is the subject of the book [*Design the Game, Direct the AI*](https://michael-borck.github.io/design-the-game-direct-ai/).
