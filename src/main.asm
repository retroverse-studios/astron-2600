; ASTRON for the Atari 2600: a birth date, the sign the Sun was in, and the whole chart.
;
; Built on the lab kit (kit/KIT.md): a 3E cartridge of 2K ROM slices with 1K
; of RAM for a picture of 96 by 80 dots. The program is the kit's room 0, in
; slice 0; the whole chart is room 1, in slice 10, and the sums it asks for are
; in slice 3. A page about a body is room 2, in slice 11, with its words after it.
; The title is room 3, in slice 14. What to do next is room 4, two people
; compared room 5 and a page about a pair room 6, in slices 15 to 20. The QR code is
; room 7, in slices 21 and 22. Slices 1 and 2 are pictures, tables and words, and 4 to 9 the
; days each body changed sign, all made by tools/data.py.

        processor 6502

SLICES          = 32            ; 64K. Each slice is 2K; the last is the kit's fixed slice
SL_MENU         = 0             ; room 0: the program
SL_PICS         = 1
SL_WORDS        = 2
SL_EPH          = 3             ; where a body was
SL_LISTS        = 4             ; to 9: the days each changed sign
SL_CHPIC        = 9             ; and the chart's wheel
SL_CHART        = 10            ; room 1: the whole chart
SL_READ         = 11            ; room 2: a page about a body
SL_TEXT         = 12            ; and 13: its words, packed
SL_TITLE        = 14            ; room 3: the title screen
SL_LOOK         = 15            ; the Sun's sign; and room 4: what to do next
SL_PAIRS        = 16            ; room 5: two people on the wheel
SL_PAGE         = 17            ; room 6: a page about a pair
SL_PWORDS       = 18            ; and 19: its words
SL_MORE         = 20            ; more lists, and more of the readings
SL_QR           = 21            ; room 7: the QR code,
SL_QRPATH       = 22            ; and where its bits go
RAM_KEEP        = 1             ; the RAM bank that keeps the ten places, and a little more
SL_HOW          = 23            ; room 8: how it works, on one page
ROOM_HOW        = 8
HOW_BACK        = 3             ; the title's room, where it goes back to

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
        include "atan.inc"
        include "listsp.inc"
        ECHO "slice 1, the pictures:", [$F800 - *]d, "bytes free"

        org SL_WORDS * $800
        rorg $F000
        include "words.inc"
        include "listsw.inc"
        ECHO "slice 2, the words:", [$F800 - *]d, "bytes free"

        org SL_EPH * $800
        rorg $F000
        include "ephem.inc"
        ECHO "slice 3, the sums:", [$F800 - *]d, "bytes free"

        org (SL_LISTS+0) * $800
        rorg $F000
        include "lists0.inc"
        org (SL_LISTS+1) * $800
        rorg $F000
        include "lists1.inc"
        org (SL_LISTS+2) * $800
        rorg $F000
        include "lists2.inc"
        org (SL_LISTS+3) * $800
        rorg $F000
        include "lists3.inc"
        org (SL_LISTS+4) * $800
        rorg $F000
        include "lists4.inc"
        org SL_CHPIC * $800
        rorg $F000
        include "chart_wheel.inc"
        include "lists5.inc"
        ECHO "slice 9, the chart's wheel and lists:", [$F800 - *]d, "bytes free"

        org SL_CHART * $800
        rorg $F000
        include "chart.inc"
        ECHO "slice 10, the chart:", [$F800 - *]d, "bytes free"

        org SL_READ * $800
        rorg $F000
        include "reader.inc"
        ECHO "slice 11, the pages:", [$F800 - *]d, "bytes free"
        org SL_TEXT * $800
        rorg $F000
        include "text0.inc"
        ECHO "slice 12, their words:", [$F800 - *]d, "bytes free"
        org (SL_TEXT+1) * $800
        rorg $F000
        include "text1.inc"
        ECHO "slice 13, more words:", [$F800 - *]d, "bytes free"

        org SL_TITLE * $800
        rorg $F000
        include "title.inc"
        ECHO "slice 14, the title:", [$F800 - *]d, "bytes free"

        org SL_LOOK * $800
        rorg $F000
        include "menu.inc"
        ECHO "slice 15, what next:", [$F800 - *]d, "bytes free"

        org SL_PAIRS * $800
        rorg $F000
        include "pairs.inc"
        ECHO "slice 16, two people:", [$F800 - *]d, "bytes free"

        org SL_PAGE * $800
        rorg $F000
        include "pairpage.inc"
        ECHO "slice 17, their pages:", [$F800 - *]d, "bytes free"

        org SL_PWORDS * $800
        rorg $F000
        include "ptext0.inc"
        ECHO "slice 18, their words:", [$F800 - *]d, "bytes free"
        org (SL_PWORDS+1) * $800
        rorg $F000
        include "ptext1.inc"
        ECHO "slice 19, more of them:", [$F800 - *]d, "bytes free"

        org SL_MORE * $800
        rorg $F000
        include "listsx.inc"
        include "textx.inc"
        ECHO "slice 20, more lists and readings:", [$F800 - *]d, "bytes free"

        include "qr.inc"
        ECHO "slice 21, the QR code:", [$F800 - *]d, "bytes free"
        org SL_QRPATH * $800
        rorg $F000
        include "qr_path.inc"
        ECHO "slice 22, its squares:", [$F800 - *]d, "bytes free"

        org SL_HOW * $800
        rorg $F000
        include "how.inc"
        ECHO "slice 23, how it works:", [$F800 - *]d, "bytes free"

        SUBROUTINE              ; the kit's local labels start afresh
        include "kit_fixed.inc"
