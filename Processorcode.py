# =============== IAS PROCESSOR SIMULATOR =================
# Reads binary.txt, executes instructions, updates data memory
# on every STOR/STOR_ADDR, writes full trace to processoroutput.txt

opcodes = {
    "00000001": "LOAD",
    "00100001": "STOR",
    "00000101": "ADD",
    "00000110": "SUB",
    "00001101": "JUMP",
    "00001111": "JUMP+",
    "00010101": "RSH",
    "00001010": "HALT",
    "00000000": "nop",
    "00010011": "STOR_ADDR",
}

# ---------------- LOAD MEMORY ----------------
with open("binary.txt") as f:
    MEM = [line.strip() for line in f]

while len(MEM) < 64:
    MEM.append("0" * 40)

# ---------------- REGISTERS ----------------
PC  = 0
MAR = 0
MBR = ""
IR  = ""
IBR = ""
ACC = 0

MASK = (1 << 40) - 1
SIGN = (1 << 39)

def to_signed(val):
    val = val & MASK
    return val - (1 << 40) if val & SIGN else val

def mem_read_int(addr):
    return to_signed(int(MEM[addr], 2))

def data_memory_snapshot():
    """Return current data memory (addresses 19 onward) as string."""
    lines = []
    for a in range(19, min(len(MEM), 32)):
        lines.append(f"  M({a:2d}) = {mem_read_int(a)}")
    return "\n".join(lines)

# ---------------- EXECUTE ONE INSTRUCTION ----------------
def execute(mne, addr, out):
    """Execute instruction, write side-effects to out. Returns (jumped, new_pc, halted)."""
    global ACC, MEM
    jumped  = False
    new_pc  = None
    halted  = False
    note    = ""

    if mne == "LOAD":
        ACC = mem_read_int(addr)
    elif mne == "ADD":
        ACC = to_signed(ACC + mem_read_int(addr))
    elif mne == "SUB":
        ACC = to_signed(ACC - mem_read_int(addr))
    elif mne == "RSH":
        ACC = ACC >> 1
    elif mne == "STOR":
        MEM[addr] = format(ACC & MASK, '040b')
        note = f"  [MEM UPDATE] M({addr}) <- {ACC}"
    elif mne == "STOR_ADDR":
        word = MEM[addr]
        new_bits = format(ACC & 0xFFF, '012b')
        MEM[addr] = word[:28] + new_bits
        note = f"  [SELF-MODIFY] M({addr}) right-addr <- {ACC & 0xFFF}"
    elif mne == "JUMP":
        new_pc = addr
        jumped = True
    elif mne == "JUMP+":
        if ACC >= 0:
            new_pc = addr
            jumped = True
    elif mne == "HALT":
        halted = True
    elif mne == "nop":
        pass

    return jumped, new_pc, halted, note

# ---------------- MAIN LOOP ----------------
instruction_count = 0
halted = False

with open("processoroutput.txt", "w") as out:
    out.write("=" * 60 + "\n")
    out.write("IAS PROCESSOR SIMULATION - BINARY SEARCH\n")
    out.write(f"Array: M(20..25) = [0,1,2,3,4,5]  Target: M(30) = {mem_read_int(30)}\n")
    out.write(f"Initial: low=M(26)={mem_read_int(26)}  high=M(27)={mem_read_int(27)}\n")
    out.write("=" * 60 + "\n\n")

    while not halted:
        MAR = PC
        MBR = MEM[MAR]

        left_half  = MBR[:20]
        right_half = MBR[20:]
        IBR        = right_half

        IR_left   = left_half[:8]
        addr_left = int(left_half[8:], 2)
        mne_left  = opcodes.get(IR_left, "???")

        # --- LEFT INSTRUCTION ---
        instruction_count += 1
        acc_before = ACC

        out.write(f"INST {instruction_count}  [LEFT]\n")
        out.write(f"PC={PC}  MAR={MAR}\n")
        out.write(f"MBR={MBR}\n")
        out.write(f"IR={IR_left} ({mne_left})  ADDR={addr_left}\n")
        out.write(f"IBR={IBR}\n")
        out.write(f"ACC_before={acc_before}\n")

        jumped, new_pc, halted, note = execute(mne_left, addr_left, out)

        out.write(f"ACC_after={ACC}\n")
        if note:
            out.write(note + "\n")
            out.write("Data Memory after update:\n" + data_memory_snapshot() + "\n")

        if halted:
            out.write(f"{'='*60}\n")
            out.write(f"*** HALT — execution complete ({instruction_count} instructions) ***\n")
            out.write(f"Search result: target={mem_read_int(30)}  mid=M(28)={mem_read_int(28)}\n")
            out.write(f"Final low=M(26)={mem_read_int(26)}  high=M(27)={mem_read_int(27)}\n")
            out.write("Final Data Memory:\n" + data_memory_snapshot() + "\n")
            out.write(f"{'='*60}\n")
            out.write(f"{'-'*60}\n")
            break

        out.write(f"{'-'*60}\n")

        if jumped:
            PC = new_pc
            continue

        # --- RIGHT INSTRUCTION ---
        IR_right   = right_half[:8]
        addr_right = int(right_half[8:], 2)
        mne_right  = opcodes.get(IR_right, "???")

        instruction_count += 1
        acc_before = ACC

        out.write(f"INST {instruction_count}  [RIGHT]\n")
        out.write(f"PC={PC}  MAR={MAR}\n")
        out.write(f"MBR={MBR}\n")
        out.write(f"IR={IR_right} ({mne_right})  ADDR={addr_right}\n")
        out.write(f"IBR=\n")
        out.write(f"ACC_before={acc_before}\n")

        jumped, new_pc, halted, note = execute(mne_right, addr_right, out)

        out.write(f"ACC_after={ACC}\n")
        if note:
            out.write(note + "\n")
            out.write("Data Memory after update:\n" + data_memory_snapshot() + "\n")

        if halted:
            out.write(f"{'='*60}\n")
            out.write(f"*** HALT — execution complete ({instruction_count} instructions) ***\n")
            out.write(f"Search result: target={mem_read_int(30)}  mid=M(28)={mem_read_int(28)}\n")
            out.write(f"Final low=M(26)={mem_read_int(26)}  high=M(27)={mem_read_int(27)}\n")
            out.write("Final Data Memory:\n" + data_memory_snapshot() + "\n")
            out.write(f"{'='*60}\n")
            out.write(f"{'-'*60}\n")
            break

        out.write(f"{'-'*60}\n")

        if jumped:
            PC = new_pc
        else:
            PC += 1

print(f"Done: {instruction_count} instructions executed. Output -> processoroutput.txt")