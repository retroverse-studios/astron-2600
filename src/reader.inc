; reader.inc: a page about one body in its sign. The kit's room 2. Slice 11.
;
; The chart opens it for the body chosen, and fire goes back there. Left and
; right go on to the next body's page. Up and down change the voice, warm or
; dry; for a body that changed sign that day they go round four pages, both
; voices for the first sign and then for the second.
;
; The words are in tools/readings.py, which packs them: a page is an opening,
; two lines about the body, and a piece about the sign. The page is drawn a
; unit at a time, in the order of rstep, and each line is lit when it is done.
;
; pos, sgn and csel, the chart's, are left alone. So is the date.

buf     = body                  ; 24 bytes, to cstep: a line, unpacked
        IF buf + 24 != cstep
            ECHO "the line's buffer does not fit"
            ERR
        ENDIF
rstep   = cstep                 ; the unit to draw next
rsrc    = cw                    ; and cl: the next packed line. The high byte is the slice times 8, and 3 bits
rturn   = cturn                 ; bit 0: the day's second sign. Bits 1-2: the part, 0 the opening, 1 the
                                ; sign, 2 no more. Bit 7: the part is still to be found
rfire   = cfast                 ; frames fire has been held here. 0: not pressed yet
rline   = stop                  ; lines done
rtime   = sign                  ; frames the help has been up
rhelp   = t0                    ; and which it is
; bit 6 of cusp is the voice, and stays until another date. Bit 7 tells the chart it is a return.

RS_TOP  = 12                    ; 0-11 the sign's name, 12 the top line, 13-14 the sign's
RS_PIC  = 13                    ; picture, 15-32 the page, three to a line, 33-34 the help
RS_PAGE = 15
RS_HELP = 33
RS_END  = 35
UNP_TICKS = 34                  ; a line unpacked, or a piece found
NAME_TICKS = 16                 ; a letter of the sign's name
PIC_TICKS = 24                  ; a column of its picture

        SUBROUTINE
RdInit  lda rturn
        and #1
        sta rturn
        lda #0
        sta rfire
        sta rhelp
; NewPage: all of it afresh, for csel and bit 0 of rturn.
NewPage lda #0
        sta rstep
; NewText: only the words.
NewText lda rturn
        and #1
        ora #$80
        sta rturn
        lda #0
        sta rline
        sta rtime
        rts

        SUBROUTINE
RdWork  cmp #0
        bne .units
        jsr Sound
        jsr RdInput
        jsr RdColours
.units  ldx rstep
        ldy #0
        cpx #RS_TOP
        bcc .go
        iny
        cpx #RS_PIC
        bcc .go
        iny
        cpx #RS_PAGE
        bcc .go
        iny
        cpx #RS_HELP
        bcs .help
        txa                     ; three units to a line
        sec
        sbc #RS_PAGE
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
        cpx #RS_END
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
.lo     .byte <(NameUnit-1), <(TopUnit-1), <(PicUnit-1), <(Unpack-1), <(TextUnit-1), <(HelpUnit-1)
.hi     .byte >(NameUnit-1), >(TopUnit-1), >(PicUnit-1), >(Unpack-1), >(TextUnit-1), >(HelpUnit-1)

; ---------------------------------------------------------------- the controls
        SUBROUTINE
RdInput lda btnNew
        and #$03
        bne .date
        bit btnNew
        bpl .h
        lda #1
        sta rfire
.h      lda rfire
        beq .stick
        bit btn
        bpl .chart              ; let go: back to the chart
        inc rfire
        lda rfire
        cmp #60
        bcc .time
        ldx #4                  ; held for a second: what next
        bne .d
.date   ldx #0
.d      lda eday
        sta day
        txa
        jmp .room
.chart  lda cusp
        ora #$80
        sta cusp
        lda #1
.room   sta nextroom
.r      rts

.stick  lda joyNew
        asl
        bcs .right
        bmi .left
        bne .voice
.time   lda rstep               ; the help takes turns
        cmp #RS_END
        bne .r
        inc rtime
        lda rtime
        cmp #150
        bcc .r
        ldx rhelp
        inx
        cpx #4
        bcc .w
        ldx #0
