; title.inc: the title screen, the kit's room 3. Slice 14. A stargazer looks
; through a telescope while the signs go over, rising on the left and setting
; on the right. tools/title.py draws it and has the same rules.
;
; game.inc sends the player here at power on, and Sound, in the fixed slice,
; after two minutes with nothing touched. Whoever is next starts afresh. Fire
; lights the sky up, and then the date is asked for.
;
; Two signs are never moved in one frame. One is taken off just after the
; picture and put back a dot further along just before the next, so it is never
; seen missing. Seven frames move all seven that may be up.

TCOL_TICKS = 40                 ; a column of 80 rows
TSIGN_TICKS = 27                ; a sign turned over
TSTAR_TICKS = 8                 ; a star
TSAY_FRAMES = 180               ; how long the words stay
T_RAIN  = 44                    ; frames after fire when the sky starts to close

        SUBROUTINE
TiInit  ldx #ROOM3_END-ROOM0-1
        lda #0
.z      sta ROOM0,x
        dex
        bpl .z
        sta cusp                ; and the warm voice
        sta sfx
        sta sfx+1
        sta sfxt
        sta sfxt+1
        ldx #25
.c      sta zc,x
        dex
        bpl .c
        ldx #K_FRIEND           ; one person
        jsr KeepA
        ldx #1                  ; the first date of all, 1 JAN 1980
        stx day
        stx mon
        ldx #80
        stx yr
        ldx #12
        stx tcols
        ldx #TI_SLOTS
        stx tput
        ldx #2
        stx thalf
        ldx #4                  ; Leo is rising
        stx thead
        ldx #8
        stx tph
        rts

        SUBROUTINE
TiWork  cmp #0
        bne .after
        jsr Sound
        jsr TiInput
        jsr TiColours
        lda tcols
        ora tput
        bne TiFill
        lda tgone               ; before the picture: put back the sign taken off
        beq .star
        jsr TiNext
.star   lda tt                  ; and a star, 16 frames out and 16 not
        and #$0F
        bne .out
        TIME_LEFT TSTAR_TICKS
        bcc .out
        jmp TiStar
.after  lda tcols
        ora tput
        bne TiFill
        lda thalf               ; after it: the words, or a sign taken off
        beq .sign
        TIME_LEFT TEXT_TICKS+2
        bcc .out
        jmp TiSayHalf
.sign   lda tgone
        bne .out
        TIME_LEFT TSIGN_TICKS
        bcc .out
        inc tgone
        jmp TiSign
.out    rts

; TiFill: the picture and its signs, while it is still dark.
        SUBROUTINE
TiFill  lda tcols
        beq .signs
        TIME_LEFT TCOL_TICKS
        bcc .out
        lda #SL_TITLE
        sta dslice
        dec tcols
        ldx tcols
        lda TiColLo,x
        sta sptr
        lda TiColHi,x
        sta sptr+1
        lda #79
        sta rows
        lda #0
        sta low
        jsr AsCol
        jmp TiFill
.signs  lda tput
        beq .out
        TIME_LEFT TSIGN_TICKS
        bcc .out
        jsr TiSign
        inc tslot
        dec tput
        bne .signs
        lda #0
        sta tslot
.out    rts

; ---------------------------------------------------------------- the controls, and time
        SUBROUTINE
TiInput lda tcols               ; not while it is dark
        ora tput
        bne .out
        lda tmode
        bne .going
        lda btnNew              ; fire, RESET or SELECT
        beq .wait
        inc tmode
        lda #SFX_LOOK
        jmp Play0
.wait   lda joyNew              ; down: how it works
        and #$20
        beq .stay
        lda #ROOM_HOW
        sta nextroom
        rts
.stay   lda iris
        cmp #20
        bcs .t
        lda frame               ; the light comes up
        lsr
        bcs .t
        inc iris
.t      inc tt
        lda tt
        cmp #TSAY_FRAMES
        bcc .out
        lda #0
        sta tt
        lda #2
        sta thalf
        lda tsay
        clc
        adc #24
        cmp #TI_SAYS*24
        bcc .s
        lda #0
.s      sta tsay
.out    rts
.going  cmp #T_RAIN
        bcs .shut
        inc tmode
        rts
.shut   lda iris
        beq .gone
        dec iris
        rts
.gone   sta nextroom            ; 0: the date
        rts

; ---------------------------------------------------------------- colour
; The zones light from the ground up, and the name last. After fire a rainbow
; runs up the sky.
        SUBROUTINE
