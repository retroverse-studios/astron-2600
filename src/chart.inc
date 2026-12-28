; chart.inc: the whole chart, the kit's room 1. Slice 10.
;
; The wheel is drawn, and then the ten bodies come out one at a time: ephem.inc
; works out where each was, Try finds it room, and it appears with a note, its
; sign's name and its sign's colour. After that the stick goes round them: the
; one chosen blinks, and a mark at the ring shows where it really was, since in
; a crowd some are moved. A body that changed sign that day has two lines,
; which take turns. Fire opens the page about it, reader.inc, which comes back
; here with bit 7 of cusp set: then the wheel is drawn again and the ten put
; back at once. Fire held opens menu.inc. RESET and SELECT go back to the date.
;
; Every dot of a symbol or mark is put there by turning it over, so doing it
; again takes it away and leaves its neighbours alone. tools/chart.py is the same.

CS_WHEEL = 0
CS_SKY  = 1
CS_TRY  = 2
CS_STAMP = 3
CS_BACK = 4                     ; back from a page: a symbol
CS_WAIT = 5
CS_DONE = 6

HALF_TICKS = 24                 ; half a column of the wheel
TRY_TICKS = 26                  ; one place tried
STAMP_TICKS = 32                ; a symbol turned over
CHW     = 40                    ; frames between one body and the next, at least

tx      = work                  ; Try's
ty      = work+1
tk      = work+2                ; stops from its own place
tside   = work+3                ; 0 one way, 1 the other
tring   = work+4                ; the circle, times 72
tat     = work+5                ; the place tried, as in pos
ox      = work+6                ; another symbol's corner
oy      = work+7
cnext   = en                    ; once all ten are out: the body wanted,
cvis    = en+1                  ; is the chosen one's symbol there? 1 or 0
cmark   = eb                    ; and its mark?

        SUBROUTINE
ChInit  ldy csel
        ldx #ROOM1_END-ROOM0-1
        lda #0
.z      sta ROOM0,x
        dex
        bmi .zd
        cpx #body-ROOM0-1
        bne .z
        bit cusp                ; back from a page: keep pos and sgn
        bpl .z
.zd     sty cnext               ; and the body chosen
        sta cfast
        sta sfx
        sta sfx+1
        sta sfxt
        sta sfxt+1
        bit cusp                ; and the page's colours
        bmi .k
        ldx #25
.c      sta zc,x
        dex
        bpl .c
.k      lda #20
        sta cw
        lda #$FF
        sta csel
        rts

        SUBROUTINE
ChWork  cmp #0
        bne .units
        jsr Sound
        jsr ChInput
        jsr ChColours
.units  lda cl                  ; the line first
        beq .step
        TIME_LEFT LINE_TICKS
        bcc .out
        jsr ChLine
        jmp .units
.step   ldx cstep
        lda INTIM
        bmi .out
        cmp .need,x
        bcc .out
        cpx #CS_DONE
        beq .done
        jsr .go
        lda cstep
        cmp #CS_WAIT
        bne .units
        lda cl
        bne .units
.out    rts
.done   jsr ChAgree             ; carry set: it did something
        bcs .units
        rts
.need   .byte HALF_TICKS, EPH_TICKS+2, TRY_TICKS, STAMP_TICKS, STAMP_TICKS, 4, STAMP_TICKS
.go     lda .hi,x
        pha
        lda .lo,x
        pha
        rts
.lo     .byte <(HalfUnit-1), <(SkyUnit-1), <(TryUnit-1), <(OutUnit-1), <(BackUnit-1), <(Return-1)
.hi     .byte >(HalfUnit-1), >(SkyUnit-1), >(TryUnit-1), >(OutUnit-1), >(BackUnit-1), >(Return-1)

; ---------------------------------------------------------------- the controls, and time
        SUBROUTINE
ChInput lda btnNew
        and #$03
        beq .fire
