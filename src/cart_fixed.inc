; This cartridge's own routines in the fixed slice: what must run while the
; cartridge's RAM, or a slice of data, is in the window instead of the program.
; The kernel, the copies and the sounds are NUMERON's (retroverse-studios/numeron-2600),
; which had them from Many Worlds.
;
;   AsKernel  the picture, with a colour for every row, in scanlines
;   AsCol     a column of a picture, from a data slice to the RAM
;   AsOr      the same, added to what is there
;   AsXor     seven bytes that turn dots over
;   FarGo     a routine in another slice. FarEph: a piece of ephem.inc's sums
;   AsDot     dots of one byte turned over
;   AsStr     words from a data slice to the picture
;   AsPut     one byte to the picture
;   KeepPlace, GetPlace  a body's place on the chart
;   Peek      one byte of a data slice
;   Sound, Play0, Play1   the two voices

; The zone of each row, by the kernel's index: 79 - row.
; Rows 0-5 the top line; 6-17 the middle line, in four zones; 18-19 the mark;
; 20-79 the wheel, in 20 zones of three rows.
        IF >* != >(* + 79)
            ALIGN 256
        ENDIF
.z      SET 19
ZoneOf
        REPEAT 20
        .byte .z, .z, .z
.z      SET .z - 1
        REPEND
        ds 2, Z_UND
        ds 3, Z_MID+3
        ds 3, Z_MID+2
        ds 3, Z_MID+1
        ds 3, Z_MID
        ds 6, Z_HEAD
        IF >ZoneOf != >(ZoneOf + 79)
            ECHO "ZoneOf crosses a page: the kernel's ldx would take a cycle more"
            ERR
        ENDIF

; ---------------------------------------------------------------- the kernel
; The kit's scanline picture (kit/KIT.md, "Scanlines, not flicker") with a
; colour for each row, set while the beam is still left of the picture. The
; top line of a row shows the even strips and the bottom line the odd ones,
; so nothing flickers. An HMOVE at the start of the bottom line moves the
; players 8 dots right, and one at its very end, cycle 73, moves them back.
AsKernel
        lda #RAM_PIC
        sta $3E
        ldy #79
        IF (<*) > $94           ; the loop must not cross a page
            jmp .go
            ALIGN 256
        ENDIF
.go     sta WSYNC
AsS     ldx ZoneOf,y            ; 4
        lda zc,x                ; 8
        sta COLUP0              ; 11
        sta.w COLUP1            ; 15
        lda COL0,y              ; 19
        sta GRP0                ; 22
        lda COL2,y              ; 26
        sta GRP1                ; 29
        ldx COL8,y              ; 33
        lda COL4,y              ; 37
        sta GRP0                ; 40
        lda COL6,y              ; 44
        sta GRP1                ; 47
        stx GRP0                ; 50
        lda COL10,y             ; 54
        sta GRP1                ; 57
        lda #$80                ; 59
        sta HMP0                ; 62
        sta HMP1                ; 65
        sta WSYNC
        sta HMOVE               ; 3
        lda COL1,y              ; 7
        sta GRP0                ; 10
        lda COL3,y              ; 14
        sta GRP1                ; 17
        ldx COL9,y              ; 21
        jsr Return              ; 33: time to pass. The stack is empty here
        bit frame               ; 36
        lda COL5,y              ; 40
        sta GRP0                ; 43
        lda COL7,y              ; 47
        sta GRP1                ; 50
        stx GRP0                ; 53
        lda COL11,y             ; 57
        sta GRP1                ; 60
        lda #0                  ; 62
        sta HMP0                ; 65
        sta HMP1                ; 68
        dey                     ; 70
        sta HMOVE               ; 73: late, so 0 is 8 dots left
        bpl AsS                 ; 76, the next line's 0
        IF >AsS != >*
            ECHO "AsKernel's loop crosses a page: the branch back would take a cycle more"
            ERR
        ENDIF
        jmp HiOff

; ---------------------------------------------------------------- copies
; AsCol: rows+1 bytes from sptr, in slice dslice, to column X (0-11) of the
; picture, bottom row first, from the kernel's index `low` up.
        SUBROUTINE
AsCol   lda ColWLo,x
        clc
        adc low
        sta wp
        lda ColWHi,x
        sta wp+1
        ldy rows
.c      ldx dslice
        stx $3F
        lda (sptr),y
        ldx #RAM_PIC
        stx $3E
        sta (wp),y
        dey
        bpl .c
AsBack  lda curslice
        sta $3F
        rts

; AsOr: as AsCol, but the dots are added to those already there.
        SUBROUTINE
AsOr    lda ColWLo,x
        clc
        adc low
        sta wp
        sta rp
        lda ColWHi,x
        sta wp+1
        and #$FB                ; where the same byte is read
        sta rp+1
        ldy rows
.c      ldx dslice
        stx $3F
        lda (sptr),y
        ldx #RAM_PIC
        stx $3E
        ora (rp),y
        sta (wp),y
        dey
        bpl .c
        jmp AsBack

; AsXor: seven bytes from sptr, in the zero page, turn over the dots of column X.
        SUBROUTINE
AsXor   lda ColWLo,x
        clc
        adc low
        sta wp
        sta rp
        lda ColWHi,x
        sta wp+1
        and #$FB
        sta rp+1
        lda #RAM_PIC
        sta $3E
        ldy #6
.c      lda (sptr),y
        eor (rp),y
        sta (wp),y
        dey
        bpl .c
        jmp AsBack

