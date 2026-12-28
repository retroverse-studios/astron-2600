; pairs.inc: two people on one wheel, the kit's room 5. Slice 16.
;
; The first person's places are where the chart left them, in the cartridge's
; RAM. The friend's are worked out here, by ephem.inc. Then five views come
; one after another: the same body of each, a line between them, and the
; colour and the name of how far apart their signs are. The sixth has all
; five lines. After that the stick goes round the six, fire opens
; the page about one, pairpage.inc, and fire held opens menu.inc. Both come
; back with bit 7 of cusp set, and the friend's sky is not worked out again.
;
; Every dot is turned over, so a view is taken off by drawing it again.
; tools/pairs.py is the same.

TWHALF_TICKS = 24               ; half a column of the wheel
TWVIEW_TICKS = 33               ; a symbol, or a line begun, or eight dots of one
SHOW    = 130                   ; frames each view stays, the first time round
TWSIGNS = 0                     ; TwWords, 12 letters each: the signs,
TWYOURS = 12                    ; YOURS IN and THEIRS IN,
TWBODY  = 14                    ; the five bodies, the seven relations,
TWREL   = 19
TWWEB   = 26                    ; and four lines in two halves

; RELATION: how far apart are the signs of body X's two places? 0-6, in A.
; Leaves the first person's sign in bj and the friend's in bi. Changes Y.
        MAC RELATION
        ldy #$FF
        lda their,x
        sec
.a      iny
        sbc #6
        bcs .a
        sty bi
        ldy #$FF
        lda mine,x
        sec
.b      iny
        sbc #6
        bcs .b
        sty bj
        lda bi
        sec
        sbc bj
        bcs .p
        adc #12
.p      cmp #7
        bcc .d
        eor #$FF                ; the shorter way round: 12 less it
        adc #12
.d
        ENDM

        SUBROUTINE
TwInit  lda #0
        sta wfire
        sta wseen
        sta wstep
        sta vph
        sta wline
        sta cturn
        sta sfx
        sta sfx+1
        sta sfxt
        sta sfxt+1
        lda #20
        sta wtime
        lda #$FF
        sta von
        bit cusp
        bmi .back
        sta vrel                ; a rainbow, until there is a relation
        lda stop
        sta their
        ldx #K_VOICE
        jsr GetPlace
        sty cusp
        ldx #4
.m      jsr GetPlace
        sty mine,x
        dex
        bpl .m
        ldx #K_FRIEND
        lda #2
        jsr KeepA
        ldx #0
        stx csel
        beq .c
.back   inc wseen
        lda csel
        sta vwant
.c      ldx #25
        lda #0
.z      sta zc,x
        dex
        bpl .z
        rts

        SUBROUTINE
TwWork  cmp #0
        bne .units
        jsr Sound
        jsr TwInput
        jsr TwColours
.units  lda wline               ; the words first
        beq .step
        TIME_LEFT LINE_TICKS
        bcc .out
        jsr TwSay
        jmp .units
.step   lda wstep
        beq .wheel
        lsr
        bcc .view
        TIME_LEFT EPH_TICKS+3
        bcc .out
        jsr TwSky
        jmp .units
.wheel  TIME_LEFT TWHALF_TICKS
        bcc .out
        jsr TwHalf
        jmp .units
.view   TIME_LEFT TWVIEW_TICKS
        bcc .out
        jsr TwView              ; carry set: it did something
        bcs .units
.out    rts

; ---------------------------------------------------------------- the controls, and time
        SUBROUTINE
TwInput lda btnNew
        and #$03
        bne .date
        lda wstep
        cmp #2
        bcc .out
        bit btnNew
        bpl .h
        lda wseen
        beq .hurry
        lda #1
        sta wfire
.h      lda wfire
        beq .stick
        bit btn
        bpl .page               ; let go: the page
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
.page   lda vwant
        sta csel
        lda #6
.room   sta nextroom
.out    rts

.stick  lda wseen
        beq .time
        lda joyNew
        beq .time
        ldx vwant
        and #$A0                ; right or down: the next
        beq .l
        inx
        cpx #VIEWS
        bcc .put
        ldx #0
        beq .put
.l      dex
        bpl .put
        ldx #VIEWS-1
.put    stx vwant
        rts

.time   lda vph
        bne .out
        lda von
        cmp vwant
        bne .out
        inc wtime
        ldx wseen
        bne .turn
        lda wtime
        cmp #SHOW
        bcc .out
.next   inc vwant
        rts
.hurry  lda von                 ; fire: no more waiting
        cmp vwant
        beq .next
        rts
.turn   lda wtime
        cmp #150
        bcc .out
        ldx cturn
        inx
        lda von
        cmp #VIEWS-1
        lda #3                  ; lines of words: three for a pair,
        adc #0                  ; four for them all
        sta bi
        cpx bi
        bcc .t
        ldx #0
