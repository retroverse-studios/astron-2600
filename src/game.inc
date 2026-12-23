; game.inc: the whole program. The kit's room 0.
;
; Three states. Entering a date: up and down change the day, month or year,
; left and right move between them, fire goes on. The Sun runs round the wheel
; and slows down: fire hurries it. The answer: the sign it stopped in, or on a
; cusp day two, taking turns. Fire goes on to the whole chart, chart.inc. Held, it
; goes back to the date from anywhere, as RESET and SELECT do. The date entry is NUMERON's.
;
; tools/model.py has the same rules in Python, tools/wheel.py the wheel.
;
; The screen, 96 dots by 80 rows:
;   rows  0-4   a small line      8-17  the middle line: the date, or the sign
;        18     the mark         20-79  the wheel, in columns 2-9
; Nothing is drawn all at once: see Units.

ST_DATE = 0
ST_SUN  = 1
ST_END  = 2
M_BLANK = 10                    ; the middle line's letters: tools/data.py's MED_ORDER
STOPS   = 72                    ; places on the wheel, six to a sign

LINE_TICKS = TEXT_TICKS + 4     ; half a small line
MID_TICKS = 10                  ; a column of the middle line
UND_TICKS = 34                  ; the mark
COL_TICKS = 36                  ; a column of the wheel
CEN_TICKS = 28                  ; its middle
SUN_TICKS = 28                  ; the Sun, moved

        SUBROUTINE
AsInit  lda mon                 ; power on: to the title, which sets the first date
        bne .kept
        lda #3
        sta nextroom
        rts
.kept   lda #8
        sta dw
        lda #$FF
        sta at
        lda #0
        sta sfx
        sta sfx+1
        sta sfxt
        sta sfxt+1
; EnterDate: ask for a date, starting from the last one.
EnterDate
        lda #ST_DATE
        sta state
        sta field
        sta rep
        sta flash
        sta turn
        lda #$FF                ; the Sun leaves the wheel
        sta next
        lda #1
        sta ds_
        sta dc
        ldx #W_BORN
        jsr SetHead
; NewDate: the day no later than its month's last, the year's digits, and draw.
NewDate jsr LastDay
        cmp day
        bcc .short
        lda day
.short  sta eday
        jsr YearDigits
        lda #12
        sta dm
        lda #1
        sta du
        rts

SetHead stx head                ; the top line's words are X
        lda #2
        sta dh
        lda #0
        sta turn
        rts

; YearDigits: the year's four digits to ydig.
        SUBROUTINE
YearDigits
        lda yr
        ldx #1
        ldy #9
        cmp #100
        bcc .c
        sbc #100
        ldx #2
        ldy #0
.c      stx ydig
        sty ydig+1
        jsr Split
        stx ydig+2
        sta ydig+3
        rts

; Split: A, under 100, as tens in X and units in A.
        SUBROUTINE
Split   ldx #0
.t      cmp #10
        bcc .out
        sbc #10
        inx
        bne .t
.out    rts

; ---------------------------------------------------------------- the frame
; Called twice a frame by the kit, with A = 0 when the controls are new.
        SUBROUTINE
AsWork  ldx mon                 ; on the way to the title
        bne .here
        rts
.here   cmp #0
        bne Units
        jsr Sound
        jsr Input
        jsr Colours
; Units: pieces of drawing, while there is time for one. The Sun goes first.
Units   lda dc
        beq .sun
        TIME_LEFT CEN_TICKS
        bcc .out
        jsr CentreUnit
        jmp Units
.sun    lda ds_
        beq .mid
        TIME_LEFT SUN_TICKS
        bcc .out
        jsr SunUnit
        jmp Units
.mid    lda dm
        beq .und
        TIME_LEFT MID_TICKS
        bcc .out
        jsr MidUnit
        jmp Units
.und    lda du
        beq .head
        TIME_LEFT UND_TICKS
        bcc .out
        jsr UndUnit
        jmp Units
.head   lda dh
        beq .wheel
        TIME_LEFT LINE_TICKS
        bcc .out
        jsr HeadUnit
        jmp Units
.wheel  lda dw
        beq .out
        TIME_LEFT COL_TICKS
        bcc .out
        jsr WheelUnit
        jmp Units
.out    rts

; ---------------------------------------------------------------- the controls
        SUBROUTINE
Input   lda btnNew
        and #$03                ; RESET or SELECT: back to the date
        bne .date
        bit btn                 ; and so does fire, held for a second
        bmi .held
        lda #0
        sta hold
        beq .run
.held   inc hold
        lda hold
        cmp #60                 ; just once: it may still be held when it gets there
        bne .run
        lda state
        beq .run
.date   jmp EnterDate
.run    ldx state
        beq .enter
        dex
        beq .spin
        jmp Answer
