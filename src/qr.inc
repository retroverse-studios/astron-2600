; qr.inc: the date as a QR code, for a phone to take to the web page. The kit's
; room 7. Slice 21, with the squares' places in slice 22.
;
; tools/qr.py is the same thing in Python, and says how a code is made. The
; code of an empty message is copied to a bank of the cartridge's RAM. Then the
; message goes in, a byte at a time: each 1 in it turns one square over, and
; the block's correction bytes, in qec, take the byte in as well. So the code
; can be seen to settle.
;
; The squares are playfield, 4 dots wide and QR_LINES high, solid and dark on
; light, because a phone has to read them. The kernel runs from the RAM, beside
; the squares it reads: with them in the window no slice can be. It is taller
; than the kit's picture, so this room ends its picture-off work early.
;
; Everything another room left in the zero page is put away on the way in and
; back on the way out, so fire goes back to the menu and all is as it was.

RAM_QR   = 2                    ; the RAM bank
QR_LINES = 5                    ; a square's height
QR_QUIET = 14                   ; light lines above and below
QR_EARLY = 8                    ; the picture starts this many turns of the timer early,
QR_OS    = 44                   ; and this is what is left for the work under it
QR_LIGHT = $0E
QR_DARK  = $80
K_SAVE   = 32                   ; where in RAM_KEEP the zero page goes

qec     = zc                    ; the correction bytes; before that, the date's digits
qstep   = sign                  ; what to do next
qi      = cusp                  ; how far it has got
qready  = stop                  ; 1: there is a code to show
qk      = ROOM0                 ; the byte of the message
qb      = ROOM0+1               ; and its bits, as they go
qv      = ROOM0+2               ; the bytes that change, QR_VARS of them
QSUB_LEN = 32
qsub    = ROOM0+2+QR_VARS       ; routines that must run while the RAM is in the window
QROOM_END = qsub+QSUB_LEN
        IF QROOM_END > $F4
            ECHO "the QR code's variables are too many"
            ERR
        ENDIF
qput    = qsub+QrSubPut-QrSub   ; A to byte X of the RAM
qpage   = qsub+QrSubPage-QrSub  ; its page
qturn   = qsub+QrSubTurn-QrSub  ; the dots qmask of byte X turned over
qmask   = qsub+QrSubMask-QrSub
qshow   = qsub+QrSubShow-QrSub
qmargin = low                   ; turns of the timer to leave
qn      = rows                  ; how many digits there are

QR_CHUNK = 32
QS_BASE  = 0                    ; copy the empty code,
QS_KERN  = 1                    ; and the kernel
QS_DIGIT = 2                    ; the dates' digits, scrambled,
QS_BITS  = 3                    ; as bits
QS_CODE  = 4                    ; the bytes, one at a time
QS_DONE  = 5
        org SL_QR * $800
        rorg $F000

        SUBROUTINE
QrInit  ldx #ROOM1_END-sign-1+K_SAVE
.s      lda sign-K_SAVE,x
        jsr KeepA
        dex
        cpx #K_SAVE
        bcs .s
        ldx #QrSubEnd-QrSub-1
.c      lda QrSub,x
        sta qsub,x
        dex
        bpl .c
        lda #0
        sta qstep
        sta qi
        sta qready
        lda #SFX_GO
        jmp Play0

        SUBROUTINE
QrWork  tax
        beq .first
        lda nextroom            ; on the way out: the variables are another room's
        bpl .out
        ldx #0
        lda qstep               ; the code is there from half way through a frame, never sooner
        cmp #QS_CODE
        bcc .m
        lda #1
        sta qready
        bne .m
.first  jsr Sound
        jsr QrInput
        lda nextroom
        bpl .out
        ldx qready
        beq .m
        ldx #QR_EARLY+4
.m      stx qmargin
.units  ldy qstep
        cpy #QS_DONE
        bcs .end
        lda INTIM
        bmi .end
        sec
        sbc qmargin
        bcc .end
        cmp QrNeed,y
        bcc .end
        jsr .do
        jmp .units
.end    lda qmargin             ; the first part, with a code on show: wait for the
        beq .out                ; same moment every frame, and stop the clock early
.w      lda INTIM
        cmp #QR_EARLY+2
        bne .w
        lda #1
        sta TIM64T
.out    rts
QrNeed  .byte 34, 34, 34, 14, 24           ; turns of the timer, for each qstep
.do     lda .hi,y
        pha
        lda .lo,y
        pha
        rts
.lo     .byte <(QrCopy-1), <(QrCopy-1), <(QrDigits-1), <(QrBits-1), <(QrByte-1)
.hi     .byte >(QrCopy-1), >(QrCopy-1), >(QrDigits-1), >(QrBits-1), >(QrByte-1)

; Fire: back to what next, with everything as it was. RESET, SELECT: another date.
        SUBROUTINE
QrInput lda btnNew
        beq .out
        ldy #4
        and #$03
        beq .go
        lda #0
        ldx #K_FRIEND
        jsr KeepA
        ldy #0