.d0     jmp .date
.fire   bit btnNew
        bpl .t
        ldx cstep
        cpx #CS_DONE
        bne .f
        lda cturn               ; not in the first half second after the last,
        bne .f                  ; when it may have been meant to hurry
        bit csel
        bpl .f
        lda cw
        cmp #30
        bcc .t
.f      lda #1                  ; fire: no more waiting
        sta cfast
.t      lda cfast
        beq .nofire
        ldx #1
        bit btn
        bpl .let
        tax                     ; held for a second: what next. But not until all ten are out
        inx
        cpx #60
        bcc .let
        lda cstep
        cmp #CS_DONE
        beq .menu
        ldx #59
.let    stx cfast
        lda cstep
        cmp #CS_DONE
        bne .nofire
        bit btn
        bpl .page
.nofire lda cstep
        cmp #CS_DONE
        beq .done
        cmp #CS_WAIT
        bne .out
        lda cw
        beq .on
        dec cw
        lda cfast
        beq .out
.on     lda cl
        bne .out
        inc body
        lda body
        cmp #10
        beq .all
        lda #0
        sta estep
        lda #CS_SKY
        sta cstep
.out    rts
.all    lda #CS_DONE
        sta cstep
        lda #$FF
        sta csel
        sta cnext
        lda #0
        sta cturn
        sta cmark
        ldx cfast
        cpx #59                 ; fire is still held, and has been: the menu is next
        bcs .f1
        sta cfast
.f1
        lda #1
        sta cvis
        bne .line

.page   ldx cnext               ; let go: the page about the one chosen, or the Sun
        bpl .p
        ldx #0
.p      cpx csel
        beq .same
        stx csel
        stx cnext
        lda #0
        sta cturn
.same   lda #2
        bne .room
.menu   ldx #4
        bne .d1
.date   ldx #0
.d1     lda eday
        sta day
        txa
.room   sta nextroom
        rts

.done   inc cw
        ldx cnext
        lda joyNew
        and #$A0                ; right or down: the next
        beq .nn
        inx
        cpx #10
        bcc .go
        ldx #0
        beq .go
.nn     lda joyNew
        beq .turn
        dex                     ; left or up: the one before
        cpx #10
        bcc .go
        ldx #9
.go     stx cnext
.r      rts
.turn   lda cw
        cmp #150
        bcc .r
        ldx csel
        bmi .words
        lda sgn,x
        and #$10
        beq .r                  ; one sign, one line
        lda cturn
        eor #1
        sta cturn
        bpl .line
.words  ldx cturn
        inx
        cpx #4
        bcc .w
        ldx #0
.w      stx cturn
.line   lda #0
        sta cw
        lda #2
        sta cl
        rts

; ChAgree: a step towards the body wanted: the old one's symbol back, its mark
; off, the new one's mark on. Or the chosen one's blink. Carry set if it drew.
        SUBROUTINE
ChAgree ldx csel
        cpx cnext
        beq .same
        cpx #10
        bcs .new
        lda cvis
        beq .flip
        lda cmark
        bne .mark
.new    ldx cnext
        stx csel
        lda #0
        sta cturn
        sta cw
        lda #2
        sta cl
        lda #SFX_MOVE
        jsr Play0
        ldx csel
.mark   lda cmark
        eor #1
        sta cmark
        jsr Mark
        sec
        rts
.same   cpx #10
        bcs .no
        lda cw                  ; there for 20 frames, gone for 12
        and #31
        cmp #20
        lda #0
        bcs .b
        lda #1
.b      cmp cvis
        beq .no
.flip   lda cvis
        eor #1
        sta cvis
        jsr Symbol
        sec
        rts
.no     clc
        rts

; ---------------------------------------------------------------- the pieces
; HalfUnit: half a column of the wheel, the last first.
        SUBROUTINE
HalfUnit
        dec cw
        lda #<ChartPic
        sta sptr
        lda #>ChartPic
        sta sptr+1
        ldx cw
        beq .at
.a      lda sptr
        clc
        adc #37
        sta sptr
        bcc .n
        inc sptr+1
.n      dex
        bne .a
.at     lda cw
        lsr
        tax
        inx
        lda #0
        bcc .l
        lda #37
