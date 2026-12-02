"""Two-pass assembler for the Nand2Tetris Hack machine language."""

import argparse
import re
import sys
from pathlib import Path


SYMBOL_PATTERN = re.compile(r"[A-Za-z_.$:][A-Za-z0-9_.$:]*\Z")

PREDEFINED = {
    "SP": 0,
    "LCL": 1,
    "ARG": 2,
    "THIS": 3,
    "THAT": 4,
    "SCREEN": 16384,
    "KBD": 24576,
}
PREDEFINED.update({f"R{index}": index for index in range(16)})

DEST = {
    "": "000",
    "M": "001",
    "D": "010",
    "MD": "011",
    "A": "100",
    "AM": "101",
    "AD": "110",
    "AMD": "111",
}

JUMP = {
    "": "000",
    "JGT": "001",
    "JEQ": "010",
    "JGE": "011",
    "JLT": "100",
    "JNE": "101",
    "JLE": "110",
    "JMP": "111",
}

COMP = {
    "0": "0101010",
    "1": "0111111",
    "-1": "0111010",
    "D": "0001100",
    "A": "0110000",
    "!D": "0001101",
    "!A": "0110001",
    "-D": "0001111",
    "-A": "0110011",
    "D+1": "0011111",
    "A+1": "0110111",
    "D-1": "0001110",
    "A-1": "0110010",
    "D+A": "0000010",
    "D-A": "0010011",
    "A-D": "0000111",
    "D&A": "0000000",
    "D|A": "0010101",
    "M": "1110000",
    "!M": "1110001",
    "-M": "1110011",
    "M+1": "1110111",
    "M-1": "1110010",
    "D+M": "1000010",
    "D-M": "1010011",
    "M-D": "1000111",
    "D&M": "1000000",
    "D|M": "1010101",
}


def clean_lines(source):
    """Return non-empty instructions with their original line numbers."""
    result = []
    for line_number, source_line in enumerate(source.splitlines(), 1):
        line = source_line.split("//", 1)[0].strip()
        if line:
            result.append((line_number, line))
    return result


def _label_name(line):
    """Return a valid label name, or None if this is not a label line."""
    if not (line.startswith("(") or line.endswith(")")):
        return None
    match = re.fullmatch(
        r"\(\s*([A-Za-z_.$:][A-Za-z0-9_.$:]*)\s*\)", line
    )
    return match.group(1) if match else ""


def assemble(source):
    """Assemble source and return code, symbols, variables, warnings, errors."""
    lines = clean_lines(source)
    symbols = PREDEFINED.copy()
    variables = {}
    warnings = []
    errors = []
    labels = set()

    rom_address = 0
    for line_number, line in lines:
        label = _label_name(line)
        if label is not None:
            if not label:
                errors.append(f"Line {line_number}: Invalid label declaration")
            elif label in symbols or label in labels:
                errors.append(f"Line {line_number}: Duplicate symbol '{label}'")
            else:
                symbols[label] = rom_address
                labels.add(label)
            continue

        if rom_address > 32767:
            errors.append(f"Line {line_number}: Program exceeds 32K instruction ROM")
        rom_address += 1

    output = []
    next_variable = 16
    for line_number, line in lines:
        if _label_name(line) is not None:
            continue

        try:
            if line.startswith("@"):
                value = line[1:].strip()
                if re.fullmatch(r"[0-9]+", value):
                    address = int(value)
                    if address > 32767:
                        raise ValueError("Address out of range (expected 0..32767)")
                elif SYMBOL_PATTERN.fullmatch(value):
                    if value not in symbols:
                        if next_variable > 16383:
                            raise ValueError("Variable address out of range (RAM exhausted)")
                        symbols[value] = next_variable
                        variables[value] = next_variable
                        next_variable += 1
                    address = symbols[value]
                else:
                    raise ValueError("Invalid A-instruction symbol or address")
                output.append(f"{address:016b}")
                continue

            if line.count("=") > 1 or line.count(";") > 1:
                raise ValueError("Invalid C-instruction syntax")

            if "=" in line:
                destination, computation = line.split("=", 1)
                destination = destination.strip()
                computation = computation.strip()
                if not destination:
                    raise ValueError("Destination cannot be empty before '='")
            else:
                destination, computation = "", line

            if ";" in computation:
                computation, jump = computation.split(";", 1)
                computation = computation.strip()
                jump = jump.strip()
                if not jump:
                    raise ValueError("Jump mnemonic cannot be empty after ';'")
            else:
                jump = ""

            if not computation:
                raise ValueError("Computation cannot be empty")
            if destination not in DEST:
                raise ValueError(f"Invalid destination '{destination}'")
            if computation not in COMP:
                raise ValueError(f"Invalid computation '{computation}'")
            if jump not in JUMP:
                raise ValueError(f"Invalid jump '{jump}'")

            output.append(
                "111" + COMP[computation] + DEST[destination] + JUMP[jump]
            )
        except ValueError as error:
            errors.append(f"Line {line_number}: {error}")

    return output, symbols, variables, warnings, errors


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Assemble Hack assembly source into 16-bit machine code."
    )
    parser.add_argument(
        "input",
        nargs="?",
        default="Box.asm",
        help="Input assembly file (default: Box.asm)",
    )
    parser.add_argument("-o", "--output", help="Output .hack file")
    parser.add_argument(
        "--symbols",
        help="Symbol table output file (default: symbols.txt beside output)",
    )
    args = parser.parse_args(argv)

    input_file = Path(args.input)
    output_file = Path(args.output) if args.output else input_file.with_suffix(".hack")
    symbols_file = (
        Path(args.symbols)
        if args.symbols
        else output_file.with_name("symbols.txt")
    )

    try:
        source = input_file.read_text(encoding="utf-8-sig")
        machine_code, symbols, _, warnings, errors = assemble(source)
        for warning in warnings:
            print(f"WARNING: {warning}")
        if errors:
            for error in errors:
                print(f"ERROR: {error}")
            print("Assembly failed; output files were not changed.")
            return 1

        machine_code_text = "\n".join(machine_code)
        if machine_code:
            machine_code_text += "\n"
        output_file.write_text(machine_code_text, encoding="ascii")
        user_symbols = {
            name: address
            for name, address in symbols.items()
            if name not in PREDEFINED
        }
        with symbols_file.open("w", encoding="utf-8", newline="\n") as file:
            file.write("SYMBOL\tADDRESS\n")
            for name, address in sorted(user_symbols.items()):
                file.write(f"{name}\t{address}\n")

        print(f"Success! {len(machine_code)} instructions assembled.")
        print(f"Output: {output_file}")
        print(f"Symbols saved in {symbols_file}")
        return 0
    except OSError as error:
        print(f"File error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
