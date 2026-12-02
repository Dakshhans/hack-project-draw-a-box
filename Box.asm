// Hack Computer - Draw a 64 x 20 black box
// Personal number K = 99
// Starting screen row = 99
// Screen address = 16384 + (32 * 99) = 19552

(LOOP)
    @KBD
    D=M
    @CLEAR
    D;JEQ

    // Key pressed: use black pixels
    @R12
    M=-1
    @DRAW
    0;JMP

(CLEAR)
    // Key released: erase the box
    @R12
    M=0

(DRAW)
    // Starting address of row 99
    @19552
    D=A
    @R13
    M=D

    // Draw 20 rows
    @20
    D=A
    @R14
    M=D

(ROW)
    @R14
    D=M
    @END
    D;JEQ

    // Four words = 64 pixels
    @4
    D=A
    @R15
    M=D

(COL)
    @R12
    D=M
    @R13
    A=M
    M=D

    @R13
    M=M+1

    @R15
    MD=M-1
    @COL
    D;JGT

    // Skip remaining 28 words to next row
    @28
    D=A
    @R13
    M=D+M

    @R14
    MD=M-1
    @ROW
    D;JGT

(END)
    @LOOP
    0;JMP