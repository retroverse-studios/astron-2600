; The kit's table of rooms: the date and the Sun, the whole chart, a page about a body, the
; title, what to do next, two people compared, a page about a pair, and the QR code.
; After them, how it works.
RoomSlice  .byte SL_MENU, SL_CHART, SL_READ, SL_TITLE, SL_LOOK, SL_PAIRS, SL_PAGE, SL_QR, SL_HOW
RoomInitLo .byte <(AsInit-1), <(ChInit-1), <(RdInit-1), <(TiInit-1), <(MeInit-1), <(TwInit-1), <(PgInit-1), <(QrInit-1), <(HowInit-1)
RoomInitHi .byte >(AsInit-1), >(ChInit-1), >(RdInit-1), >(TiInit-1), >(MeInit-1), >(TwInit-1), >(PgInit-1), >(QrInit-1), >(HowInit-1)
RoomWorkLo .byte <(AsWork-1), <(ChWork-1), <(RdWork-1), <(TiWork-1), <(MeWork-1), <(TwWork-1), <(PgWork-1), <(QrWork-1), <(HowWork-1)
RoomWorkHi .byte >(AsWork-1), >(ChWork-1), >(RdWork-1), >(TiWork-1), >(MeWork-1), >(TwWork-1), >(PgWork-1), >(QrWork-1), >(HowWork-1)
RoomKernLo ds 7, <(AsKernel-1)
        .byte <(QrKernel-1), <(HowKernel-1)
RoomKernHi ds 7, >(AsKernel-1)
        .byte >(QrKernel-1), >(HowKernel-1)
