; pairpage.inc: a page about a pair, or about all five. The kit's room 6. Slice 17.
;
; It is laid out as reader.inc's pages are. The big word is the relation; under it
; are the two signs, and the words for that body and relation. The page about
; all five counts them. Left and right go round the six pages, up and down
; change the voice, fire goes back to the wheel, and fire held opens menu.inc.

pstep   = cstep                 ; the unit to draw next
psrc    = cw                    ; and cl: the next packed line. The high byte is the slice times 8, and 3 bits
pend    = cturn                 ; 1: the words have ended
phelp   = t0                    ; which help is up
pcount  = von                   ; to vel: how many are easy, sparks and odd. Room 5 sets them afresh

PS_TOP  = 12                    ; 0-11 the big word, 12-13 the top line, 14-17 the two signs'
PS_PIC  = 14                    ; pictures, 18-35 the page, three to a line, 36-37 the help
PS_PAGE = 18
PS_HELP = 36
PS_END  = 38

        SUBROUTINE
PgInit  lda #0
        sta wfire
        sta phelp
; PgNew: the page about csel. What it is about: vrel.
PgNew   ldx csel
        cpx #5
        bcs .all
        RELATION
        jmp .kind
.all    lda #0
        sta pcount
        sta pcount+1
        sta pcount+2
        ldx #4
.n      RELATION
        tay
        lda PgKind,y
        tay
        lda.wy pcount,y
        clc
        adc #1
        sta.wy pcount,y
        dex
        bpl .n
        ldx #0
.k      lda pcount,x
        cmp #3
        bcs .got
        inx
        cpx #3
        bcc .k
.got    txa
        clc
        adc #7
.kind   sta vrel
        lda #0
        sta pstep
; PgText: only the words. The piece: a voice has 39, five bodies' seven and then four.
PgText  lda csel
        cmp #5
        bcc .b
        lda #4                  ; and 7 to 10 in vrel
.b      sta bi
        asl
        asl
        asl
        sec
        sbc bi
        clc
        adc vrel
        bit cusp
        bvc .warm
        clc
        adc #39
.warm   tax
        lda PieceLo,x
        sta psrc
        lda PieceHi,x
        sta psrc+1
        lda #0
        sta pend
        sta wline
        sta wtime
        rts

        SUBROUTINE
PgWork  cmp #0
        bne .units
        jsr Sound
        jsr PgInput
        jsr PgColours
.units  ldx pstep
        ldy #0
        cpx #PS_TOP
        bcc .go
        iny
        cpx #PS_PIC
        bcc .go
        iny
        cpx #PS_PAGE
        bcc .go
        iny
        cpx #PS_HELP
        bcs .help
        txa                     ; three units to a line
        sec
        sbc #PS_PAGE
.m      cmp #3
        bcc .m3
        sbc #3
        bcs .m
.m3     sta bk                  ; 0 unpack it, 1 the left half, 2 the right
        cmp #1
        bcc .go
        iny
        bne .go
.help   ldy #5
        cpx #PS_END
        bcs .out
.go     lda INTIM
        bmi .out
        cmp .need,y
        bcc .out
        jsr .do
        jmp .units
.out    rts
.need   .byte NAME_TICKS, LINE_TICKS, PIC_TICKS, UNP_TICKS, LINE_TICKS, LINE_TICKS+2
.do     lda .hi,y
        pha
        lda .lo,y
        pha
        rts
.lo     .byte <(PgName-1), <(PgTop-1), <(PgPic-1), <(PgLine-1), <(PgHalf-1), <(PgHelpUnit-1)
.hi     .byte >(PgName-1), >(PgTop-1), >(PgPic-1), >(PgLine-1), >(PgHalf-1), >(PgHelpUnit-1)

; ---------------------------------------------------------------- the controls
        SUBROUTINE
PgInput lda btnNew
        and #$03
        bne .date
        bit btnNew
        bpl .h
        lda #1
        sta wfire
.h      lda wfire
        beq .stick
        bit btn
        bpl .wheel              ; let go: back to the wheel
        inc wfire
        lda wfire
        cmp #60
        bcc .time
        lda #4                  ; held for a second: what next
        bne .room