.spin   jmp Spin
.enter  inc turn                ; the date: the top line takes turns
        lda turn
        cmp #150
        bcc DateInput
        ldx head
        inx
        cpx #W_HELP3+1
        bcc .h
        ldx #W_BORN
.h      jsr SetHead
        jmp DateInput

        SUBROUTINE
DateInput
        bit btnNew
        bpl .nofire
        ldx field
        cpx #2
        bcc .on
        jmp StartSun
.on     inc field
        jmp .moved
.nofire lda joyNew
        asl
        bcs .right
        bmi .left
        lda joy
        and #$30                ; up or down?
        beq .none
        inc rep
        ldx rep
        cpx #1
        beq .change
        cpx #24                 ; held: again after 24 frames, then every 3
        bne .out
        ldx #21
        stx rep
        bne .change
.none   sta rep
.out    rts
.right  ldx field
        cpx #2
        bcs .out
        inc field
        bcc .moved
.left   lda field
        beq .out
        dec field
.moved  lda #1
        sta du
        lda #SFX_MOVE
        jmp Play0
.change ldx field
        and #$10                ; up?
        beq .down
        lda DateMax,x           ; up: one more, and from the last to the first
        cpx #0
        bne .m
        ldy eday
        sty day
        jsr LastDay
.m      sec
        sbc day,x
        beq .wrap
        bcc .wrap
        inc day,x
        bne .done
.wrap   lda DateMin,x
        sta day,x
        jmp .done
.down   cpx #0
        bne .d
        lda eday
        sta day
.d      lda day,x
        cmp DateMin,x
        beq .top
        dec day,x
        jmp .done
.top    lda DateMax,x
        sta day,x               ; day 31 is cut to its month's last by NewDate
.done   lda #SFX_TICK
        jsr Play0
        jmp NewDate

; LastDay: the days in the month on show, in A. X is kept.
        SUBROUTINE
LastDay ldy mon
        lda MonLen-1,y
        cpy #2
        bne .out
        lda yr
        beq .feb
        and #3
        bne .feb
        lda #29
        rts
.feb    lda #28
.out    rts

DateMin .byte 1, 1, 0
DateMax .byte 31, 12, 199
MonLen  .byte 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31

; ---------------------------------------------------------------- where the Sun was
; Lookup: sign, cusp and stop, from yr, mon and eday. The table has two bits
; for each month: how many days after SunFirst the Sun changed sign.
        SUBROUTINE
Lookup  lda yr                  ; three bytes a year
        sta bi
        lda #0
        sta bj
        lda yr
        asl
        rol bj
        clc
        adc bi
        bcc .n
        inc bj
.n      clc
        adc #<SunDays
        sta sptr
        lda bj
        adc #>SunDays
        sta sptr+1
        lda #SL_PICS
        sta dslice
        ldx mon
        dex
        txa
        lsr
        lsr
        tay                     ; four months a byte
        txa
        and #3
        sta bk
        jsr Peek
        ldx bk
        beq .got
.s      lsr
        lsr
        dex
        bne .s
.got    and #3
        ldx mon
        clc
        adc SunFirst-1,x
        sta bi                  ; the day it changed
        txa                     ; January's new sign is Aquarius: the month and 9, less any twelve
        clc
        adc #9
.m      cmp #12
        bcc .new
        sbc #12
        bcs .m
.new    sta sign
        asl
        sta bj
        asl
        adc bj
        sta stop                ; the line where the sign begins, six stops a sign
        lda #0
        sta cusp
        lda eday
        sec
        sbc bi
        beq .cusp
        bcc .before
        ldx #0                  ; after it: a stop for every six days
.a      inx
        sbc #6
        beq .ad
        bcs .a
.ad     txa
        clc
        adc stop
        sta stop
        rts
.cusp   inc cusp
        rts
.before eor #$FF                ; before it: the days still to go, less one
        ldx #1
.b      cmp #6
        bcc .bd
        sbc #6
        inx
        bne .b
.bd     stx bj
        dec sign
        bpl .ok
        lda #11
        sta sign
.ok     lda stop
        bne .t
        lda #STOPS
.t      sec
        sbc bj
        sta stop
        rts

; ---------------------------------------------------------------- the Sun runs
; StartSun: from the line before Aries, twice round and on to where it belongs.
        SUBROUTINE
StartSun
        lda eday
        sta day
        jsr Lookup
        lda #ST_SUN
        sta state
        lda #0
        sta next
        lda #1
        sta ds_
        sta du                  ; the mark goes
        lda #20
        sta w
        lda stop
        clc
        adc #STOPS*2
        sta togo                ; 215 at most
        ldx #W_SPIN
        jsr SetHead
        lda #SFX_GO
        jmp Play0

; Spin: a stop at a time, slower and slower.
        SUBROUTINE