.l      sta low
        lda #36
        sta rows
        lda #SL_CHPIC
        sta dslice
        jsr AsCol
        lda cw
        bne .out
        bit cusp
        bmi .back
        inc cstep               ; the sky next: the date, and the Sun's circle
        lda #ES_DATE
        sta estep
.out    rts
.back   lda cusp
        and #$7F
        sta cusp
        lda #CS_BACK
        sta cstep
        rts

; BackUnit: a symbol put back where it was. After the last, the stick has them again.
        SUBROUTINE
BackUnit
        ldx body
        jsr Symbol
        inc body
        lda body
        cmp #10
        bne .out
        lda #CS_DONE
        sta cstep
        lda #1
        sta cvis
        lda #0
        sta cfast
        sta cw
.out    rts

; SkyUnit: a piece of ephem.inc, or its answer.
        SUBROUTINE
SkyUnit lda estep
        bmi .got
        jmp FarEph
.got    ldx body
        bne .rest
        lda stop                ; the Sun: room 0 knows
        sta estop
        lda cusp                ; bit 0: the voice is there as well
        lsr
        lda sign
        bcc .sun
        tay                     ; a cusp: the sign before, and the step
        dey
        bpl .c
        ldy #11
.c      tya
        ora #$10
.sun    sta sgn
        jmp .try
.rest   lda esign
        ora eflag
        sta sgn,x
.try    jsr KeepPlace
        lda #0
        sta tk
        sta tside
        sta tring
        inc cstep
        rts

; TryUnit: is there room at this circle and stop? If not, the next to try.
        SUBROUTINE
TryUnit lda estop
        ldx tside
        bne .back
        clc
        adc tk
        cmp #72
        bcc .s
        sbc #72
        bcs .s
.back   sec
        sbc tk
        bcs .s
        adc #72
.s      clc
        adc tring
        sta tat
        jsr Corner
        lda ox
        sta tx
        lda oy
        sta ty
        ldy body
.o      dey
        bmi .room
        lda pos,y
        jsr Corner
        lda ox
        sec
        sbc tx
        clc
        adc #7
        cmp #15
        bcs .o
        lda oy
        sec
        sbc ty
        clc
        adc #6
        cmp #13
        bcs .o
        lda tring               ; no
        clc
        adc #72
        cmp #216
        bcc .r
        lda tk                  ; the other way, or one further
        beq .far
        lda tside
        eor #1
        sta tside
        bne .r0
.far    inc tk
.r0     lda #0
.r      sta tring
        rts
.room   lda tat
        ldx body
        sta pos,x
        inc cstep
        rts

; Corner: place A of pos as the top left of its symbol, ox and oy. Y is kept.
Corner  tax
        sta mb
        lda Across,x
        sta ox
        txa
.m      cmp #72
        bcc .q
        sbc #72
        bcs .m
.q      cmp #54                 ; a quarter further round is how far down
        lda mb
        bcs .w
        adc #18
        bcc .g
.w      sbc #54
.g      tax
        lda Across,x
        sec
        sbc #5
        sta oy
        rts

; OutUnit: a body comes out, with its note and its line.
        SUBROUTINE
OutUnit ldx body
        stx csel
        jsr Symbol
        ldx body
        lda Note,x
        sta AUDF1
        lda #4
        sta AUDC1
        lda #7
        sta AUDV1
        lda #SFX_HUSH
        sta sfx+1
        lda #7
        sta sfxt+1
        lda #0
        sta cturn
        lda #2
        sta cl
        lda #CHW
        sta cw
        lda #CS_WAIT
        sta cstep
        rts

Note    .byte 29, 26, 23, 21, 19, 17, 15, 14, 12, 11

; Symbol: turn over body X's. Mark: its mark.
        SUBROUTINE
Symbol  stx bk
        lda pos,x
        jsr Corner
        ldx bk
        jmp .do
Mark    jsr GetPlace
        lda Across+216,y
        sta ox
        tya
        clc
        adc #18
        cmp #72
        bcc .q
        sbc #72
