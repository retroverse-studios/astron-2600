; ephem.inc: where a body was, a piece at a time. Slice 3, called through FarEph.
;
; tools/sky.py is the same in Python, and says how it works. In short: the
; sign comes from lists of the days it changed (slices 4 to 9), and is exact;
; the place comes from a small orbit, and is moved into the sign if it falls
; just outside. An angle has 65536 parts to the circle.
;
; Set body and estep = 0, then call until estep is $FF. A call takes at most
; EPH_TICKS. esign is then the sign at the start of the day, eflag 0 or, if
; it changed that day, $10 (on a sign) or $30 (back one), estop the place.
; en, eb and esun must be kept from one body to the next: EphDate sets them.

EPH_TICKS = 40

mk      = bk                    ; scratch, all of it free between calls
mlo     = low
mhi     = r0
sneg    = r1
add0    = bi                    ; three bytes, while Mean works
add1    = bj
add2    = r2
nlo     = t0
nhi     = mb

        SUBROUTINE
EphStep ldx estep
        inc estep
        lda .hi,x
        pha
        lda .lo,x
        pha
        rts
.lo     .byte <(EphSign-1), <(EphList-1), <(EphMean-1), <(EphSwing-1), <(EphPlace-1), <(EphStop-1), <(EphDate-1), <(EphSun-1), <(EphSun2-1)
.hi     .byte >(EphSign-1), >(EphList-1), >(EphMean-1), >(EphSwing-1), >(EphPlace-1), >(EphStop-1), >(EphDate-1), >(EphSun-1), >(EphSun2-1)
ES_LIST = 1
ES_DATE = 6                     ; start here for a new date

; EphDate: yr, mon and eday to en, a day in a block of 16 years, and eb, the block.
        SUBROUTINE
EphDate lda yr
        lsr
        lsr
        lsr
        lsr
        sta eb
        lda yr
        and #15
        tax
        clc
        adc #3
        lsr
        lsr                     ; leap days before this year
        clc
        adc eday
        sta en                  ; at most 35
        lda #0
        sta en+1
        cpx #0
        beq .y0
.y      lda en
        clc
        adc #<365
        sta en
        lda en+1
        adc #>365
        sta en+1
        dex
        bne .y
.y0     ldx mon
        lda en
        clc
        adc CumLo-1,x
        sta en
        lda en+1
        adc CumHi-1,x
        sta en+1
        cpx #3
        bcc .early
        lda yr
        and #3
        beq .less
        jsr .less               ; no 29 February. 1900 is counted as if it had one,
        jmp .less
.early  lda yr                  ; so its first two months are a day late
        beq .out
.less   lda en                  ; days count from 0
        bne .l
        dec en+1
.l      dec en
.out    rts

CumLo   .byte 0, 31, 60, 91, 121, 152, 182, 213, 244, <274, <305, <335
CumHi   .byte 0, 0, 0, 0, 0, 0, 0, 0, 0, >274, >305, >335

; EphSun: where the Sun is on its circle, once for all the planets.
        SUBROUTINE
EphSun  ldx #0
        jmp Mean
EphSun2 ldy #0
        jsr Swing
        lda ea
        sta esun
        lda ea+1
        sta esun+1
        lda #$FF
        sta estep
        rts

; ---------------------------------------------------------------- the lists
; EphSign: find the list. The next calls read it, until it has passed the day.
        SUBROUTINE
EphSign lda #0
        ldx body
        clc
.m      dex                     ; 13 blocks a body, from the Moon
        beq .got
        adc #13
        bne .m
.got    adc eb
        tax
        lda ListLo,x
        sta sptr
        lda ListHi,x
        pha
        lsr
        lsr
        lsr
        sta dslice
        pla
        and #7
        ora #$F0
        sta sptr+1
        jsr Next                ; its first byte
        ldx #0
        stx eflag
        stx ecum+1
        ldy body
        dey
        beq .moon
        sta esign
        stx ecum
        rts
.moon   pha
        and #15
        sta esign
        pla
        lsr
        lsr
        lsr
        lsr
        sta ecum
        lda #$FF
        sta eodd
        jsr Next                ; days that the bits have wrong
        sta mk
        beq .none