.go     sty nextroom
        ldx #ROOM1_END-sign-1+K_SAVE
.g      jsr GetPlace
        sty sign-K_SAVE,x
        dex
        cpx #K_SAVE
        bcs .g
.out    rts

; ---------------------------------------------------------------- the pieces
        SUBROUTINE
QrCopy  ldx qi
.c      lda qstep
        bne .k
        lda QrBase,x
        bcc .p
        bcs .p
.k      lda QrKern,x
.p      jsr qput
        inx
        ldy qstep
        txa
        cmp .len,y
        beq .next
        and #QR_CHUNK-1
        bne .c
        stx qi
        rts
.next   lda #0
        sta qi
        inc qstep
        lda #$F5                ; the kernel goes a page on
        sta qpage
        rts
.len    .byte QR_N*6, QrKernEnd-QrKern

; The digits, year first: the first person's date, if there are two, and this one.
; Three more go before them, from the clock at the moment the code was asked for.
; Then they are scrambled, so the link does not show a birthday to anybody who
; only sees it: each has the scrambled one before it and the one three before
; added, and the tens dropped. The page does the same backwards.
        SUBROUTINE
QrDigits
        inc qstep
        lda frame
        ldx #0
        jsr .two                ; its tens, which can be over 9, and its last digit
        lda qec
        jsr .key
        sta qec
        lda frame
        lsr
        lsr
        lsr
        lsr
        jsr .key
        sta qec+2
        ldx #K_FRIEND
        jsr GetPlace
        ldx #3
        cpy #2
        bne .now
        ldx #K_DATE+1
        jsr GetPlace
        sty bi                  ; the month
        inx
        jsr GetPlace
        sty bj                  ; the year
        inx
        jsr GetPlace            ; the day
        ldx #3
        jsr .date
.now    lda mon
        sta bi
        lda yr
        sta bj
        ldy eday
        jsr .date
        stx qn                  ; how many: 11 or 19
        ldx #3
.s      lda qec,x
        clc
        adc qec-1,x
        adc qec-3,x
        jsr .key
        sta qec,x
        inx
        cpx qn
        bne .s
        rts
.key    cmp #10                 ; the last digit of it
        bcc .k
        sbc #10
        bcs .key
.k      rts
.date   sty bk
        lda bj                  ; 19 or 20, and the rest of the year
        ldy #19
        cmp #100
        bcc .y
        sbc #100
        iny
.y      pha
        tya
        jsr .two
        pla
        jsr .two
        lda bi
        jsr .two
        lda bk
.two    ldy #0
.t      cmp #10
        bcc .u
        sbc #10
        iny
        bne .t
.u      sty qec,x
        inx
        sta qec,x
        inx
        rts

; The bits. First the message's own mark and how many digits, then three digits
; at a time, then nothing, to the end of the byte, and filler. qi: 0, then 1 and the digits done.
        SUBROUTINE
QrBits  ldx qi
        bpl .on
        jmp .last
.on     bne .three
        stx qk                  ; the byte of qv being filled
        lda #1 << (QR_VAR_BITS & 7)  ; its first bits never change
        ora #QR_VAR_HEAD
        sta qb
        lda qn                  ; 0001, and the count in ten bits
        asl
        asl
        sta bi
        lda #$10
        sta bj
        ldy #14
        inc qi
        bne .add
.three  dex
        lda #0
        sta bi
        sta bj
        cpx qn
        bcc .d
        ldy #4                  ; no more: four noughts
        lda #$FF
        sta qi
        bne .add
.d      lda bi                  ; ten times what there is
        asl
        rol bj
        sta bk
        ldy bj
        asl
        rol bj
        asl
        rol bj
        clc
        adc bk
        sta bi
        tya
        adc bj
        sta bj
        lda bi
        clc
        adc qec,x
        sta bi
        bcc .nc
        inc bj
.nc     inx
        cpx qn
        bcs .short
        txa                     ; a third digit?
        sec
        sbc qi
        cmp #2
        bne .d
        ldy #10
        bne .shift
.short  txa                     ; one, two or three
        sec
        sbc qi
        tay
        lda .bits,y
        tay
.shift  inx
        stx qi
        sty bk                  ; the first bit to the top
        lda #16
        sec
        sbc bk
        tax
.s      asl bi
        rol bj
        dex
        bne .s
.add    asl bi
        rol bj
        rol qb
        bcc .same
        ldx qk
        lda qb
        sta qv,x
        inc qk
        lda #1                  ; a 1 comes out of the top when eight have gone in
        sta qb
.same   dey
        bne .add
        rts
.last   lda qb                  ; and more, to the end of the byte
        cmp #1
        beq .even
.y      asl
        bcc .y
        ldx qk
        sta qv,x
        inc qk
.even   ldx qk                  ; and filler
        lda #$EC
.f      cpx #QR_VARS
        bcs .full
        sta qv,x
        eor #$EC^$11
        inx
        bne .f
