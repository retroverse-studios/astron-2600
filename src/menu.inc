; menu.inc: slice 15. Lookup, which game.inc and this call; and what to do
; next, the kit's room 4: fire held opens it from the chart, from two people
; compared, and from any page.
;
; The cartridge's RAM remembers across rooms which list it has to show,
; K_FRIEND: 0 one person, 1 a friend's date is being asked for, 2 the two are
; compared. K_DATE is then the first person's date, and their places are where
; the chart put them. pos, sgn and csel, or the pairs', are left alone here.

msel    = body                  ; the line chosen
mstep   = estep                 ; the unit to draw next: 0-11 big letters, 12-19 the lines, 20-21 the help
mlist   = estop                 ; which list
MS_LINE = 12
MS_HELP = 20
MS_END  = 22

; Lookup must come first: FarGo starts a slice at its beginning.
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
        include "sun_first.inc"

        SUBROUTINE
MeInit  lda #0
        sta msel
        sta mstep
        sta sfx
        sta sfx+1
        sta sfxt
        sta sfxt+1
        ldx #K_FRIEND
        jsr GetPlace
        sty mlist
        rts

        SUBROUTINE
MeWork  cmp #0
        bne .units
        jsr Sound
        jsr MeInput
        jsr MeColours
.units  ldx mstep
        cpx #MS_END
        bcs .out
        TIME_LEFT LINE_TICKS+2
        bcc .out
        jsr MeUnit
        jmp .units
.out    rts

; ---------------------------------------------------------------- the controls
        SUBROUTINE
MeInput lda btnNew
        and #$03
        bne MeNew
        bit btnNew
        bmi .do
        lda joyNew
        and #$30
        beq .out
        ldx msel
        ldy mlist
        and #$20
        beq .up
        inx
        txa
        cmp MeCount,y
        bcc .put
        ldx #0
        beq .put
.up     dex
        bpl .put
        ldx MeCount,y
        dex
.put    stx msel
        lda #SFX_TICK
        jmp Play0
.do     lda mlist
        asl
        asl
        adc msel
        tax
        lda MeAct,x
        tax
        lda .hi,x
        pha
        lda .lo,x
        pha
.out    rts
.lo     .byte <(MeFriend-1), <(MeNew-1), <(MeChart-1), <(MeSky-1), <(MePair-1), <(MeQr-1)
.hi     .byte >(MeFriend-1), >(MeNew-1), >(MeChart-1), >(MeSky-1), >(MePair-1), >(MeQr-1)
MeCount .byte 4, 3, 4

; Another date, and one person.
MeNew   lda #0
        ldx #K_FRIEND
        jsr KeepA
        lda #0
        beq MeRoom
; A friend's date. The first person's is kept, unless it is already.
        SUBROUTINE
MeFriend
        lda mlist
        bne .kept
        ldx #3
.k      stx bi
        lda day,x
        ldy bi
        ldx MeKeep,y
        jsr KeepA
        ldx bi
        dex
        bpl .k
.kept   jsr MeVoice
        ldx #K_FRIEND
        lda #1
        jsr KeepA
        lda #0
        beq MeRoom
; Back to the chart, as it was; with nobody chosen, to the Sun.
MeChart lda csel
        cmp #10
        bcc .c
        lda #0
        sta csel
.c      ldy #1
        bne .back
; The date, or the two dates, as a code for a phone.
MeQr    lda #7
        bne MeRoom
MePair  ldy #5
.back   lda cusp
        ora #$80
        sta cusp
        tya
MeRoom  sta nextroom
        rts
; The first person's chart again, from the start.
MeSky   jsr MeVoice
        ldx #3
.g      stx bi
        lda MeKeep,x
        tax
        jsr GetPlace
        ldx bi
        sty day,x
        dex
        bpl .g
        jsr Lookup
        ldx #K_VOICE
        jsr GetPlace
        tya
        ora cusp
        sta cusp
        lda #0
        ldx #K_FRIEND
        jsr KeepA
        lda #$FF
        sta csel
        lda #1
        bne MeRoom

MeVoice lda cusp
        and #$40
        ldx #K_VOICE
        jmp KeepA
MeKeep  .byte K_DATE, K_DATE+1, K_DATE+2, K_DATE+3

; ---------------------------------------------------------------- colour
        SUBROUTINE
MeColours
        ldx #25
        lda #0
.c      sta zc,x
        dex
        bpl .c
        lda #$0E
        ldx #3
.m      sta zc+Z_MID,x
        dex
        bpl .m
        lda #$1C                ; what the stick and fire do
        sta zc+18
        sta zc+19
        lda mstep               ; the lines, once they are there
        cmp #MS_END
        bcc .out
        ldx #3
.l      ldy MeZone,x
        lda #$08
        cpx msel
        bne .p
        lda #$1C
.p      sta.wy zc,y
        sta.wy zc+1,y
        dex
        bpl .l
.out    rts
MeZone  .byte 3, 6, 9, 12
MeRow   .byte 29, 38, 47, 56, 74

; ---------------------------------------------------------------- the pieces
; MeUnit: a big letter, or half of a line.
        SUBROUTINE
MeUnit  inc mstep
        cpx #MS_LINE
        bcs .line
        stx bk
        ldy MeName,x
        sty sptr
        tya
        asl
        asl
        adc sptr
        asl
        sta sptr
        lda #>Med
        adc #0
        sta sptr+1
        lda #SL_WORDS
        sta dslice
        lda #9
        sta rows
        lda #79-17
        sta low
        ldx bk
        jmp AsCol
.line   txa
        sec
        sbc #MS_LINE
        lsr                     ; carry: the right half
        tay
        lda MeRow,y
        sta trow
        lda #0
        bcc .l
        lda #12
.l      sta tcol
        tya
        cmp #4
        bcc .item
        lda #12                 ; the help is after three lists of four
        bne .at
.item   sta bi
        lda mlist
        asl
        asl
        adc bi
.at     tay
        lda MeWordLo,y
        clc
        adc tcol
        sta tptr
        lda MeWordHi,y
        adc #0
        sta tptr+1
        lda #12
        sta tlen
        jmp DrawStr

        include "menu_words.inc"