.o      jsr Next
        sta mlo
        jsr Next
        sta mhi
        and #31
        cmp en+1
        bne .no
        lda mlo
        cmp en
        bne .no
        lda mhi
        sta eodd
.no     dec mk
        bne .o
.none   rts

; Next: the next byte of the list, in A.
Next    ldy #0
        jsr Peek
        inc sptr
        bne .n
        inc sptr+1
.n      rts

; EphList: some more of it.
        SUBROUTINE
EphList ldx body
        dex
        bne .planet
        jmp .moon
.planet lda #9
        sta mk
.next   jsr Next
        cmp #$FF
        beq .out
        cmp #$FE
        beq .long
        lsr
        ldx #0
        stx mhi
        ldx #$10                ; on a sign,
        bcc .add
        ldx #$30                ; or back
        bne .add
.long   jsr Next
        sta mlo
        jsr Next
        ldx #$10
        asl
        bcc .f
        ldx #$30
.f      lsr
        sta mhi
        lda mlo
.add    clc
        adc ecum
        sta ecum
        lda ecum+1
        adc mhi
        sta ecum+1
        lda en                  ; past the day? on it?
        cmp ecum
        bne .ne
        lda en+1
        cmp ecum+1
        bne .ne
        stx eflag
        beq .out
.ne     lda en
        cmp ecum
        lda en+1
        sbc ecum+1
        bcc .out
        jsr Turn
        dec mk
        bne .next
.again  lda #ES_LIST
        sta estep
.out    rts

.moon   lda #11                 ; the Moon: eight changes a byte, 16 days and one more for each bit
        sta mk
.byte   jsr Next
        sta mlo
        and #15
        tax
        lda Ones,x
        sta mhi
        lda mlo
        lsr
        lsr
        lsr
        lsr
        tax
        lda Ones,x
        clc
        adc mhi
        adc #16
        adc ecum
        tax
        lda ecum+1
        adc #0
        tay                     ; would that pass the day?
        lda en
        stx mhi
        cmp mhi
        tya
        sta sneg
        lda en+1
        sbc sneg
        bcc .bits
        stx ecum
        sty ecum+1
        lda esign
        sec
        sbc #4                  ; 8 on
        bcs .s
        adc #12
.s      sta esign
        dec mk
        bne .byte
        beq .again
.bits   lda en
        cmp ecum
        lda en+1
        sbc ecum+1
        bcc .past
        lda en
        cmp ecum
        bne .bit
        lda en+1
        cmp ecum+1
        beq .on
.bit    ldx #$10
        jsr Turn
        lsr mlo
        lda ecum
        adc #2
        sta ecum
        bcc .bits
        inc ecum+1
        bcs .bits
.on     lda #$10
        sta eflag
.past   lda eodd                ; a day the bits have wrong?
        cmp #$FF
        beq .done2
        ldx #0
        stx eflag
        asl
        bcc .nof
        ldx #$10
        stx eflag
.nof    asl
        ldx #$30
        bcs .t
        asl
        ldx #$10
        bcc .done2
.t      jmp Turn
.done2  rts

; Turn: esign on one if X is $10, back one if $30.
        SUBROUTINE
Turn    cpx #$10
        beq .on
        dec esign
        bpl .out
        lda #11
        sta esign
.out    rts
.on     inc esign
        lda esign
        cmp #12
        bcc .out
        lda #0
        sta esign
        rts

Ones    .byte 0, 1, 1, 2, 1, 2, 2, 3, 1, 2, 2, 3, 2, 3, 3, 4

; ---------------------------------------------------------------- the sums
; EphMean: a planet's mean place, or the Moon's and how far it is from its nearest point.
        SUBROUTINE
EphMean ldx body
        dex
        beq .moon
        lda body
        clc
        adc #2
        tax
        jmp Mean
.moon   ldx #1                  ; to ex, ey and then ea
        jsr Mean
        lda ea
        sta ex
        lda ea+1
        sta ex+1
        ldx #2
        jsr Mean
        lda ea
        sta ey
        lda ea+1
        sta ey+1
        rts

; EphSwing: a planet's place on its circle. The Moon: its last mean place.
        SUBROUTINE
EphSwing
        ldx body
        dex
        beq .moon
        txa
        tay
        jmp Swing