.date   lda #0                  ; another date, and one person
        ldx #K_FRIEND
        jsr KeepA
        lda eday
        sta day
        lda #0
        beq .room
.wheel  lda cusp
        ora #$80
        sta cusp
        lda #5
.room   sta nextroom
.r      rts

.stick  lda joyNew
        asl
        bcs .right
        bmi .left
        bne .voice
.time   lda pstep               ; the help takes turns
        cmp #PS_END
        bne .r
        inc wtime
        lda wtime
        cmp #150
        bcc .r
        ldx phelp
        inx
        cpx #4
        bcc .w
        ldx #0
.w      stx phelp
        lda #PS_HELP
        sta pstep
        lda #0
        sta wtime
        rts

.right  ldx csel
        inx
        cpx #VIEWS
        bcc .b
        ldx #0
        beq .b
.left   ldx csel
        dex
        bpl .b
        ldx #VIEWS-1
.b      stx csel
        lda #SFX_MOVE
        jsr Play0
        jmp PgNew

.voice  lda #SFX_TICK
        jsr Play0
        lda cusp
        eor #$40
        sta cusp
        lda pstep
        cmp #PS_PAGE
        bcc .n
        lda #PS_PAGE
        sta pstep
.n      jmp PgText

; ---------------------------------------------------------------- colour
; The first two lines are white, and the rest is the relation's colour.
        SUBROUTINE
PgColours
        ldy vrel
        lda PgHue,y
        sta bi
        lda wline
        asl
        sta bj
        ldx #25
.c      lda PgLum,x
        lsr
        bcc .white
        rol
        ora bi
        bne .put
.white  asl
.put    sta zc,x
        cpx #18
        beq .next
        cpx #19
        beq .next
        ldy pstep               ; dark until it is drawn
        cpy #PS_PAGE
        bcc .off
        cpx #12
        bcs .next
        cpx bj
        bcc .next
.off    lda #0
        sta zc,x
.next   dex
        bpl .c
        rts

PgLum   .byte $0C, $0C, $0C, $0C, $0D, $0D, $0D, $0D, $0D, $0D, $0D, $0D        ; six lines
        .byte $07, $09, $0B, $09, $07, 0, $08, $08      ; the pictures, and the help
        .byte $0C, $0D, $0F, $0F, $0D, 0                ; the top line, the big word, and nothing

; ---------------------------------------------------------------- the pieces
; PgName: a column of the big word.
        SUBROUTINE
PgName  inc pstep
        stx bk
        lda vrel                ; twelve letters each
        asl
        adc vrel
        asl
        asl
        adc bk
        tay
        lda PgNames,y
        sta sptr                ; ten bytes to a letter, from Med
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

; PgTop, PgHelpUnit: half of the top line, or of the help.
        SUBROUTINE
PgTop   inc pstep
        ldy csel
        lda #0
        sta trow
        cpx #PS_TOP
        beq .l
        lda #12
.l      sta tcol
        lda .at,y
        clc
        adc tcol
        adc #<PgTops
        sta tptr
        lda #>PgTops
        bcc .go
        bcs .hi
PgHelpUnit
        inc pstep
        ldy phelp
        bne .y
        bit cusp                ; the other voice, by name
        bvc .y
        ldy #4
.y      lda #74
        sta trow
        lda #0
        cpx #PS_HELP
        beq .r
        lda #12
.r      sta tcol
        lda .at,y
        clc
        adc tcol
        adc #<PgHelp
        sta tptr
        lda #>PgHelp
        bcc .go
.hi     clc
        adc #1
.go     sta tptr+1
        lda #SL_PWORDS+1
        sta dslice
        lda #12
        sta tlen
        jmp AsStr
.at     .byte 0, 24, 48, 72, 96, 120

; PgPic: half of a sign's picture, 14 rows of it: yours in columns 3 and 4, and
; the friend's in 7 and 8. The page about all five has none.
        SUBROUTINE
