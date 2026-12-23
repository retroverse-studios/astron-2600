; The program's variables, from the kit's ROOMZP. Eight more sit in the kit's
; multiply pointers, which nothing uses in a cartridge with KIT_NO_MULTIPLY.
sptr    = pSL                   ; two bytes: what the fixed slice's copies read
dslice  = pSH                   ; and the slice they read it from
rows    = pSH+1                 ; how many rows a column copy has, less 1
bi      = pDL                   ; scratch
bj      = pDL+1
bk      = pDH
low     = pDH+1                 ; the kernel's index of a column copy's bottom row
idle    = cur                   ; turns of 256 frames since anything was touched, less 1 in a new room.
                                ; The kit's cursor row: no kernel here draws a cursor
rp      = r0                    ; and r1: where AsOr reads the picture

; The colour of every row of the screen, by zone. The kernel reads it.
zc      ds 26
Z_WHEEL = 0                     ; 0-19: the wheel, three rows each, top first
Z_HEAD  = 20                    ; the small line at the top
Z_MID   = 21                    ; the middle line, 21-24, three rows each
Z_UND   = 25                    ; the mark under it

; What both rooms keep: the date, and the Sun's sign.
day     ds 1                    ; the day asked for, 1-31
mon     ds 1                    ; 1-12
yr      ds 1                    ; 0-199: years since 1900
eday    ds 1                    ; the day, no later than its month's last
sign    ds 1                    ; the sign it was in, 0-11. On a cusp day, the one it moved into
cusp    ds 1                    ; 1: it changed sign on that day
stop    ds 1                    ; where it belongs on the wheel, 0-71
; Two sounds at once: a step in SfxTab each, and frames left of it.
sfx     ds 2
sfxt    ds 2

; Room 0's own.
ROOM0
state   ds 1                    ; 0 entering a date, 1 the Sun is running, 2 the answer
field   ds 1                    ; the part of the date being changed: 0 day, 1 month, 2 year
ydig    ds 4                    ; the year's digits
rep     ds 1                    ; frames the stick has been held up or down
hold    ds 1                    ; frames fire has been held
; The Sun.
shown   ds 1                    ; the sign on show: on a cusp day the two take turns
at      ds 1                    ; where the Sun is now. $FF: not on the wheel
next    ds 1                    ; and where it goes
togo    ds 1                    ; steps before it stops
w       ds 1                    ; frames before the next
; Drawing is done a piece at a time, when a frame has time for a piece.
dh      ds 1                    ; halves of the top line still to draw
head    ds 1                    ; its words
dm      ds 1                    ; columns of the middle line still to draw
du      ds 1                    ; the mark is to draw
dw      ds 1                    ; columns of the wheel still to draw
dc      ds 1                    ; the middle of the wheel is to draw: 1 empty it, 2 the sign on show
ds_     ds 1                    ; the Sun is to move, from `at` to `next`
flash   ds 1                    ; frames of white left
turn    ds 1                    ; frames since the top line changed
ROOM0_END

; Room 1's, the chart's, over them.
        org ROOM0
pos     ds 10                   ; where each symbol is drawn: its circle and stop, as CornerOf takes them
sgn     ds 10                   ; its sign at the start of the day, and eflag
body    ds 1                    ; the body at work, 0 the Sun to 9 Pluto. 10: the chart is done
estep   ds 1                    ; ephem.inc's next piece. $FF: it has finished
estop   ds 1                    ; the body's place, 0-71
esun    ds 2                    ; the Sun's angle on its circle
en      ds 2                    ; the day, in its block of 16 years
eb      ds 1                    ; the block
esign   ds 1
eflag   ds 1
work    ds 14                   ; ephem.inc's, and then a symbol's dots, shifted, two columns of 7
ex      = work
ey      = work+2
ea      = work+4
em      = work+6
esv     = work+8
ecum    = ex
eodd    = ey
cstep   ds 1                    ; what the chart does next
cw      ds 1                    ; frames to wait; then, how long a line has been up
cl      ds 1                    ; halves of the line to draw
csel    ds 1                    ; the body chosen. $FF: none
cturn   ds 1                    ; which of its lines is up
ROOM1_END
; Rooms 5 and 6's, two people compared, over pos and sgn: the ephemeris works after them.
        org ROOM0
mine    ds 5                    ; the first person's places, 0-71, the Sun to Mars
their   ds 5                    ; and the friend's
wstep   ds 1                    ; 0 the wheel, 1 the friend's sky, 2 the views
wfire   ds 1                    ; frames fire has been held here
wseen   ds 1                    ; 1: all the views have been shown, and the stick has them
von     ds 1                    ; the view that is drawn, or being drawn. $FF: none
vwant   ds 1                    ; and the one wanted
vel     ds 1                    ; the next piece of it
vph     ds 1                    ; 0 as it should be, 1 being taken off, 2 being drawn
vrel    ds 1                    ; its relation, 0-6. $FF: all five. On a page, 7 and up are their totals
wtime   ds 1                    ; frames; at first, halves of columns of the wheel
wline   ds 1                    ; halves of the top line to draw; on a page, lines done
        IF * != body
            ECHO "the pairs' variables do not end where the ephemeris's begin"
            ERR
        ENDIF
; A line of dots, once the ephemeris has finished.
lx      = body                  ; where it is
ly      = estep
lmaj    = estop                 ; dots along, and across
lmin    = esun
lerr    = esun+1
lcnt    = en                    ; dots still to turn over
lsx     = en+1                  ; its steps, 1 or -1
lsy     = eb
lxm     = esign                 ; 1: it is wider than it is high
ax      = eflag                 ; TwEnd's

; Bytes of the cartridge's RAM_KEEP bank after the ten places.
K_FRIEND = 16                   ; see menu.inc
K_VOICE = 17                    ; bit 6: the dry one
K_DATE  = 18                    ; four bytes: day, mon, yr and eday

; Room 3's, the title's.
        org ROOM0
tdots   ds 14                   ; a sign's dots, shifted, two columns of 7
tmode   ds 1                    ; 0 waiting, else frames since fire
iris    ds 1                    ; how many of the 20 zones have come up out of the dark, from the bottom
tcols   ds 1                    ; columns of the picture still to draw
tput    ds 1                    ; signs still to put there at the start
tslot   ds 1                    ; the sign to move next: 0 the last to rise
tph     ds 1                    ; how far along its stretch each is that has not moved yet
thead   ds 1                    ; the last sign to rise
tgone   ds 1                    ; 1: a sign has been taken off, and must be put back a place on
tstar   ds 1                    ; which star
tout    ds 1                    ; 1: it is out
tsay    ds 1                    ; the words, times 24
thalf   ds 1                    ; halves of them to draw
tt      ds 1                    ; frames since they changed
ROOM3_END
        org ROOM1_END
dots    = work                  ; the shifted dots
cfast   = day                   ; fire was pressed: no waiting. The day is put back on the way out
