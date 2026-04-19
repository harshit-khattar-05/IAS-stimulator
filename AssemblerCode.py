import re

def ias_assembler():
    opcodes = {
        "LOAD": "00000001", "STOR": "00100001", "ADD": "00000101",
        "SUB": "00000110", "JUMP": "00001101", "JUMP+": "00001111",
        "RSH": "00010101", "HALT": "00001010", "nop": "00000000",
        "STOR_ADDR": "00010011"
    }

    with open("AssemblyCode.txt", "r") as f_in:
        lines = f_in.readlines()

    with open("binary.txt", "w") as f_out:
        for line in lines:
            line = line.strip()

            # 1. Empty line
            if not line:
                f_out.write("0" * 40 + "\n")
                continue

            # 2. Pure data (number only)
            if line.isdigit():
                val = int(line)
                f_out.write(format(val & (2**40 - 1), '040b') + "\n")
                continue

            # 3. Assembly instruction line
            # Remove ,0:19 jump annotations BEFORE splitting to avoid splitting on ':'
            line = re.sub(r',\s*0:19', '', line)
            # Replace standalone ':' separator (not digit-colon-digit) with ';'
            line = re.sub(r'\s*:\s*(?![0-9])', ' ; ', line)
            # Now split safely on ';'
            parts = line.split(';')

            word_bin = ""
            for part in parts:
                part = part.strip()
                if not part:
                    word_bin += "00000000" + "0" * 12
                    continue

                # Address-modification: STOR M(X, 28:39)
                addr_mod = re.search(r"STOR\s+M\((\d+)\s*,\s*28:39\)", part)
                if addr_mod:
                    addr = int(addr_mod.group(1))
                    word_bin += opcodes["STOR_ADDR"] + format(addr, '012b')
                    continue

                # No-operand instructions
                if part.upper() == "HALT":
                    word_bin += opcodes["HALT"] + "0" * 12
                    continue
                if part.upper() == "RSH":
                    word_bin += opcodes["RSH"] + "0" * 12
                    continue
                if part.lower() == "nop":
                    word_bin += opcodes["nop"] + "0" * 12
                    continue

                # General: extract mnemonic and optional address
                match = re.search(
                    r"(JUMP\+\+?|JUMP|LOAD|STOR|ADD|SUB|RSH|HALT|nop)\s*M?\(?(\d+)?",
                    part, re.IGNORECASE
                )
                if match:
                    mne = match.group(1).upper().replace("++", "+")
                    addr = int(match.group(2)) if match.group(2) else 0
                    op = opcodes.get(mne, "00000000")
                    word_bin += op + format(addr, '012b')
                else:
                    word_bin += "00000000" + "0" * 12

            # Each word must be exactly 40 bits
            word_bin = word_bin[:40].ljust(40, '0')
            f_out.write(word_bin + "\n")

    print("Success: binary.txt generated from AssemblyCode.txt.")

if __name__ == "__main__":
    ias_assembler()