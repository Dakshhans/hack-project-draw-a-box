# Hack Computer: Draw a Box

**Course project report**  
**Personal number:** K = 99  
**Architecture:** Nand2Tetris Hack  

---

## 1. Objective and specification

The project constructs the three hardware descriptions required for the Hack
computer platform, implements a two-pass assembler, and writes a Hack assembly
program that displays a filled box in response to keyboard input. The personal
number selects the vertical starting row: `K = 99`, and `K mod 3 = 0`, so the
assembler also generates `symbols.txt`.

The box is 64 pixels wide and 20 pixels high. It begins at screen row 99. It
must be visible while a keyboard key is held and be erased after all keys are
released. The design uses the Hack screen memory map and keyboard memory-mapped
input, not a simulator-specific drawing operation.

The official Project 5 specification describes the required top-level
architecture as the Hack CPU, the complete RAM address space, and the
Computer chip. It recommends testing `Memory.hdl` and `CPU.hdl` with the
supplied test scripts before running example programs on `Computer.hdl`.
Official inputs copied to `tests/official/05/` include `Memory.tst`,
`CPU.tst`, and the `ComputerAdd`, `ComputerMax`, and `ComputerRect` test pairs.

## 2. Hardware implementation

### 2.1 CPU

`CPU.hdl` implements the Hack instruction cycle using the built-in
`ARegister`, `DRegister`, `ALU`, and `PC` chips. The A register loads the
15-bit value of an A-instruction or the ALU result when a C-instruction
selects destination A. The D register loads the ALU result only when the C
instruction selects destination D. The memory write signal is enabled only
when a C-instruction selects destination M.

The ALU's `y` input is selected from A or `inM` using the instruction's `a`
bit. Its control bits come directly from the C-instruction. For jumps, the
CPU evaluates the ALU's zero and negative flags together with the three jump
bits to recognize positive, zero, and negative outcomes. A-instructions never
trigger a jump. The program counter loads A on a taken jump, increments
otherwise, and honors reset.

### 2.2 Memory map

`Memory.hdl` divides the 15-bit address space into RAM, screen, and keyboard
regions. Addresses with `address[14] = 0` select RAM16K. Addresses with
`address[14] = 1` and `address[13] = 0` select the screen. The region with
both bits set selects the keyboard output. Writes are enabled only for RAM
and screen, never for the read-only keyboard device.

### 2.3 Computer

`Computer.hdl` connects the CPU to the unified memory chip and the built-in
ROM32K instruction memory. The CPU's program counter drives ROM32K; the
instruction fetched from ROM is executed by CPU. CPU memory address, data,
and write control connect to Memory, and the memory result feeds `inM`.

## 3. Assembler implementation

`assembler.py` uses two passes. The first pass removes comments and blank
lines, counts ROM instructions, and records label addresses. The second pass
translates A- and C-instructions. Predefined symbols include `SP`, `LCL`,
`ARG`, `THIS`, `THAT`, `R0`–`R15`, `SCREEN`, and `KBD`. First-use variables
are allocated in RAM beginning at address 16. Labels and variables share a
single symbol namespace.

The assembler implements the complete Hack `comp`, `dest`, and `jump`
mnemonic tables. It checks address ranges, label syntax, duplicate symbols,
malformed C-instructions, unknown mnemonics, and the 32K ROM limit. Diagnostics
include source line numbers. An invalid source file returns an error status and
does not write partial output. Successful runs write a 16-bit-per-line `.hack`
file and a deterministic tab-separated `symbols.txt`.

## 4. Box program

The Hack screen starts at address 16384 and contains 32 words (512 pixels) per
row. The first word for row 99 is:

```text
16384 + 99 * 32 = 19552
```

Four consecutive 16-bit words fill 64 pixels. After writing those four words,
the program advances by 28 additional words to the next row, making a
32-word stride. It repeats this for 20 rows, ending at row 118. The box uses
all-one words (`-1`) for black while a key is pressed and zero words to erase
the region after release.

At the top of each loop, the program reads `KBD` at address 24576. It stores
the current drawing value in a working register and redraws or clears the same
rectangle accordingly. The loop continues indefinitely, so subsequent
keyboard transitions update the display without restarting the computer.

## 5. Verification

### Automated assembler tests

The local Python test suite in `tests/test_assembler.py` covers all computation
mnemonics and every destination and jump mnemonic, symbol resolution across
both passes, predefined symbols, repeated variable allocation, whitespace and
comment handling, malformed instruction reporting, ROM overflow, and CLI
output/error behavior.
Run it from the workspace root with:

```powershell
python -m unittest discover -s tests -v
```

The box regression test executes the assembled program in a small Hack
instruction-level simulator. It checks every screen word: after a key press,
only the four words on rows 99–118 are black; after key release, that region
is zero again. It also checks that the checked-in `Box.hack` exactly matches
the current assembly source. The deliverable is generated with:

```powershell
python assembler.py Box.asm
```

In the completed workspace, the Python suite reports **13 tests passed**.
The assembler regenerates 47 16-bit binary instructions and six user labels
in `symbols.txt`. Python syntax compilation also passes.

### Official hardware test files

The official project tests and expected comparison files are preserved under
`tests/official/05/`, sourced from the Nand2Tetris-maintained
`nand2tetris/projects` repository at the commit recorded in `README.md`.
They include CPU, Memory, Computer Add, Computer Max, and Computer Rect
test pairs/programs. Run them with the official Nand2Tetris Hardware Simulator
after placing the corresponding HDL files in the test working directory.

**Official simulator results:** `CPU.tst` was run with the current CPU
implementation in the official browser-based Nand2Tetris Hardware Simulator.
The simulator reported that the output file was identical to `CPU.cmp`.
Execution of `Memory.tst` was attempted, but no completed comparison result was
obtained. The three Computer comparisons were not run. Java and the local
Hardware Simulator command are unavailable in this environment, so no pass is
claimed for Memory or Computer.

## 6. Deliverables and run instructions

The workspace includes all requested HDL, assembler, assembly, machine-code,
symbol-table, test, README, and report files. Run the assembler and Python
tests from the project directory. To finish simulator verification, run
`Memory.tst` and the three `Computer*.tst` scripts from `tests/official/05/`
in the official simulator and check each result against its neighboring
`.cmp` file.

## References

1. Nand2Tetris, [Project 5: Computer Architecture](https://www.nand2tetris.org/project05).
2. Nand2Tetris, [Software tools and official suite](https://www.nand2tetris.org/software).
3. Nand2Tetris-maintained [Project 5 tests and programs](https://github.com/nand2tetris/projects/tree/main/projects/05), commit `5bd2184edfd4945ff8a28eb0b237c12cdbe9e498`.