PgPic   inc pstep
        ldy csel
        cpy #5
        bcs .none
        txa
        sec
        sbc #PS_PIC
        sta bk                  ; 0-3
        ldx csel
        RELATION
        lda bk
        lsr                     ; carry: the right half
        tax
        lda bj
        dex
        bmi .s
        lda bi
.s      rol                     ; twice the sign, and the half
        tax
        inx
        lda #<(SignPic-14)
        sta sptr
        lda #>(SignPic-14)
        sta sptr+1
.a      lda sptr
        clc
        adc #14
        sta sptr
        bcc .n
        inc sptr+1
.n      dex
        bne .a
        lda #SL_PICS
        sta dslice
        lda #13
        sta rows
        lda #79-70
        sta low
        ldx bk
        lda .col,x
        tax
        jmp AsCol
.none   rts
.col    .byte 3, 4, 7, 8

; PgLine: the page's next line, to buf. The first two are the signs, or the
; count; the rest are packed, as reader.inc's are, and unpacked the same way.
        SUBROUTINE
PgLine  inc pstep
        ldy #0
        sty bi                  ; letters out
        sty bk                  ; bytes in
        lda wline
        cmp #2
        bcs .words
        jmp PgFirst
.words  lda pend
        bne .pad
        lda #24
        sta bj                  ; what waits
        lda psrc
        sta sptr
        lda psrc+1
        tax
        and #7
        ora #$F0
        sta sptr+1
        txa
        lsr
        lsr
        lsr
        sta dslice
.n      ldy bk
        inc bk
        jsr Peek
.code   cmp #PCODE1
        bcs .pair
        tax
        lda PgLetters,x
        bmi .end
        ldy bi
        sta.wy buf,y
        inc bi
        ldx bj
        cpx #24
        beq .n
        lda buf,x
        inc bj
        bne .code
.pair   tax
        dec bj
        ldy bj
        lda PgPairB-PCODE1,x
        sta.wy buf,y
        lda PgPairA-PCODE1,x
        jmp .code
.end    txa
        bne .more
        ldy bi                  ; the end, and its full stop
        lda #46
        sta.wy buf,y
        inc bi
        inc pend
.more   lda psrc
        clc
        adc bk
        sta psrc
        bcc .pad
        inc psrc+1
.pad
PgPad   ldx bi
        lda #32
.s      cpx #24
        bcs .out
        sta buf,x
        inx
        bne .s
.out    rts

; PgFirst: YOURS: LEO and THEIRS: ARIES, or the count and a blank line.
        SUBROUTINE
PgFirst ldx csel
        cpx #5
        bcs .all
        RELATION
        ldx #0
        ldy #0
        lda wline
        beq .p
        ldy #8
        lda bi
        sta bj
.p      lda PgPre,y
        sta buf,x
        iny
        inx
        cpx #8
        bne .p
        lda bj                  ; the sign, from the wheel's words: 12 letters, the first a space
        asl
        adc bj
        asl
        asl
        adc #<TwWords
        sta sptr
        lda #>TwWords
        adc #0
        sta sptr+1
        lda #SL_PWORDS
        sta dslice
        ldy #1
.s      jsr Peek
        sta.wy buf+7,y
        iny
        cpy #12
        bne .s
        lda #19
        sta bi
        jmp PgPad
.all    lda wline
        beq .count
        jmp PgPad
.count
        ldx #23
        stx bi
.t      lda PgTally,x
        sta buf,x
        dex
        bpl .t
        lda pcount
        ora #$30
        sta buf+5
        lda pcount+1
        ora #$30
        sta buf+15
        lda pcount+2
        ora #$30
        sta buf+22
        rts

; PgHalf: half of the line in buf.
        SUBROUTINE
PgHalf  inc pstep
        lda wline
        asl
        adc wline
        asl
        adc #20
        sta trow
        lda #buf
        ldx #0
        lsr bk                  ; carry: the left
        bcs .l
        inc wline
        lda #buf+12
        ldx #12
.l      stx tcol
        sta tptr
        lda #0
        sta tptr+1
        lda #12
        sta tlen
        jmp DrawStr

        include "pairpage_tables.inc"