Spin    bit btnNew
        bpl .run
        lda togo                ; hurry: straight to the last few
        cmp #7
        bcc .run
        lda #6
        sta togo
        lda stop
        sec
        sbc #6
        bcs .h
        adc #STOPS
.h      sta next
        lda #1
        sta ds_
        sta w
.run    lda ds_                 ; not until it is drawn
        bne .out
        lda w
        beq .go
        dec w
        rts
.go     lda togo
        beq .land
        dec togo
        ldx at
        inx
        cpx #STOPS
        bcc .p
        ldx #0
.p      stx next
        inc ds_
        ldx #0
.w      lda togo
        cmp SlowAt,x
        bcs .got
        inx
        bne .w
.got    lda SlowW,x
        sta w
        ldx next                ; a click at each line, higher round the wheel
        lda ClickAt,x
        beq .out
        sta AUDF1
        lda #12
        sta AUDC1
        lda #6
        sta AUDV1
        lda #SFX_HUSH           ; and its end
        sta sfx+1
        lda #2
        sta sfxt+1
.out    rts
.land   lda #ST_END
        sta state
        lda sign
        sta shown
        lda #24
        sta flash
        ldx #W_SUNIN
        lda cusp
        beq .h1
        ldx #W_CUSP
.h1     jsr SetHead
        jsr Show
        lda #SFX_WIN
        jsr Play0
        lda #SFX_WIN2
        jmp Play1

; Show: the sign on show, its name and its picture.
Show    lda #12
        sta dm
        lda #2
        sta dc
        rts

SlowAt  .byte 60, 30, 14, 6, 3, 0       ; stops to go, and the frames each takes
SlowW   .byte 0, 1, 3, 6, 10, 16

; Answer: the top line takes turns, and on a cusp day the signs do. Fire: another date.
        SUBROUTINE
Answer  bit btnNew
        bpl .on
        lda #1                  ; to the chart
        sta nextroom
        rts
.on     inc turn
        lda turn
        cmp #150
        bcc .out
        lda cusp
        beq .head
        lda shown               ; the other sign: the one before, or back again
        cmp sign
        bne .back
        tax
        dex
        bpl .put
        ldx #11
        bne .put
.back   ldx sign
.put    stx shown
        jsr Show
.head   lda head
        ldx #W_CHART
        cmp #W_CHART
        bne .h
        ldx #W_SUNIN
        lda cusp
        beq .h
        ldx #W_CUSP
.h      jmp SetHead
.out    rts

; ---------------------------------------------------------------- colour
; Every frame each zone is given its colour. A rainbow runs over the wheel
; until there is an answer; then it takes the sign's own colour, brightest in the middle.
        SUBROUTINE
Colours lda flash
        beq .nf
        dec flash
.nf     ldx #19
        lda state
        cmp #ST_END
        beq .end
.r      stx bi
        lda frame
        lsr
        lsr
        clc
        adc bi
        and #$0F
        tay
        lda NRain,y
        sta zc+Z_WHEEL,x
        dex
        bpl .r
        bmi .top
.end    ldy shown
.e      lda flash
        beq .hue
        lda #$0E
        bne .p
.hue    stx bi
        lda ZDist,x
        tax
        lda Grad,x
        ora Hue,y
        ldx bi
.p      sta zc+Z_WHEEL,x
        dex
        bpl .e
.top    lda #$0C
        sta zc+Z_HEAD
        lda state
        beq .date
        ldx #0
        stx zc+Z_UND
        cmp #ST_END
        bne .white
        ldy shown
        lda Hue,y
        ora #$0C
        bne .m
.white  lda #$0E
.m      ldx #3
.z      sta zc+Z_MID,x
        dex
        bpl .z
        rts
.date   lda #$0E
        jsr .m
        lda frame
        and #$10
        beq .on
        lda #$06
        bne .u
.on     lda #$1E
.u      sta zc+Z_UND
        rts

Grad    .byte $0E, $0E, $0E, $0C, $0C, $0A, $0A, $0A, $08, $08
Hue     .byte $40, $30, $20, $10, $D0, $C0, $B0, $A0, $90, $70, $60, $50        ; Aries red, and round to Pisces

; ---------------------------------------------------------------- drawing, a piece at a time
; HeadUnit: half of the top line.
        SUBROUTINE
HeadUnit
        ldy head
        lda WordLo,y
        sta tptr
        lda WordHi,y
        sta tptr+1
        lda #0
        sta trow
        sta tcol
        dec dh
        bne .go
        lda #12
        sta tcol
        clc
        adc tptr
        sta tptr
        bcc .go
        inc tptr+1
.go     lda #SL_WORDS
        sta dslice
        lda #12
        sta tlen
        jmp AsStr

; MidUnit: the next column of the middle line.
        SUBROUTINE
