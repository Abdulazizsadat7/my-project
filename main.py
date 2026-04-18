# Student information
# Name: Abdul Aziz
# Surname: Sadat
# ID: 2286541

import sys
import csv
import glob
import os



def load_opcode_map(filename="instruction_table.csv"):
    
    """
    Returns a dictionary mapping instruction names to format and opcode.
    """

    opcode_map = {}

    try:
        with open(filename, mode='r', encoding='utf-8') as file:
            csv_reader = csv.reader(file)
            for row in csv_reader:
                if len(row) >= 3:
                    opcode_map[row[0]] = (row[1], int(row[2], 2))

    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.", file=sys.stderr)
        sys.exit(1)

    return opcode_map


def to_twos_complement(val, bits):
    
    """
    Converts signed integer to two's complement representation in 'bits' width.
    """

    if val >= 0:
        return val
    
    return (1 << bits) + val



def encode_instruction(line, opcode_map):
    
    """
    Return 32-bit integer encoding for *line*.
    """

    tokens = line.replace(',', '').replace('[', '').replace(']', '').split()
    mnemonic = tokens[0].upper()

    if mnemonic not in opcode_map:
        raise ValueError(f"Unknown instruction: {mnemonic}")

    format_type, opcode = opcode_map[mnemonic]

    if format_type == 'R':
        rd = int(tokens[1][1:])
        rn = int(tokens[2][1:])
        rm = int(tokens[3][1:])
        shamt = 0

        machine_code = (
            (opcode << 21) |
            (rm << 16) |
            (shamt << 10) |
            (rn << 5) |
            rd
        )

    elif format_type == 'I':
        rd = int(tokens[1][1:])
        rn = int(tokens[2][1:])
        immediate = int(tokens[3][1:])

        immediate = to_twos_complement(immediate, 12)

        machine_code = (
            (opcode << 22) |
            (immediate << 10) |
            (rn << 5) |
            rd
        )
    
    elif format_type == 'D':
        rt = int(tokens[1][1:])
        rn = int(tokens[2][1:])
        address = int(tokens[3][1:])
        
        op = 0
        if mnemonic == 'LDUR':
            op = 1
        elif mnemonic == 'STUR':
            op = 3

        address = to_twos_complement(address, 9)

        machine_code = (
            (opcode << 21) |
            (address << 12) |
            (op << 10) |
            (rn << 5) |
            rt
        )
    
    elif format_type == 'CB':
        rt = int(tokens[1][1:])
        address = int(tokens[2][1:])

        address = to_twos_complement(address, 19)

        machine_code = (
            (opcode << 24) |
            (address << 5) |
            rt
        )

    elif format_type == 'B':
        address = int(tokens[1][1:])

        address = to_twos_complement(address, 26)

        machine_code = (
            (opcode << 26) |
            address
        )

    else:
        raise ValueError(f"Unknown format type: {format_type}")

    return machine_code

def main():

    opcode_map = load_opcode_map()

    if not os.path.exists("outputs"):
        os.makedirs("outputs")

    test_files = sorted(glob.glob("tests/*.s"))
    if not test_files:
        print("No test files found", file=sys.stderr)
        sys.exit(1)

    for input_file in test_files:
        base = os.path.splitext(os.path.basename(input_file))[0]
        out_path = f"outputs/{base}.hex"
        with open(input_file) as fin, open(out_path, 'w') as fout:
            for line in fin:
                line = line.strip()
                if not line or line.startswith('//'):
                    continue
                code = encode_instruction(line, opcode_map)
                if code is not None:
                    fout.write(f"0x{code:08X}\n")


if __name__ == "__main__":
    main()