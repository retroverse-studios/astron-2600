; ASTRON for the Atari 2600: a birth date, and the sign the Sun was in.
;
; Built on the lab kit (kit/KIT.md): a 3E cartridge of 2K ROM slices with 1K
; of RAM for a picture of 96 by 80 dots. The program is the kit's room 0, in
; slice 0. Slices 1 and 2 are pictures, tables and words, made by tools/data.py.

        processor 6502

SLICES          = 16            ; 32K, most of it empty so far. Each slice is 2K; the last is the kit's fixed slice
SL_MENU         = 0             ; room 0: the program
SL_PICS         = 1
SL_WORDS        = 2

KIT_SCANLINES   = 1             ; a picture that does not flicker
KIT_NO_MULTIPLY = 1
KIT_NO_MULSA    = 1
KIT_NO_CELLS    = 1
KIT_NO_DOTS     = 1
KIT_NO_HELP     = 1
KIT_KEEP_SELECT = 1             ; SELECT goes back to the date without starting afresh

        include "kit_defs.inc"

        org ROOMZP
        include "game_zp.inc"
ZPEND
        IF ZPEND > $F4
            ECHO "the variables leave under 12 bytes for the stack"
            ERR
        ENDIF

        seg code

        org SL_MENU * $800
        rorg $F000
        include "game.inc"
        ECHO "slice 0, the program:", [$F800 - *]d, "bytes free"

        org SL_PICS * $800
        rorg $F000
        include "pics.inc"
        ECHO "slice 1, the pictures:", [$F800 - *]d, "bytes free"

        org SL_WORDS * $800
        rorg $F000
        include "words.inc"
        ECHO "slice 2, the words:", [$F800 - *]d, "bytes free"

        SUBROUTINE              ; the kit's local labels start afresh
        include "kit_fixed.inc"
