#!/usr/bin/env python3
"""
Two-pass assembler for the CSE332 32-bit single-cycle MIPS-subset CPU.

Usage:  python assembler.py prog.s [out_prefix]
Outputs:
  <prefix>.hex   one 32-bit word per line, 8 hex digits, NO address
                 (read by $readmemh in the Verilog instruction memory)
  <prefix>.bin   one 32-bit word per line, 32 binary digits, NO address
                 (read by $readmemb)
  <prefix>.lst   listing: address, machine code, source line

Supported instructions
  R : add sub and or xor nor slt sll srl jr
  I : addi andi ori slti lui lw sw beq bne bgez
  J : j jal
  Pseudo: li, move, nop
"""
import re
import sys

REGS = {"zero": 0, "at": 1, "v0": 2, "v1": 3, "a0": 4, "a1": 5, "a2": 6, "a3": 7,
        "t0": 8, "t1": 9, "t2": 10, "t3": 11, "t4": 12, "t5": 13, "t6": 14, "t7": 15,
        "s0": 16, "s1": 17, "s2": 18, "s3": 19, "s4": 20, "s5": 21, "s6": 22, "s7": 23,
        "t8": 24, "t9": 25, "k0": 26, "k1": 27, "gp": 28, "sp": 29, "fp": 30, "ra": 31}

R_FUNCT = {"sll": 0x00, "srl": 0x02, "jr": 0x08, "add": 0x20, "sub": 0x22,
           "and": 0x24, "or": 0x25, "xor": 0x26, "nor": 0x27, "slt": 0x2A}
I_OP = {"addi": 0x08, "slti": 0x0A, "andi": 0x0C, "ori": 0x0D, "lui": 0x0F,
        "lw": 0x23, "sw": 0x2B, "beq": 0x04, "bne": 0x05, "bgez": 0x01}
J_OP = {"j": 0x02, "jal": 0x03}


class AsmError(Exception):
    pass


def reg(tok):
    t = tok.strip().lstrip("$")
    if t in REGS:
        return REGS[t]
    if t.isdigit() and 0 <= int(t) < 32:
        return int(t)
    raise AsmError(f"bad register '{tok}'")


def num(tok):
    return int(tok.strip(), 0)


def split_ops(s):
    return [x.strip() for x in s.split(",")] if s.strip() else []


def expand(mnem, ops):
    """Expand pseudo-instructions into real ones (returns list of (mnem, ops))."""
    if mnem == "nop":
        return [("sll", ["$zero", "$zero", "0"])]
    if mnem == "move":
        return [("add", [ops[0], ops[1], "$zero"])]
    if mnem == "li":
        v = num(ops[1])
        if -32768 <= v <= 32767:
            return [("addi", [ops[0], "$zero", str(v)])]
        v &= 0xFFFFFFFF
        hi, lo = v >> 16, v & 0xFFFF
        out = [("lui", [ops[0], str(hi)])]
        if lo:
            out.append(("ori", [ops[0], ops[0], str(lo)]))
        return out
    return [(mnem, ops)]


def encode(mnem, ops, pc, labels):
    if mnem in ("sll", "srl"):
        rd, rt, sh = reg(ops[0]), reg(ops[1]), num(ops[2])
        if not 0 <= sh < 32:
            raise AsmError("shamt out of range")
        return (rt << 16) | (rd << 11) | (sh << 6) | R_FUNCT[mnem]
    if mnem == "jr":
        return (reg(ops[0]) << 21) | R_FUNCT["jr"]
    if mnem in R_FUNCT:
        rd, rs, rt = reg(ops[0]), reg(ops[1]), reg(ops[2])
        return (rs << 21) | (rt << 16) | (rd << 11) | R_FUNCT[mnem]
    if mnem == "lui":
        rt, imm = reg(ops[0]), num(ops[1])
        return (I_OP["lui"] << 26) | (rt << 16) | (imm & 0xFFFF)
    if mnem in ("lw", "sw"):
        rt = reg(ops[0])
        m = re.fullmatch(r"(-?\w+)?\s*\(\s*(\$?\w+)\s*\)", ops[1])
        if not m:
            raise AsmError(f"bad memory operand '{ops[1]}'")
        off = num(m.group(1)) if m.group(1) else 0
        return (I_OP[mnem] << 26) | (reg(m.group(2)) << 21) | (rt << 16) | (off & 0xFFFF)
    if mnem in ("addi", "slti", "andi", "ori"):
        rt, rs, imm = reg(ops[0]), reg(ops[1]), num(ops[2])
        return (I_OP[mnem] << 26) | (rs << 21) | (rt << 16) | (imm & 0xFFFF)
    if mnem in ("beq", "bne"):
        rs, rt, lab = reg(ops[0]), reg(ops[1]), ops[2]
        off = (labels[lab] - (pc + 4)) // 4
        return (I_OP[mnem] << 26) | (rs << 21) | (rt << 16) | (off & 0xFFFF)
    if mnem == "bgez":
        rs, lab = reg(ops[0]), ops[1]
        off = (labels[lab] - (pc + 4)) // 4
        return (I_OP["bgez"] << 26) | (rs << 21) | (1 << 16) | (off & 0xFFFF)
    if mnem in J_OP:
        return (J_OP[mnem] << 26) | ((labels[ops[0]] >> 2) & 0x03FFFFFF)
    raise AsmError(f"unknown instruction '{mnem}'")


def assemble(src):
    # ---- pass 1: collect labels, expand pseudo-ops ----
    items, labels, pc = [], {}, 0
    for ln, raw in enumerate(src.splitlines(), 1):
        line = raw.split("#")[0].strip()
        while True:
            m = re.match(r"^([A-Za-z_]\w*)\s*:\s*(.*)$", line)
            if not m:
                break
            labels[m.group(1)] = pc
            line = m.group(2)
        if not line or line.startswith("."):
            continue
        parts = line.split(None, 1)
        mnem, ops = parts[0].lower(), split_ops(parts[1] if len(parts) > 1 else "")
        for mn, op in expand(mnem, ops):
            items.append((pc, mn, op, ln, raw.rstrip()))
            pc += 4
    # ---- pass 2: encode ----
    words = []
    for pc, mn, op, ln, raw in items:
        try:
            words.append((pc, encode(mn, op, pc, labels), raw, ln))
        except (AsmError, KeyError, IndexError, ValueError) as e:
            raise AsmError(f"line {ln}: {raw.strip()}  -> {e!r}")
    return words, labels


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    path = sys.argv[1]
    prefix = sys.argv[2] if len(sys.argv) > 2 else path.rsplit(".", 1)[0]
    words, labels = assemble(open(path).read())
    with open(prefix + ".hex", "w") as fh, open(prefix + ".bin", "w") as fb, \
            open(prefix + ".lst", "w") as fl:
        for pc, w, raw, ln in words:
            fh.write(f"{w:08x}\n")
            fb.write(f"{w:032b}\n")
            fl.write(f"{pc:04x}: {w:08x}  {w:032b}   {raw.strip()}\n")
    print(f"{path}: {len(words)} instructions -> {prefix}.hex/.bin/.lst")


if __name__ == "__main__":
    main()
