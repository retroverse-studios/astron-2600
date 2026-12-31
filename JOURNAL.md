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

**Michael on the readings.** Asked whether to write them in two voices, warm and dry, as in NUMERON: "Yes."

**Build 0.3, 2026-12-23.** A page for each body, opened from the chart.

- Ten bodies, twelve signs and two voices make 240 pages. With words of its own for each, they would have left no room for a title screen in the 8K that was free. The five slow planets now share their words about a sign, because everyone of an age shares the planet's place too. Only the opening is their own.
- The packing is tighter than NUMERON's: a code can stand for a pair of codes that are pairs themselves. While a line is unpacked, the codes still waiting sit at the far end of the same 24 bytes. The two can never meet, because each code waiting has at least a letter in it.
- Every piece ends in a full stop, so the full stop is also the mark for the end.
- Coming back from a page redraws the wheel and all ten symbols in about a quarter of a second. The places of the ten are kept in a second bank of the cartridge's RAM.
- Fire on the chart used to ask for another date. Now it opens a page, and holding it for a second asks for another date.
- The tests found three faults: a step number written as "one more" after a step had been put in between, a symbol drawn without asking whether there was time, and the first page opening with nobody chosen.

**Michael on the title.** The model proposed a stargazer at a telescope under a turning zodiac, to pair with NUMERON's fortune teller. Michael: "Yes, and if we need to make the cart bigger, then do so."

**Build 0.4, 2026-12-23.** The title screen.

- It fitted the last empty slice of 2K, with 76 bytes to spare, so the cartridge stays at 32K.
- A colour for each row suits a dusk sky: blue at the top, down through violet and red to a yellow horizon, with green ground. The first sketch had two arches with the signs between them. The inner one ran through the stargazer's hat, so it went.
- A sign is taken off just after the picture and put back a dot further along just before the next one, so no sign ever blinks. One sign moves in each frame. All seven that may be up have moved after seven frames, and a whole turn takes 28 seconds.
- The tests found a fault within a second of the last sign setting: one place too many was looked up, and the cartridge crashed after about 15 seconds.
- Two minutes with nothing touched brings the title back from anywhere.

**Michael on two people.** Asked whether to make a 64K copy to try on his Harmony, and then start on comparing two people: "Yes."

**Build 0.5, 2026-12-23.** Two people compared, and a 64K cartridge.

- A 64K copy of build 0.4, with the title in the new half, ran in the second emulator. Build 0.5 is 64K itself, so it is the one to try on a console, beside the 32K build 0.4. Forum posts put the Harmony's limit at 32K and the UnoCart's at 64K, so the Harmony may well refuse it.
- Fire held used to ask for a new date. There are now three or four things to do next, so it opens a short menu.
- The tradition's own measure for two people is how far apart their signs are. It gives seven answers, each with a name, a colour and a line across the wheel. Five bodies by seven distances is 35 pieces for each voice.
- The two symbols of a pair are the same, so when both fall in one place the friend's goes to the middle.
- Every dot is turned over, so two equal lines would cancel out. Each of the five lines has a circle of its own to end on.
- The tests found a real fault: going back to the first person's chart in the dry voice put the Sun a sign early, because the voice is kept in the same byte as the cusp.

**Waiting for Michael.** Does the 64K cartridge run on the UnoCart, and on the Harmony? Is the menu the right way in, and are the words right for friends? Then the manual, the box and the page.

**Michael, after build 0.5.** "Please commit and push. Have we been keeping the journal up to date on ASTRON?" The journal had an entry for every build. The project had no repository on GitHub, so a private one was made. Before it is public, the licence question in `BRIEF.md` needs an answer.

**Public, 2026-12-23.** Michael: "Make it public." The licence question was checked first: the repository holds none of the app's code or the Swiss Ephemeris's, only dates, signs and fitted numbers.

**The web page, 2026-12-23.** Michael asked for a landing page. It has the cartridge to play, and takes its colours from the title's dusk sky. The stargazer at the top is made from the title's own dots, with the twelve signs turning behind.

**The trailer, 2026-12-23.** Michael thought the cartridge was ready for a card on the 2600 site like NUMERON's, and perhaps a trailer. The trailer is recorded from build 0.5: the sky of 13 July 1987, two of its pages, and a friend. The paintings, music and voice were made with generative AI models. A button in the page's first screen plays it in place of the stargazer.

**A painting for the page, 2026-12-24.** Michael asked for a better picture at the top, painted like an old cartridge box: "atari game carts have a history of artwork that is more realistic than what is in the game." Two dozen new tries gave lions in hats, lost telescopes and flying saucers. He then said the trailer's paintings were pretty good, and they were better than all of the new ones, so the page now uses two of them.

**The box, the labels and the manual, 2026-12-24.** Michael: "Yes, let's do the box art, cart label and manual." The box is a tall painting in the same style as the page's, picked from twelve. Several of the others had satellite dishes in place of telescopes. The layout is NUMERON's, with the twelve signs in dots in place of the nine numbers, and Futura for the lettering. Writing the manual turned up some facts from the cartridge's own lists: Mercury is in the Sun's sign or the next one every day for 200 years, and Venus is never more than two away.