.full   lda #0
        sta qk
        sta qi
        sta qn
        inc qstep
        ldx #QR_EC-1
.c      sta qec,x
        dex
        bpl .c
        rts
.bits   .byte 4, 7, 10

; Half of the work on one byte, qk of the message or of the correction: qn is 1
; when the correction has it, and its squares are still to turn.
        SUBROUTINE
QrByte  dec qn
        beq .turn
        lda #1
        sta qn
        ldx qk
        cpx #QR_BLOCK
        bcc .data
        lda qec-QR_BLOCK,x
        sta qb
        rts
.data   lda QrData,x
        cpx #QR_VAR
        bcc .got
        cpx #QR_VAR+QR_VARS
        bcs .got
        lda qv-QR_VAR,x
.got    pha
        eor qec                 ; into the correction bytes: down one, and add the
        tax                     ; generator times what fell off
        lda QrLog,x
        sta bi
        stx bj
        ldx #0
.r      lda #0
        ldy bj
        beq .none
        lda QrGen,x
        clc
        adc bi
        adc #0                  ; less 255, if it is over
        tay
        lda QrExp,y
.none   cpx #QR_EC-1
        beq .top
        eor qec+1,x
        sta qec,x
        inx
        bne .r
.top    sta qec,x
        pla
        sta qb
        rts
.turn
        lda #SL_QRPATH
        sta dslice
        lda qk                  ; eight places a byte
        sta sptr
        lda #0
        asl sptr
        rol
        asl sptr
        rol
        asl sptr
        rol
        ora #>QrWhere
        sta sptr+1
        sta bj
        ldy #0
.b      asl qb
        bcc .no
        lda bj
        sta sptr+1
        jsr Peek
        sta bi
        lda sptr
        pha
        clc
        adc #<QrBit
        sta sptr
        lda bj
        adc #>(QrBit-QrWhere)
        sta sptr+1
        jsr Peek
        sta qmask
        pla
        sta sptr
        ldx bi
        sty bi
        jsr qturn
        ldy bi
.no     iny
        cpy #8
        bne .b
        inc qk
        lda qk
        cmp #QR_BYTES
        bcc .out
        inc qstep
        lda #SFX_WIN
        jmp Play1
.out    and #3
        bne .q
        lda #SFX_TICK
        jmp Play1
.q      rts

; ---------------------------------------------------------------- run from the zero page
QrSub
QrSubPut  = *
        ldy #RAM_QR
        sty $3E
QrSubPage = *+2
        sta $F400,x
        jmp AsBack
QrSubTurn = *
        lda #RAM_QR
        sta $3E
        lda $F000,x
QrSubMask = *+1
        eor #0
        sta $F400,x
        jmp AsBack
QrSubShow = *
        lda #RAM_QR
        sta $3E
        jmp $F100               ; QrKern's copy
QrSubEnd
        IF QrSubEnd - QrSub != QSUB_LEN
            ECHO "QSUB_LEN should be", [QrSubEnd - QrSub]d
            ERR
        ENDIF

; ---------------------------------------------------------------- the picture
        SUBROUTINE
QrKernel
        lda nextroom            ; on the way out, the variables are another room's
        bpl .none
        lda qready
        bne .q
.none   jmp AsKernel            ; nothing yet: the kit's picture, which is empty
.q      jmp qshow

; Copied to $F100 of the RAM and run there: nothing in it names a place of its own.
QrKern  lda #QR_DARK
        sta COLUPF
        ldx #QR_QUIET
        lda #QR_LIGHT
        sta WSYNC
        sta COLUBK
.above  sta WSYNC
        dex
        bne .above
        ldy #QR_N-1
.row    ldx #QR_LINES
.line   sta WSYNC
        lda $F000,y             ; 4
        sta PF0                 ; 7
        lda $F000+QR_N,y        ; 11
        sta PF1                 ; 14
        lda $F000+QR_N*2,y      ; 18
        sta PF2                 ; 21
        lda $F000+QR_N*3,y      ; 25
        nop
        nop                     ; 29
        sta PF0                 ; 32: after the left side's has gone by
        lda $F000+QR_N*4,y      ; 36
        bit bi                  ; 39
        sta PF1                 ; 42
        lda $F000+QR_N*5,y      ; 46
        nop
        nop                     ; 50
        sta PF2                 ; 53
        dex                     ; 55
        bne .line               ; 58
        dey
        bpl .row                ; 62
        sta WSYNC
        lda #0
        sta PF0
        sta PF1
        sta PF2
        ldx #QR_QUIET-1
.below  sta WSYNC
        dex
        bne .below
        sta WSYNC
        stx COLUBK
        lda #2
        sta VBLANK
        lda #QR_OS
        sta TIM64T
        jmp Overscan+9          ; the kit's work, with this timer in place of its own
QrKernEnd

        include "qr_base.inc"
        ALIGN 256
        include "qr_logs.inc"