MidUnit dec dm
        ldx dm
        stx bk
        jsr MidChar
        tay
        lda MedLo,y
        sta sptr
        lda MedHi,y
        sta sptr+1
        lda #SL_WORDS
        sta dslice
        lda #9
        sta rows
        lda #79-17
        sta low
        ldx bk
        jmp AsCol

; MidChar: what column X of the middle line holds, in A.
        SUBROUTINE
MidChar lda state
        cmp #ST_END
        bne .date
        lda shown               ; a name of twelve
        asl
        adc shown
        asl
        asl
        stx bi
        clc
        adc bi
        tay
        lda SignName,y
        rts
.date   cpx #3
        bcs .mon
        cpx #2
        beq .blank
        lda eday
        stx bi
        jsr Split
        ldy bi
        bne .out
        txa
        bne .out                ; no nought before a day of one digit
.blank  lda #M_BLANK
.out    rts
.mon    cpx #6
        beq .blank
        bcs .year
        lda mon                 ; three letters a month
        asl
        adc mon
        stx bi
        adc bi
        tay
        lda Mon3-6,y
        rts
.year   cpx #11
        beq .blank
        lda ydig-7,x
        rts

; UndUnit: the mark, two rows under the part of the date being changed.
        SUBROUTINE
UndUnit lda #0
        sta du
        ldx #11
.c      stx bi
        lda #0
        ldy state
        bne .put
        ldy field
        lda UndHi,y
        cmp bi
        lda #0
        bcc .put
        txa
        cmp UndLo,y
        lda #0
        bcc .put
        lda #$FE
.put    ldy #79-18
        jsr AsPut
        ldx bi
        dex
        bpl .c
        rts

UndLo   .byte 0, 3, 7
UndHi   .byte 1, 5, 10

; WheelUnit: a column of the wheel, from the right.
        SUBROUTINE
WheelUnit
        dec dw
        ldx dw
        lda WheelColLo,x
        sta sptr
        lda WheelColHi,x
        sta sptr+1
        lda #59
        sta rows
        lda #0
        sta low
        inx
        inx
        lda #SL_PICS
        sta dslice
        jmp AsCol

; CentreUnit: the middle of the wheel, two columns by 14 rows: empty, or the
; sign on show. The Sun's edge may be there too, so it is put back.
        SUBROUTINE
CentreUnit
        lda #SL_PICS
        sta dslice
        lda #13
        sta rows
        lda #79-56
        sta low
        lda dc
        ldx #0
        stx dc
        lsr
        bcs .empty
        lda shown               ; 28 bytes a sign
        asl
        asl
        asl
        sec
        sbc shown
        sta bi
        lda #0
        sta bj
        lda bi
        asl
        rol bj
        asl
        rol bj
        clc
        adc #<SignPic
        sta sptr
        lda bj
        adc #>SignPic
        sta sptr+1
        ldx #5
        jsr AsCol
        lda sptr
        clc
        adc #14
        sta sptr
        bcc .nc
        inc sptr+1
.nc     ldx #6
        jsr AsCol
        lda at                  ; the Sun is added again, not moved: moving it would
        sta next                ; wipe the part of the sign it is beside
        lda #$FF
        sta at
        bne .sun
.empty  lda #<(Wheel+3*60+79-56)
        sta sptr
        lda #>(Wheel+3*60+79-56)
        sta sptr+1
        ldx #5
        jsr AsCol
        ldx #6
        jsr AsCol               ; both are empty there
.sun    inc ds_
        rts

; SunUnit: the Sun from `at` to `next`: the wheel back where it was, and the Sun
; added where it goes.
        SUBROUTINE
SunUnit lda #0
        sta ds_
        lda #SL_PICS
        sta dslice
        lda #6
        sta rows
        ldx at
        bmi .draw               ; it is not there yet
        lda SunLow,x
        sta low
        lda SunX,x
        lsr
        lsr
        lsr
        sta bk
        jsr .back
        inc bk
        jsr .back
.draw   ldx next
        stx at
        bmi .out
        lda SunLow,x
        sta low
        lda SunX,x
        lsr
        lsr
        lsr
        sta bk
        lda SunX,x
        and #7                  ; 14 bytes a shift
        sta bi
        asl
        asl
        asl
        sec
        sbc bi
        asl
        clc
        adc #<SunPic
        sta sptr
        lda #>SunPic
        adc #0
        sta sptr+1
        ldx bk
        jsr AsOr
        lda sptr
        clc
        adc #7
        sta sptr
        bcc .nc
        inc sptr+1
.nc     ldx bk
        inx
        jmp AsOr
.out    rts
.back   ldx bk                  ; seven rows of the wheel's own column
        lda WheelColLo-2,x
        clc
        adc low
        sta sptr
        lda WheelColHi-2,x
        adc #0
        sta sptr+1
        jmp AsCol

        include "tables.inc"