**Getting a report out, 2026-12-24.** Michael asked what to add next, and whether a report could be exported from a cartridge. A QR code was one answer: "QR code is perfect solution, let's add that to both." He wanted it to open the Atari cartridge's own site and not the app's, with the cartridge's own sums there, and a page that saves reports, lists them, deletes them and makes an archive.

**Build 0.6, 2026-12-24.** A QR code, and a page for it to open.

- Before any of it was written for the console, 216 pretend photographs of a television were made, blurred, tilted and grainy, and given to three programs that read codes. One read them all. One read nearly all but the worst, and one read only the clear ones.
- The first Python version agreed with a well-known QR library in every square. The console's then agreed with the Python the first time it finished one.
- The display routine reads the code from the cartridge's RAM. With that RAM in view the program is not, so the routine is copied in beside the squares and runs from there.
- The first timing was two lines short, and the picture would have rolled on some televisions. It is 262 now, from the first frame to the last.
- The tests found a real fault: leaving before the code was finished could start the drawing on another room's variables, and crash.
- The menu for two people had four lines already, so ANOTHER DATE went from it. It is still in the menu for one person, and on RESET.
- The dates are after the # in the link, so the web site is never sent a birthday.

**Build 0.6.1, the same day.** Giving NUMERON the same code turned up a slip in this one. Two pieces of the work asked for a little less time than they can take, so now and then a frame could have been a line too long. The longer piece is cut in two, and the tests now time every piece.

## 2026-12-24: a song

*Two on One Wheel*, dreamy seventies soul, is on the page, with a **Listen to the song** button near the top. Generative AI models wrote the words from this project's own documents and made the music and singing, and Michael picked it by ear from three takes. It belongs to [Third Voice](https://third-voice.retroverse.studio/). It is not on the cartridge.

## 2026-12-25: links between the two

Michael tried the QR code and it worked. He asked for a quiet link from the report page to the ASTRON app, which does much more, and one from the app's page back to this cartridge. Both are at the bottom of their pages.

**On to the big one (2026-12-26).** Michael wanted people to be able to stay with the Atari reading or take the same one to the full version. The reading page has a button for it now, See the full reading, and nothing has to be typed twice. The app then asks for the place and the time of birth, which the cartridge never knew.

**Privacy first (2026-12-27).** Michael asked for this to be said clearly: private, and share it if you want to. The reading page, the front page and the manual now say that no server gets the reading, and why. The reading page has a button to copy the link.

**Build 0.7 (2026-12-27): the link is scrambled.** Michael asked if the link could be made harder for others to read: "Just some attempt at privacy, 6507 no super powerful but still." 

- The console takes three digits from its clock, puts them first, and mixes each digit with the ones before it. The same birthday makes a different link each time. The page undoes it, so whoever has the link can still open it, and the site says so.
- The first try got single dates wrong. The code is filled up with two bytes that take turns, and the longer message had put them out of step. The test that reads every square found it.
- Nobody had the cartridge yet, so links from older builds are not read any more.
- The page takes the dates out of the address bar, and the lettering comes from this site now, not from Google.

**Build 0.8 (2026-12-28): how it works.** Michael asked for a short page on how it works in every Fortune Machine, all alike, with a colour for each part. ESPERON had it first. Down on the title opens it: what you do in yellow, what it does in blue, what it is for in green.

- The cartridge only ever said which button to press. It never said what the machine was doing, or what to do with the answer.
- The page took a slice that was empty, and the stargazer's line of words has a fourth turn: DOWN: HOW IT WORKS.
- **The manual, on your phone.** Michael asked if the page could have a code for the manual, for somebody at an emulator with a phone beside them. Down again draws it. The address never changes, so the finished squares are in the cartridge and the console works nothing out.

**White tells, yellow does, 2026-12-28.** Michael asked if the two lines of words could follow a standard: white for information, yellow for the stick and fire. There was none. So all five Fortune Machines have one rule now, in `tools/ink.py`, and one test for it.

- The help was grey and the menu blue. The signs keep their twelve colours, so what Cancer says is still yellow. That is the one exception.

**2026-12-30, for fun.** Michael wanted to be sure that people know these are for fun. The manual and the web pages said so, and the cartridge did not. He asked for it to be done the same way in all seven. Under WHAT IT IS FOR, the page behind DOWN said "EACH HAS A SIGN TO READ. DOES IT SOUND LIKE YOU?" It starts with FUN. IT IS NOT SCIENCE. now. The web page has a part called "What this is", in the same words as the others, where it had one line at the foot.

**A link to the book, 2026-12-31.** Michael asked whether the books for beginners were with the cartridges, the bigger web versions, or both. This one was only with the bigger ASTRON, so the cartridge's page links to it now.