.w      stx rhelp
        lda #RS_HELP
        sta rstep
        lda #0
        sta rtime
        rts

.right  ldx csel
        inx
        cpx #10
        bcc .b
        ldx #0
        beq .b
.left   ldx csel
        dex
        bpl .b
        ldx #9
.b      stx csel
        lda #0
        sta rturn
        lda #SFX_MOVE
        jsr Play0
        jmp NewPage

.voice  and #$40                ; down is one on, and up is one back: of two pages, that is the same
        beq .up
        lda #2
.up     sec
        sbc #1
        sta bi
        lda #SFX_TICK
        jsr Play0
        lda cusp                ; the page: the sign times 2, and the voice
        asl
        asl
        lda rturn
        and #1
        rol
        clc
        adc bi
        lsr                     ; the voice to carry
        tay
        lda cusp
        and #$BF
        bcc .warm
        ora #$40
.warm   sta cusp
        ldx csel
        lda sgn,x
        and #$10
        beq .one
        tya
        and #1
        sta rturn
        jmp NewPage
.one    lda rstep
        cmp #RS_PAGE
        bcc .n
        lda #RS_PAGE
        sta rstep
.n      jmp NewText

; RdSign: the sign the page is about, in A and Y. Changes X.
        SUBROUTINE
RdSign  ldx csel
        lda sgn,x
        tax
        and #$0F
        tay
        lda rturn
        lsr
        bcc .out
        txa
        and #$20
        bne .back
        iny
        cpy #12
        bcc .out
        ldy #0
        beq .out
.back   dey
        bpl .out
        ldy #11
.out    tya
        rts

; ---------------------------------------------------------------- colour
; The opening is white, the sign's own words and picture are its colour.
        SUBROUTINE
RdColours
        jsr RdSign
        lda RdHue,y
        sta bi
        lda rline
        asl
        sta bj
        ldx #25
.c      lda RdLum,x
        lsr
        bcc .white
        rol
        ora bi
        bne .dark
.white  asl
.dark   sta zc,x
        cpx #18
        beq .next
        cpx #19
        beq .next
        ldy rstep               ; dark until it is drawn
        cpy #RS_PAGE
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

RdHue   .byte $40, $30, $20, $10, $D0, $C0, $B0, $A0, $90, $70, $60, $50
RdLum   .byte $0C, $0C, $0C, $0C, $0D, $0D, $0D, $0D, $0D, $0D, $0D, $0D        ; six lines
        .byte $07, $09, $0B, $09, $07, 0, $08, $08      ; the picture, and the help
        .byte $0C, $0D, $0F, $0F, $0D, 0                ; the top line, the name, and nothing

; ---------------------------------------------------------------- the pieces
; NameUnit: a column of the sign's name in big letters.
        IF <Med != 0
            ECHO "NameUnit needs Med at the start of a page"
            ERR
        ENDIF
        SUBROUTINE
NameUnit
        inc rstep
        stx bk
        jsr RdSign
        sta bi
        asl                     ; twelve letters to a name
        adc bi
        asl
        asl
        adc bk
        adc #<SignName
        sta sptr
        lda #0
        adc #>SignName
        sta sptr+1
        lda #SL_MENU
        sta dslice
        ldy #0
        jsr Peek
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

; TopUnit: MOON IN, from the chart's words.
        SUBROUTINE
TopUnit inc rstep
        lda #0
        sta trow
        lda #4
        sta tcol
        lda csel
        asl
        adc csel
        asl
        asl
        adc #<HalfLine
        sta tptr
        lda #>HalfLine
        adc #0
        sta tptr+1
        lda #12
        sta tlen
        lda #SL_WORDS
        sta dslice
        jmp AsStr

; PicUnit: half of the sign's picture, 14 rows of it.
        SUBROUTINE