.moon   ldx #3
        jmp Mean

; Mean: row X of the mean places at day en of block eb, to ea.
        SUBROUTINE
Mean    lda RowLo,x
        sta ea
        lda RowHi,x
        sta ea+1
        ldy eb
        beq .day
.b      lda ea
        clc
        adc BlockLo,x
        sta ea
        lda ea+1
        adc BlockHi,x
        sta ea+1
        dey
        bne .b
.day    lda Day0,x
        sta add0
        lda Day1,x
        sta add1
        lda Day2,x
        sta add2
        lda en
        sta nlo
        lda en+1
        sta nhi
        lda #0
        sta mk
.d      lsr nhi
        ror nlo
        bcc .no
        lda mk
        clc
        adc add0
        sta mk
        lda ea
        adc add1
        sta ea
        lda ea+1
        adc add2
        sta ea+1
.no     asl add0
        rol add1
        rol add2
        lda nlo
        ora nhi
        bne .d
        rts

; Swing: ea, the mean place of planet Y (0 the Sun), to its angle at the
; middle of its circle: four rounds of  a = mean + e sin a.
        SUBROUTINE
Swing   lda ea
        sec
        sbc OrbWLo,y
        sta ea
        sta em
        lda ea+1
        sbc OrbWHi,y
        sta ea+1
        sta em+1
        sty nlo
        lda #4
        sta nhi
.r      ldy nlo
        lda OrbE,y
        sta mk
        jsr Wave
        dec nhi
        bne .r
        ldy nlo
        lda ea
        clc
        adc OrbWLo,y
        sta ea
        lda ea+1
        adc OrbWHi,y
        sta ea+1
        rts

; Wave: ea = em + mk sines of ea, in sixteenths.
        SUBROUTINE
Wave    jsr Sine
        jsr Mul
        ldx #4
.s      lsr mhi
        ror mlo
        dex
        bne .s
        bit sneg
        bmi .less
        lda em
        clc
        adc mlo
        sta ea
        lda em+1
        adc mhi
        sta ea+1
        rts
.less   lda em
        sec
        sbc mlo
        sta ea
        lda em+1
        sbc mhi
        sta ea+1
        rts

; Sine: of ea. Its size in A, 0-255; sneg is minus if it is.
Sine    lda ea+1
        sta sneg
        lda ea
        asl
        lda sneg
        rol
        sta mlo
        lda ea
        asl
        asl
        lda mlo
        rol
        bit sneg
        bvc .up
        eor #$FF
.up     tay
        lda SineTab,y
        rts

; Mul: A times mk, to mhi and mlo. Y is kept.
        SUBROUTINE
Mul     sta mlo
        lda #0
        ldx #8
        lsr mlo
.m      bcc .no
        clc
        adc mk
.no     ror
        ror mlo
        dex
        bne .m
        sta mhi
        rts

; EphPlace: a planet as seen from here: its own circle, and the Sun's. To
; ex and ey. The Moon: its three waves, to ea.
        SUBROUTINE
EphPlace
        ldx body
        dex
        beq .moon
        lda OrbXLo,x
        sta ex
        lda OrbXHi,x
        sta ex+1
        lda OrbYLo,x
        sta ey
        lda OrbYHi,x
        sta ey+1
        lda OrbA,x
        jsr .circle
        lda esun
        sta ea
        lda esun+1
        sta ea+1
        ldx body
        dex
        lda OrbS,x
.circle sta mk                  ; add mk times the cosine and the sine of ea
        jsr Sine
        jsr Mul
        ldx #ey-ex
        jsr .add
        lda ea+1
        clc
        adc #$40
        sta ea+1
        jsr Sine
        jsr Mul
        ldx #0
.add    bit sneg
        bmi .less
        lda ex,x
        clc
        adc mlo
        sta ex,x
        lda ex+1,x
        adc mhi
        sta ex+1,x
        rts
.less   lda ex,x
        sec
        sbc mlo
        sta ex,x
        lda ex+1,x
        sbc mhi
        sta ex+1,x
        rts

