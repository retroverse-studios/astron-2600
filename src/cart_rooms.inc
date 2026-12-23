; The kit's table of rooms: the date and the Sun, and the whole chart.
RoomSlice  .byte SL_MENU, SL_CHART
RoomInitLo .byte <(AsInit-1), <(ChInit-1)
RoomInitHi .byte >(AsInit-1), >(ChInit-1)
RoomWorkLo .byte <(AsWork-1), <(ChWork-1)
RoomWorkHi .byte >(AsWork-1), >(ChWork-1)
RoomKernLo .byte <(AsKernel-1), <(AsKernel-1)
RoomKernHi .byte >(AsKernel-1), >(AsKernel-1)