; FarGo: call the routine at the start of slice A, and come back to the caller's.
; FarEph: a piece of ephem.inc's work.
FarEph  lda #SL_EPH
FarGo   sta curslice
        sta $3F
        jsr $F000
        ldx room                ; not the stack: there is no byte of it to spare
        lda RoomSlice,x
        sta curslice
        sta $3F
        rts

; AsDot: turn over the dots of mask A in column X (0-11), kernel index Y.
AsDot   pha
        lda ColWLo,x
        sta wp
        sta rp
        lda ColWHi,x
        sta wp+1
        and #$FB
        sta rp+1
        lda #RAM_PIC
        sta $3E
        pla
        eor (rp),y
        sta (wp),y
        jmp AsBack

; AsStr: tlen characters from tptr, in slice dslice, at tcol, trow. DrawStr
; puts curslice back after every pair, so for this call curslice is dslice.
        SUBROUTINE
AsStr   lda curslice
        pha
        lda dslice
        sta curslice
        sta $3F
        jsr DrawStr
        pla
        sta curslice
        sta $3F
        rts

; AsPut: byte A to column X (0-11), kernel index Y (79 - row).
        SUBROUTINE
AsPut   pha
        lda ColWLo,x
        sta wp
        lda ColWHi,x
        sta wp+1
        lda #RAM_PIC
        sta $3E
        pla
        sta (wp),y
        jmp AsBack

; The ten bodies' places on the chart, in a RAM bank of their own: the kit
; clears the picture's between rooms. KeepPlace: estop is body X's. GetPlace: Y = it.
; KeepA: A as byte X. The bytes after the ten are K_FRIEND and the rest, in game_zp.inc.
KeepPlace
        lda estop
KeepA   tay
        lda #RAM_KEEP
        sta $3E
        tya
        sta $F400,x
        jmp AsBack
GetPlace
        lda #RAM_KEEP
        sta $3E
        ldy $F000,x
        jmp AsBack

; Peek: A = the byte at sptr,Y in slice dslice. Changes X.
Peek    ldx dslice
        stx $3F
        lda (sptr),y
        ldx curslice
        stx $3F
        rts

; ---------------------------------------------------------------- sound
IDLE_TURNS = 28                 ; of 256 frames: two minutes
; Two voices. A sound is a list of steps: tone, pitch, volume, frames. 0 frames ends it.
        SUBROUTINE
Play0   ldx #0
        beq .p
Play1   ldx #1
.p      sta sfx,x
        lda #0
        sta sfxt,x
        rts

; Every room calls Sound once a frame, so it also counts how long nothing has
; been touched: after two minutes, the title.
        SUBROUTINE
Sound   lda joy
        ora btn
        bne .busy
        lda frame
        bne .go
        inc idle
        lda idle
        cmp #IDLE_TURNS
        bcc .go
        lda room
        cmp #3
        beq .busy
        lda #3
        sta nextroom
.busy   lda #0
        sta idle
.go     ldx #1
.v      lda sfxt,x
        beq .next
        dec sfxt,x
        jmp .n
.next   ldy sfx,x
        beq .n
        lda SfxTab+3,y
        beq .stop
        sta sfxt,x
        lda SfxTab,y
        sta AUDC0,x
        lda SfxTab+1,y
        sta AUDF0,x
        lda SfxTab+2,y
        sta AUDV0,x
        tya
        clc
        adc #4
        sta sfx,x
        bne .n
.stop   sta AUDV0,x
        sta sfx,x
.n      dex
        bpl .v
        rts

SfxTab  .byte 0
SFX_HUSH  = * - SfxTab
        .byte 0, 0, 0, 0
SFX_TICK  = * - SfxTab
        .byte 4, 17, 5, 1,   0, 0, 0, 0
SFX_MOVE  = * - SfxTab
        .byte 12, 14, 6, 2,  0, 0, 0, 0
SFX_GO    = * - SfxTab
        .byte 4, 29, 6, 5,   4, 23, 6, 5,   4, 19, 6, 9,   0, 0, 0, 0
SFX_WIN   = * - SfxTab
        .byte 4, 29, 8, 7,   4, 23, 8, 7,   4, 19, 8, 7,   4, 14, 9, 14,  4, 19, 7, 7,   4, 14, 9, 30,  4, 14, 4, 14,  0, 0, 0, 0
SFX_LOOK  = * - SfxTab          ; the title: up it goes
        .byte 4, 31, 6, 4,   4, 26, 7, 4,   4, 20, 7, 4,   4, 15, 8, 4,   4, 12, 8, 4,   4, 9, 8, 8,   4, 9, 4, 8,   4, 9, 2, 10,   0, 0, 0, 0
SFX_WIN2  = * - SfxTab          ; under it
        .byte 12, 19, 7, 14, 12, 15, 7, 14, 12, 19, 7, 21, 12, 9, 7, 30,  12, 9, 3, 14,  0, 0, 0, 0


; How far each zone of the wheel is from its middle, and the rainbow.
ZDist   .byte 9, 8, 7, 6, 5, 4, 3, 2, 1, 0, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9
NRain   .byte $1A, $2A, $3A, $4A, $5A, $6A, $7A, $8A, $9A, $AA, $BA, $CA, $DA, $EA, $FA, $1C

; A click as the Sun passes each line, higher round the wheel.
ClickAt
.k      SET 0
        REPEAT 12
        .byte 28-.k, 0, 0, 0, 0, 0
.k      SET .k + 1
        REPEND
