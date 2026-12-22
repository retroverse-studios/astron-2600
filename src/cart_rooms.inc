; The kit's table of rooms: there is one.
RoomSlice  .byte SL_MENU
RoomInitLo .byte <(AsInit-1)
RoomInitHi .byte >(AsInit-1)
RoomWorkLo .byte <(AsWork-1)
RoomWorkHi .byte >(AsWork-1)
RoomKernLo .byte <(AsKernel-1)
RoomKernHi .byte >(AsKernel-1)
