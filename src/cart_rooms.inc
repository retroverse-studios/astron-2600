; The kit's table of rooms: the date and the Sun, the whole chart, a page about a body, and the title.
RoomSlice  .byte SL_MENU, SL_CHART, SL_READ, SL_TITLE
RoomInitLo .byte <(AsInit-1), <(ChInit-1), <(RdInit-1), <(TiInit-1)
RoomInitHi .byte >(AsInit-1), >(ChInit-1), >(RdInit-1), >(TiInit-1)
RoomWorkLo .byte <(AsWork-1), <(ChWork-1), <(RdWork-1), <(TiWork-1)
RoomWorkHi .byte >(AsWork-1), >(ChWork-1), >(RdWork-1), >(TiWork-1)
RoomKernLo .byte <(AsKernel-1), <(AsKernel-1), <(AsKernel-1), <(AsKernel-1)
RoomKernHi .byte >(AsKernel-1), >(AsKernel-1), >(AsKernel-1), >(AsKernel-1)