.t      stx cturn
        lda #0
        sta wtime
        lda #2
        sta wline
        rts
VIEWS   = 6

; ---------------------------------------------------------------- the pieces
; TwHalf: half a column of the wheel, the last first.
        SUBROUTINE
TwHalf  dec wtime
        lda #<ChartPic
        sta sptr
        lda #>ChartPic
        sta sptr+1
        ldx wtime
        beq .at
.a      lda sptr
        clc
        adc #37
        sta sptr
        bcc .n
        inc sptr+1
.n      dex
        bne .a
.at     lda wtime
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
        lda wtime
        bne .out
        bit cusp
        bmi .back
        inc wstep               ; the friend's sky
        lda #0
        sta body
        lda #ES_DATE
        sta estep
.out    rts
.back   lda cusp
        and #$7F
        sta cusp
        lda #2
        sta wstep
        lda #0
        sta lcnt
        rts

; TwSky: a piece of ephem.inc, or its answer. The Sun's is known.
        SUBROUTINE
TwSky   lda estep
        bmi .got
        jmp FarEph
.got    ldx body
        beq .n
        lda estop
        sta their,x
.n      inx
        stx body
        lda #0
        cpx #5
        bcs .done
        sta estep
        rts
.done   sta lcnt
        sta vwant
        inc wstep
        rts

; TwView: a step towards the view wanted. Carry clear: there is nothing to do.
        SUBROUTINE
TwView  lda lcnt
        beq .e
        jsr TwDots
        sec
        rts
.e      lda vph
        beq .q
        jmp .piece
.q
        lda von
        bmi .new
        cmp vwant
        bne .off
        clc
        rts
.off    lda #1                  ; take the old one off
        sta vph
        lda #0
        sta vel
        sec
        rts
.new    ldx vwant
        stx von
        stx csel
        lda #0
        sta cturn
        sta wtime
        sta vel
        lda #2
        sta vph
        sta wline
        ldy #7                  ; its note
        cpx #VIEWS-1
        bcs .web
        RELATION
        tay
        bpl .r
.web    lda #1
        sta wseen
        lda #$FF
.r      sta vrel
        lda .note,y
        sta AUDF1
        lda #4
        sta AUDC1
        lda #7
        sta AUDV1
        lda #SFX_HUSH
        sta sfx+1
        lda #12
        sta sfxt+1
        lda #SFX_MOVE
        jsr Play0
        sec
        rts
.note   .byte 19, 26, 17, 31, 14, 23, 29, 11
.piece  ldy vel
        inc vel
        lda von
        cmp #VIEWS-1
        bne .pair
        cpy #5
        beq .fin
        tya
        clc
        adc #3                  ; each line of the five has a circle of its own
        tax
        bne .line
.fin    lda vph
        lsr
        bcc .on
        lda #$FF
        sta von
.on     lda #0
        sta vph
        sec
        rts
.pair   cpy #1
        bcc .first
        beq .second
        cpy #3
        beq .fin
        jsr TwApart             ; the line, if there is room for one
        bcc .done
        ldy von
        ldx #2
.line   jsr TwLine
.done   sec
        rts
.first  ldy von
        ldx #0
        lda.wy mine,y
        bpl .sym
.second jsr TwApart             ; the friend's: beside it, or in the middle
        ldx #0
        bcs .side
        inx
.side   ldy von
        lda.wy their,y
.sym    jsr TwSymbol
        sec
        rts

; TwEnd: stop A on circle X. ax = how far across, A = how far down. Changes Y.
        SUBROUTINE
TwEnd   tay
        lda TwRingLo,x
        sta sptr
        lda TwRingHi,x
        sta sptr+1
        lda (sptr),y
        sta ax
        tya
        clc
        adc #18
        cmp #72
        bcc .q
        sbc #72
.q      tay
        lda (sptr),y
        rts

; TwApart: carry set if the view's two symbols can both be on the outer circle.
        SUBROUTINE
TwApart ldx von
        lda mine,x
        ldx #0
        jsr TwEnd
        sta ly
        lda ax
        sta lx
        ldx von
        lda their,x
        ldx #0
        jsr TwEnd
        sec
        sbc ly
        clc
        adc #6
        cmp #13
        bcs .out
        lda ax
        sec
        sbc lx
        clc
        adc #7
        cmp #15
.out    rts

; TwSymbol: turn over the view's symbol at stop A of circle X.
        SUBROUTINE
TwSymbol
        jsr TwEnd
        eor #$FF
        sec
        adc #82
        sta low                 ; the kernel's index of its bottom row
        lda ax
        sec
        sbc #4
        sta bk
        and #7
        sta bj
        lda von                 ; seven bytes a symbol
        asl
        asl
        asl
        sec
        sbc von
        tax
        ldy #0