TiColours
        ldx #19
.z      txa
        clc
        adc iris
        cmp #20
        lda #0
        bcc .put
        lda tmode
        beq .own
        cpx #15                 ; the ground and the words keep theirs
        bcs .own
        txa
        asl
        adc tmode
        lsr
        and #$0F
        tay
        lda NRain,y
        bne .put
.own    lda TiSky,x
.put    sta zc+Z_WHEEL,x
        dex
        bpl .z
        ldx #4
.n      lda iris
        cmp #20
        lda #0
        bcc .p
        lda TiName,x
.p      sta zc+Z_HEAD,x
        dex
        bpl .n
        lda zc+Z_WHEEL+18       ; the words, once they are lit: white, or yellow for what the stick and fire do
        beq .out
        lda #$1C
        ldx tsay                ; the first and the last of the four are yellow
        beq .y
        cpx #3*24
        bne .out
.y      sta zc+Z_WHEEL+18
        sta zc+Z_WHEEL+19
.out    rts

; ---------------------------------------------------------------- the signs
; TiNext: the sign taken off goes back a dot further along. After the last of
; the seven they are all level again, and after TI_APART of those the next sign rises.
        SUBROUTINE
TiNext  dec tgone
        inc tph
        jsr TiSign
        dec tph
        inc tslot
        lda tslot
        cmp #TI_SLOTS
        bcc .out
        lda #0
        sta tslot
        inc tph
        lda tph
        cmp #TI_APART
        bcc .out
        lda #0
        sta tph
        inc thead
        lda thead
        cmp #12
        bcc .out
        lda #0
        sta thead
.out    rts

; TiSign: turn over the dots of the sign in slot tslot, tph along its stretch,
; but none that the ground hides.
        SUBROUTINE
TiSign  lda thead
        sec
        sbc tslot
        bcs .s
        adc #12
.s      sta bj                  ; seven bytes a sign, and the last of them first
        asl
        asl
        asl
        sec
        sbc bj
        clc
        adc #6
        sta bj
        ldx tslot
        lda SlotAt,x
        clc
        adc tph
        cmp #TI_PLACES
        bcs .out                ; the last of the way, and a dot: long set
        ldx #0
        cmp #TI_PLACES/2
        bcc .up
        eor #$FF                ; the way down is the way up, turned round
        adc #TI_PLACES-1        ; and carry, which is set
        inx
.up     tay
        lda TiLow,y
        cmp #TI_GROUND-6
        bcc .out                ; all of it is hidden
        sta low
        lda TiX,y
        dex
        bne .left
        eor #$FF
        clc
        adc #90
.left   sta bk
        and #7
        sta rows                ; how far to shift it
        ldx #6
.r      ldy bj
        dec bj
        lda #0
        sta tdots+7,x
        txa
        clc
        adc low
        cmp #TI_GROUND
        lda #0
        bcc .put
        lda TiSigns,y
        ldy rows
        beq .put
.sh     lsr
        ror tdots+7,x
        dey
        bne .sh
.put    sta tdots,x
        dex
        bpl .r
        lda #<tdots
        sta sptr
        lda #0
        sta sptr+1
        lda bk
        lsr
        lsr
        lsr
        tax
        jsr AsXor
        lda #<(tdots+7)
        sta sptr
        inx
        jmp AsXor
.out    rts

; TiStar: a star out, or back, and then it is another's turn.
        SUBROUTINE
TiStar  ldx #6
        lda #0
        sta sptr+1
.c      sta tdots,x
        dex
        bpl .c
        lda #<tdots
        sta sptr
        ldy tstar
        lda StarDot,y
        sta tdots
        lda StarLow,y
        sta low
        ldx StarCol,y
        lda tout
        eor #1
        sta tout
        bne .x
        iny
        cpy #TI_STARS
        bcc .n
        ldy #0
.n      sty tstar
.x      jmp AsXor

; TiSayHalf: half of the words, 12 characters.
        SUBROUTINE
TiSayHalf
        dec thalf
        ldx thalf               ; 1 the left half, 0 the right
        lda tsay
        clc
        adc .from,x
        clc
        adc #<TiSay
        sta tptr
        lda #>TiSay
        adc #0
        sta tptr+1
        lda .from,x
        sta tcol
        lda #TI_SAY_ROW
        sta trow
        lda #12
        sta tlen
        jmp DrawStr
.from   .byte 12, 0

        include "title_pic.inc"
