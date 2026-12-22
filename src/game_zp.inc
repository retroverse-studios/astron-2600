; The program's variables, from the kit's ROOMZP. Eight more sit in the kit's
; multiply pointers, which nothing uses in a cartridge with KIT_NO_MULTIPLY.
sptr    = pSL                   ; two bytes: what the fixed slice's copies read
dslice  = pSH                   ; and the slice they read it from
rows    = pSH+1                 ; how many rows a column copy has, less 1
bi      = pDL                   ; scratch
bj      = pDL+1
bk      = pDH
low     = pDH+1                 ; the kernel's index of a column copy's bottom row
rp      = r0                    ; and r1: where AsOr reads the picture

; The colour of every row of the screen, by zone. The kernel reads it.
zc      ds 23
Z_WHEEL = 0                     ; 0-19: the wheel, three rows each, top first
Z_HEAD  = 20                    ; the small line at the top
Z_MID   = 21                    ; the middle line
Z_UND   = 22                    ; the mark under it

state   ds 1                    ; 0 entering a date, 1 the Sun is running, 2 the answer
field   ds 1                    ; the part of the date being changed: 0 day, 1 month, 2 year
day     ds 1                    ; the day asked for, 1-31
mon     ds 1                    ; 1-12
yr      ds 1                    ; 0-199: years since 1900
eday    ds 1                    ; the day, no later than its month's last
ydig    ds 4                    ; the year's digits
rep     ds 1                    ; frames the stick has been held up or down
hold    ds 1                    ; frames fire has been held
; The Sun.
sign    ds 1                    ; the sign it was in, 0-11. On a cusp day, the one it moved into
cusp    ds 1                    ; 1: it changed sign on that day
stop    ds 1                    ; where it belongs on the wheel, 0-71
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
; Two sounds at once: a step in SfxTab each, and frames left of it.
sfx     ds 2
sfxt    ds 2