.c      lda TwSymbols,x
        sta.wy dots,y
        lda #0
        sta.wy dots+7,y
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
        lda bk
        lsr
        lsr
        lsr
        tax
        jsr AsXor
        lda #<(dots+7)
        sta sptr
        inx
        jmp AsXor

; TwLine: begin the line between body Y's two stops on circle X. TwDots does the rest.
        SUBROUTINE
TwLine  sty bk
        stx bj
        lda.wy their,y
        jsr TwEnd
        sta lerr                ; the far end, for now
        lda ax
        sta lmin
        ldy bk
        ldx bj
        lda.wy mine,y
        jsr TwEnd
        sta ly
        lda ax
        sta lx
        ldx #1
        lda lmin
        sec
        sbc lx
        bcs .x
        eor #$FF
        adc #1
        ldx #$FF
.x      stx lsx
        sta lmaj
        ldx #1
        lda lerr
        sec
        sbc ly
        bcs .y
        eor #$FF
        adc #1
        ldx #$FF
.y      stx lsy
        ldx #1
        cmp lmaj
        bcc .wide
        beq .wide
        ldy lmaj
        sta lmaj
        tya
        dex
.wide   sta lmin
        stx lxm
        lda lmaj
        lsr
        sta lerr
        ldx lmaj
        inx
        stx lcnt
        rts

; TwDots: up to eight of its dots.
        SUBROUTINE
TwDots  lda #8
        sta bj
.d      lda #84
        sec
        sbc ly
        tay
        lda lx
        and #7
        tax
        lda .bit,x
        sta bi
        lda lx
        lsr
        lsr
        lsr
        tax
        lda bi
        jsr AsDot
        ldx lxm
        lda lerr
        sec
        sbc lmin
        bcs .same
        adc lmaj                ; a step both ways
        sta lerr
        jsr .down
        jmp .over
.same   sta lerr
        dex
        beq .over
        jsr .down
        jmp .n
.over   lda lx
        clc
        adc lsx
        sta lx
.n      dec lcnt
        beq .out
        dec bj
        bne .d
.out    rts
.down   lda ly
        clc
        adc lsy
        sta ly
        rts
.bit    .byte $80, $40, $20, $10, $08, $04, $02, $01

; TwSay: half of the top line.
        SUBROUTINE
TwSay   dec wline               ; 1 the left half, 0 the right
        ldx von
        cpx #VIEWS-1
        bcc .pair
        lda cturn
        asl
        adc #TWWEB+1
        sec
        sbc wline
        jmp .put
.pair   ldy cturn
        beq .name
        lda wline
        beq .sign
        tya
        clc
        adc #TWYOURS-1
        bne .put
.sign   RELATION
        ldy bj
        lda cturn
        lsr
        bcs .s
        ldy bi
.s      tya
        jmp .put
.name   lda wline
        beq .rel
        txa
        clc
        adc #TWBODY
        bne .put
.rel    lda vrel
        clc
        adc #TWREL
.put    sta bi                  ; 12 times it
        asl
        adc bi
        sta bi
        lda #0
        sta bj
        asl bi
        rol bj
        asl bi
        rol bj
        lda bi
        clc
        adc #<TwWords
        sta tptr
        lda bj
        adc #>TwWords
        sta tptr+1
        lda #0
        sta trow
        ldx wline
        bne .l
        lda #12
.l      sta tcol
        lda #12
        sta tlen
        lda #SL_PWORDS
        sta dslice
        jmp AsStr

; ---------------------------------------------------------------- colour
; The relation's colour, brightest in the middle, or a rainbow.
        SUBROUTINE
TwColours
        ldx #24
        ldy vrel
        bmi .rain
        lda TwHue,y
        sta bi
.c      lda .grad,x
        ora bi
        ldy .zone,x
        sta.wy zc,y
        dex
        bpl .c
        bmi .top
.rain   stx bi
        lda frame
        lsr
        lsr
        clc
        adc bi
        and #$0F
        tay
        lda NRain,y
        ldy .zone,x
        sta.wy zc,y
        dex
        bpl .rain
.top    lda #$0E                ; white, and yellow for what the stick and fire do
        ldx von
        cpx #VIEWS-1
        bcc .h
        ldx cturn
        beq .h
        lda #$1C
.h      sta zc+Z_HEAD
        rts
.zone   .byte 21, 22, 23, 24, 25, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19
.grad   .byte 6, 6, 8, 8, 8, 10, 10, 10, 12, 12, 12, 14, 14, 14, 12, 12, 12, 10, 10, 10, 8, 8, 8, 6, 6

        include "pairs_wheel.inc"
