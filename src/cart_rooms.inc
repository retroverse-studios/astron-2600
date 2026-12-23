; The kit's table of rooms: the date and the Sun, the whole chart, and a page about a body.
RoomSlice  .byte SL_MENU, SL_CHART, SL_READ
RoomInitLo .byte <(AsInit-1), <(ChInit-1), <(RdInit-1)
RoomInitHi .byte >(AsInit-1), >(ChInit-1), >(RdInit-1)
RoomWorkLo .byte <(AsWork-1), <(ChWork-1), <(RdWork-1)
RoomWorkHi .byte >(AsWork-1), >(ChWork-1), >(RdWork-1)
RoomKernLo .byte <(AsKernel-1), <(AsKernel-1), <(AsKernel-1)
RoomKernHi .byte >(AsKernel-1), >(AsKernel-1), >(AsKernel-1)
