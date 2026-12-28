; how.inc: how the machine works, on one page. The same in every Fortune Machine.
;
; Down on the title comes here, and fire or the stick goes back. Down again draws a QR code that opens the
; manual on a phone, and anything goes back from that to the page. The page is a picture in the cartridge, not
; in RAM, made by tools/how.py from words/how.txt: 96 dots by 80 rows, with a colour for every row.
; The loop is the lab kit's, less its cursor, which leaves the time to change the colour.
; The code never changes, so its squares are in the cartridge too, as playfield. Its loop is qr.inc's.
; It needs KIT_SCANLINES, a slice of its own and HOW_BACK, the title's room, and nothing else of the cartridge's.

howcode = mw                    ; not 0: the code is up. The kit's scratch, which nothing here uses
HOW_LINES = 5                   ; a square's height
HOW_QUIET = 14                  ; light lines above and below
HOW_EARLY = 8                   ; the code is taller than the kit's picture: it starts this many turns of the timer early,
HOW_OS  = 45                    ; and this is what is left for the work under it

        SUBROUTINE
HowInit lda #0
        sta howcode
        rts

        SUBROUTINE
HowWork cmp #0
        bne .r
        lda joyNew
        ora btnNew
        beq .wait
        ldx howcode
        bne HowInit             ; from the code to the page
        lda joyNew
        and #$20                ; down
        sta howcode
        bne .wait
        lda #HOW_BACK
        sta nextroom
.wait   lda howcode             ; with the code on show, stop the clock early, at the same moment every frame
        beq .r
.w      lda INTIM
        cmp #HOW_EARLY+2
        bne .w
        lda #1
        sta TIM64T
.r      rts

        SUBROUTINE
HowKernel
        ldy #79
        lda howcode
        bne .code
        jmp .row

.code   lda #$80                ; dark blue, on white
        sta COLUPF
        ldx #HOW_QUIET
        lda #$0E
        sta WSYNC
        sta COLUBK
.above  sta WSYNC
        dex
        bne .above
        ldy #HOW_N-1
.square ldx #HOW_LINES
.line   sta WSYNC
        lda HowCode,y           ; 4
        sta PF0                 ; 7
        lda HowCode+HOW_N,y     ; 11
        sta PF1                 ; 14
        lda HowCode+HOW_N*2,y   ; 18
        sta PF2                 ; 21
        lda HowCode+HOW_N*3,y   ; 25
        nop
        nop                     ; 29
        sta PF0                 ; 32: after the left side's has gone by
        lda HowCode+HOW_N*4,y   ; 36
        bit frame               ; 39
        sta PF1                 ; 42
        lda HowCode+HOW_N*5,y   ; 46
        nop
        nop                     ; 50
        sta PF2                 ; 53
        dex                     ; 55
        bne .line               ; 58
        dey
        bpl .square             ; 62
        sta WSYNC
        lda #0
        sta PF0
        sta PF1
        sta PF2
        ldx #HOW_QUIET-1
.below  sta WSYNC
        dex
        bne .below
        sta WSYNC
        stx COLUBK
        lda #2
        sta VBLANK
        lda #HOW_OS
        sta TIM64T
        jmp Overscan+9          ; the kit's work, with this timer in place of its own

        ALIGN 256
.row    sta WSYNC               ; ---- the even strips
        lda How0,y              ; 4
        sta GRP0                ; 7
        lda How2,y              ; 11
        sta GRP1                ; 14
        ldx How8,y              ; 18
        jsr Return              ; 30
        bit frame               ; 33
        lda How4,y              ; 37
        sta GRP0                ; 40
        lda How6,y              ; 44
        sta GRP1                ; 47
        stx GRP0                ; 50
        lda How10,y             ; 54
        sta GRP1                ; 57
        lda #$80                ; 59
        sta HMP0                ; 62
        sta HMP1                ; 65
        nop                     ; 67
        nop                     ; 69
        sta WSYNC               ; ---- 8 dots to the right, the odd strips
        sta HMOVE               ; 3
        lda How1,y              ; 7
        sta GRP0                ; 10
        lda How3,y              ; 14
        sta GRP1                ; 17
        ldx How9,y              ; 21
        lda HowInk,y            ; 25
        sta COLUP0              ; 28: before the sprites begin
        sta COLUP1              ; 31
        bit frame               ; 34
        nop                     ; 36
        lda How5,y              ; 40
        sta GRP0                ; 43
        lda How7,y              ; 47
        sta GRP1                ; 50
        stx GRP0                ; 53
        lda How11,y             ; 57
        sta GRP1                ; 60
        lda #0                  ; 62
        sta HMP0                ; 65
        sta HMP1                ; 68
        dey                     ; 70
        sta HMOVE               ; 73: late, so 0 is 8 dots left
        bpl .row+2              ; 76, the next line's 0
        IF >.row != >*
            ECHO "the kernel of the page about how it works crosses a page"
            ERR
        ENDIF
        jmp HiOff

        include "how_pic.inc"
