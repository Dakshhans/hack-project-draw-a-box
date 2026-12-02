# Hack Computer: Draw a Box

This project completes the Nand2Tetris Hack computer's CPU, memory map, top-level
computer, and a two-pass Hack assembler. The assembled `Box.asm` draws a
64-pixel-wide by 20-row rectangle beginning on screen row 99 while any key is
pressed; it clears the same pixels when the keyboard is released.

## Files

- `CPU.hdl`, `Memory.hdl`, `Computer.hdl` — Project 5 hardware descriptions.
- `assembler.py` — Hack assembler with labels, predefined symbols, variable
  allocation, diagnostics, and symbol-table output.
- `Box.asm`, `Box.hack` — box program source and generated machine code.
- `symbols.txt` — labels emitted during the most recent assembly.
- `tests/test_assembler.py` — focused assembler regression tests.
- `tests/official/05/` — official Nand2Tetris Project 5 test scripts and
  comparison files, downloaded from
  [nand2tetris/projects](https://github.com/nand2tetris/projects/tree/main/projects/05)
  at commit `5bd2184edfd4945ff8a28eb0b237c12cdbe9e498`.
- `report/Project_Report.md` — project design, implementation, and test report.

## Assemble and test

From this directory, run:

```powershell
python assembler.py Box.asm
python -m unittest discover -s tests -v
```

The assembler writes `Box.hack` and `symbols.txt` beside the output file.
Use `-o path\program.hack` to choose another output file, and `--symbols
path\symbols.txt` to choose the symbol table location. Failed assemblies return
a nonzero exit status and do not write partial output.

The official hardware scripts are intended for the Nand2Tetris Hardware
Simulator. Open each `.tst` in that simulator with its matching `.hdl` file and
run the script; the `.cmp` file is the expected output. Project 5's official
scripts can be run with the official
[browser-based Hardware Simulator](https://nand2tetris.github.io/web-ide/chip/)
or with the desktop simulator (which requires Java and is not bundled here).

## Box dimensions

The Hack screen has 512 pixels per row (32 16-bit words). Starting at row 99
therefore means screen word address `16384 + (99 * 32) = 19552`. A width of 64
pixels is four consecutive words per row; the program repeats this for 20 rows
and skips the remaining 28 words between rows.