PicUnit inc rstep
        stx bk
        jsr RdSign
        asl
        adc bk
        tax                     ; 13 more than the half
        lda #<(SignPic-13*14)
        sta sptr
        lda #>(SignPic-13*14)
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
        lda bk
        sec
        sbc #RS_PIC-5           ; columns 5 and 6
        tax
        jmp AsCol

; Unpack: the page's next line, to buf. Or the piece it is in is found first.
; A code from CODE1 on is a pair of codes. The second of a pair waits at the
; end of buf: whatever waits has at least a letter in it, and a line has no
; more than 24, so the two never meet.
        SUBROUTINE
Unpack  lda rturn
        bpl .on
        jmp Find
.on     inc rstep
        ldy #0
        sty bi                  ; letters out
        sty bk                  ; bytes in
        and #4
        bne .pad                ; the page has ended
        lda #24
        sta bj                  ; what waits
        jsr RdAt
.n      ldy bk
        inc bk
        jsr Peek
.code   cmp #CODE1
        bcs .pair
        tax
        lda Letters,x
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
        lda PairB-CODE1,x
        sta.wy buf,y
        lda PairA-CODE1,x
        jmp .code
.end    txa
        bne .more
        ldy bi                  ; the end of a piece, and its full stop
        lda #46
        sta.wy buf,y
        inc bi
        lda rturn               ; the next piece, if there is one
        clc
        adc #2
        cmp #4
        bcs .last
        ora #$80
.last   sta rturn
.more   lda rsrc
        clc
        adc bk
        sta rsrc
        bcc .pad
        inc rsrc+1
.pad    ldx bi
        lda #32
.s      cpx #24
        bcs .out
        sta buf,x
        inx
        bne .s
.out    rts

; Find: the piece for the part in rturn. A length comes before each.
        SUBROUTINE
Find    and #$7F
        sta rturn
        ldy csel
        and #2
        beq .first
        cpy #5                  ; the slow five share theirs
        bcc .g
        ldy #5
.g      iny
        tya
        pha
        jsr RdSign
        pla
        bne .v
.first  lda #0
.v      bit cusp
        bvc .warm
        clc
        adc #7
.warm   asl                     ; each group is in two halves, of six
        cpy #6
        bcc .half
        adc #0                  ; carry is set: 1
        pha
        tya
        sbc #5                  ; carry is clear: 6
        tay
        pla
.half   sty bi                  ; the piece, of the half in A
        tax
        lda GroupLo,x
        sta rsrc
        lda GroupHi,x
        sta rsrc+1
.w      dec bi
        bmi .got
        jsr RdAt
        ldy #0
        jsr Peek
        sec
        adc rsrc
        sta rsrc
        bcc .w
        inc rsrc+1
        bne .w
.got    inc rsrc                ; past its length
        bne .out
        inc rsrc+1
.out    rts

; RdAt: sptr and dslice from rsrc.
RdAt    lda rsrc
        sta sptr
        lda rsrc+1
        tax
        and #7
        ora #$F0
        sta sptr+1
        txa
        lsr
        lsr
        lsr
        sta dslice
        rts

; TextUnit: half of the line in buf.
        SUBROUTINE
TextUnit
        inc rstep
        lda rline
        asl
        adc rline
        asl
        adc #20
        sta trow
        lda #buf
        ldx #0
        lsr bk                  ; carry: the left
        bcs .l
        inc rline
        lda #buf+12
        ldx #12
.l      stx tcol
        sta tptr
        lda #0
        sta tptr+1
        lda #12
        sta tlen
        jmp DrawStr

; HelpUnit: half of the help line.
        SUBROUTINE
HelpUnit
        inc rstep
        ldy rhelp
        bne .y
        bit cusp                ; the other voice, by name
        bvc .y
        ldy #4
.y      lda .at,y
        ldy #0
        cpx #RS_HELP
        beq .l
        clc
        adc #12
        ldy #12
.l      sty tcol
        ldx #0
        clc
        adc #<HelpWords
        sta tptr
        txa
        adc #>HelpWords
        sta tptr+1
        lda #74
        sta trow
        lda #12
        sta tlen
        jmp DrawStr
.at     .byte 0, 24, 48, 72, 96

        include "readings.inc"