.moon   lda ea                  ; ex the place, ey the first wave's angle, ea the third's
        sta esv
        lda ea+1
        sta esv+1
        lda ex
        sta em
        lda ex+1
        sta em+1
        lda ey
        sta ea
        lda ey+1
        sta ea+1
        lda #WAVE0
        jsr .wave
        lda esv                 ; the second's is the third less the first
        sec
        sbc ey
        sta ea
        lda esv+1
        sbc ey+1
        sta ea+1
        lda #WAVE1
        jsr .wave
        lda esv
        sta ea
        lda esv+1
        sta ea+1
        lda #WAVE2
.wave   sta mk
        jsr Wave
        lda ea
        sta em
        lda ea+1
        sta em+1
        rts

; EphStop: the angle of ex, ey (the Moon has it in ea already), as one of 72
; stops, and moved to the edge of its sign if it is out of it.
        SUBROUTINE
EphStop lda #$FF
        sta estep
        ldx body
        dex
        bne .sum
        jmp .have
.sum    lda ex+1
        sta add2                ; its sign, for later
        bpl .xp
        ldx #0
        jsr Neg
.xp     lda ey+1
        sta sneg
        bpl .yp
        ldx #ey-ex
        jsr Neg
.yp     ldx #0                  ; which is the smaller?
        ldy #ey-ex
        lda ex
        cmp ey
        lda ex+1
        sbc ey+1
        bcc .xs
        ldx #ey-ex
        ldy #0
.xs     stx nlo                 ; X the smaller, Y the larger
.dbl    lda ex+1,y
        cmp #$40
        bcs .big
        asl ex
        rol ex+1
        asl ey
        rol ey+1
        jmp .dbl
.big    lda ex,y                ; 8 bits of each
        asl
        lda ex+1,y
        rol
        sta mk
        lda ex,x
        asl
        lda ex+1,x
        rol
        ldx #127
        cmp mk
        bcs .q
        ldy #0
        sty mlo
        ldx #7                  ; 7 bits of small over large
.d      asl
        bcs .sub
        cmp mk
        bcc .bit
.sub    sbc mk                  ; the carry is set, both ways here
        sec
.bit    rol mlo
        dex
        bne .d
        ldx mlo
.q      txa
        tay
        lda #<AtanTab
        sta sptr
        lda #>AtanTab
        sta sptr+1
        lda #SL_PICS
        sta dslice
        jsr Peek
        sta mlo
        lsr                     ; up to an eighth of the circle, in 16 bits
        lsr
        lsr
        sta ea+1
        lda mlo
        asl
        asl
        asl
        asl
        asl
        sta ea
        lda nlo                 ; more down than across?
        bne .ac
        lda #$40
        jsr From
.ac     bit add2
        bpl .xok
        lda #$80
        jsr From
.xok    bit sneg
        bpl .have
        lda #0
        jsr From
.have   lda ea+1                ; 72 stops: 9 times it, less the last 13 bits
        sta mlo
        lda #0
        sta mhi
        lda ea
        ldx #3
.t      asl
        rol mlo
        rol mhi
        dex
        bne .t
        clc
        adc ea
        lda mlo
        adc ea+1
        sta mlo
        bcc .c
        inc mhi
.c      lda mlo
        ldx #3
.f      asl
        rol mhi
        dex
        bne .f
        lda mhi
        sta estop
        ldx #$FF                ; the sign that is in
        sec
.s      inx
        sbc #6
        bcs .s
        cpx esign
        beq .out
        stx mk
        lda eflag               ; the other one that day?
        beq .move
        lda esign
        pha
        ldx eflag
        jsr Turn
        ldx esign
        pla
        sta esign
        cpx mk
        beq .out
.move   lda esign               ; no: to the edge it is nearer
        asl
        adc esign
        asl
        sta mk
        lda estop
        sec
        sbc mk
        bcs .m
        adc #72
.m      cmp #36
        lda mk
        bcs .lo
        adc #5
.lo     sta estop
.out    rts

; Neg: ex or ey, X apart, less than nought, to more.
Neg     lda #0
        sec
        sbc ex,x
        sta ex,x
        lda #0
        sbc ex+1,x
        sta ex+1,x
        rts
; From: ea = A * 256 less ea.
From    sta mk
        lda #0
        sec
        sbc ea
        sta ea
        lda mk
        sbc ea+1
        sta ea+1
        rts

        include "eph_tables.inc"