.q      tay
        lda Across+216,y
        sec
        sbc #5
        sta oy
        ldx #10                 ; the mark is picture 10
.do     lda #73                 ; the kernel's index of its bottom row
        sec
        sbc oy
        sta low
        lda ox                  ; its column, and how far into it. The dots go where
        lsr                     ; ox and oy were
        lsr
        lsr
        sta bk
        lda ox
        and #7
        sta bj
        lda .t7,x
        tax
        ldy #0
.c      lda Symbols,x
        sta dots,y
        lda #0
        sta dots+7,y
        inx
        iny
        cpy #7
        bne .c
        lda bj
        beq .noshift
.s      ldx #6
.r      lsr dots,x
        ror dots+7,x
        dex
        bpl .r
        dec bj
        bne .s
.noshift
        lda #<dots
        sta sptr
        lda #>dots
        sta sptr+1
        ldx bk
        jsr AsXor
        lda #<(dots+7)
        sta sptr
        ldx bk
        inx
        jmp AsXor
.t7     .byte 0, 7, 14, 21, 28, 35, 42, 49, 56, 63, 70

; ChLine: half of the top line. HalfLine holds 12 letters at a time: ten
; bodies, THEN, twelve signs, and what the stick and fire do, in two halves.
        SUBROUTINE
ChLine  dec cl
        ldx csel
        bmi .words
        lda cl
        beq .sign
        ldy cturn
        beq .b
        ldx #10
.b      txa
        jmp .put
.sign   jsr ChSign
        clc
        adc #11
        bne .put
.words  lda cturn
        asl
        adc #24
        sec
        sbc cl
.put    sta bi                  ; 12 times it
        asl
        adc bi
        sta bi
        lda #0
        sta bj
        asl bi
        asl bi
        rol bj
        lda bi
        clc
        adc #<HalfLine
        sta tptr
        lda bj
        adc #>HalfLine
        sta tptr+1
        lda #0
        sta trow
        ldx cl
        bne .l
        lda #12
.l      sta tcol
        lda #12
        sta tlen
        lda #SL_WORDS
        sta dslice
        jmp AsStr

; ChSign: the sign the line is about, in A. X is the body.
ChSign  lda sgn,x
        and #$0F
        ldy cturn
        beq .out
        tay
        lda sgn,x
        and #$20
        bne .back
        iny
        cpy #12
        bcc .y
        ldy #0
.y      tya
.out    rts
.back   dey
        bpl .y
        ldy #11
        bne .y

; ---------------------------------------------------------------- colour
; A rainbow, or the colour of the sign on the line, brightest in the middle.
        SUBROUTINE
ChColours
        lda cstep               ; on the way back, the page's colours stay
        cmp #CS_BACK
        beq .r0
        bit cusp
        bmi .r0
        ldx csel
        bmi .rain
        jsr ChSign
        tay
        lda ChHue,y
        sta bi
        ldx #24
.c      lda ChGrad,x
        ora bi
        jsr .zone
        dex
        bpl .c
        lda #$0E
        sta zc+Z_HEAD
        rts
.rain   ldx #24
.r      stx bi
        lda frame
        lsr
        lsr
        clc
        adc bi
        and #$0F
        tay
        lda NRain,y
        jsr .zone
        dex
        bpl .r
        lda #$0E                ; its name is white, and what the stick and fire do is yellow
        ldx cturn
        beq .h
        lda #$1C
.h      sta zc+Z_HEAD
.r0     rts
.zone   ldy ChZone,x            ; the chart's 25 zones from the top down
        sta zc,y
        rts

ChZone  .byte 21, 22, 23, 24, 25, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19
ChGrad  .byte 6, 6, 8, 8, 8, 10, 10, 10, 12, 12, 12, 14, 14, 14, 12, 12, 12, 10, 10, 10, 8, 8, 8, 6, 6
ChHue   .byte $40, $30, $20, $10, $D0, $C0, $B0, $A0, $90, $70, $60, $50

        include "chart_pics.inc"
