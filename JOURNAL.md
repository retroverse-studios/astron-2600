# Journal

What was asked, what came back, what was turned down and why, in the order it happened. Newest at the bottom. In quotations only spelling and slips are changed. "The model" is the generative AI model in the session. This is the raw material for a `MAKING-OF.md` later. The full record of each session is kept on Michael's machine in `journal-raw/`, which is not in git.

## 2026-12-22 and 23, session 1: after NUMERON

**The question.** NUMERON reached 1.0 on 2026-12-22, and the model offered to start on a first piece of ASTRON: a birthday, and the star sign shown in its own colour. Michael: "Yes. It will be its own folder and project, correct? And will it be possible to draw a simplified chart as well, or as part of the final report?"

**Came back.** Yes to both. An early note had ruled a round chart out, because a row of the picture has one colour. A wheel in one colour, or a rainbow by rows, does work, so the first piece was built round it.

**Build 0.1, 2026-12-23.** The date, the wheel and the Sun.

- The Sun goes twice round the ring, clicking at each line, slows down and stops at the birthday.
- On a day when the Sun changed sign, the two signs take turns. The model first thought of picking one of them.
- The days come from the app's own engine and take 600 bytes for 200 years. The older note's idea of computing them on the console was not needed.
- The tests found a real fault: in some places the Sun overlaps the big sign in the middle, and drawing one wiped part of the other.
- `art/chart-sketch.png` is a sketch of a whole chart, with the ten bodies where they were on 14 July 1987. It fits, but planets that are close together crowd, so the model proposes a list beside it and a way to step through them.

**Waiting for Michael.** Is the Sun's run fun, and the right length? It takes six or seven seconds if fire is not pressed. And is the chart sketch the kind of chart he had in mind?

**Michael on build 0.1.** "Looks great, please keep going."

**Build 0.2, 2026-12-23.** The Moon, eight planets and the whole chart.

- The older guess was 20K to 40K of lists and a 64K cartridge. The lists of signs took 13K. The places took almost nothing, because the console works them out: a circle with the Sun off its middle for each planet, and three waves for the Moon. The numbers were fitted to the app's places. It stays at 32K.
- Against the app, on all 73,049 days: every sign right, every place within one step of five degrees.
- The Moon has a bit for each change of sign, because it always comes two or three days after the last. Not quite always: 24 times in 200 years it is one day. Those are listed apart.
- The bodies come out one at a time, because each takes the console a few frames to work out. The wait became the show.
- In a crowd some symbols have to move. Letting them touch kept them nearer their places but made them hard to read, so they keep a gap from side to side. The one chosen has a mark at the ring where it really was.
- Found on the way: the first chart had its symbols in the wrong places, because the shifted dots were written over the place they were to go. A piece of the sums ran longer than it had asked for, and made a frame one line too long. The tests found both.

**Waiting for Michael.** Is the pace right as the planets come out, and do the ten notes sound well together? And the readings: a page for each body, opened from the chart?
