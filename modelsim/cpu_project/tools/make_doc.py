"""Builds docs/CSE332_Project_Report.docx from the project files and ModelSim screenshots."""
import os
from PIL import Image
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(R, "docs", "images")
CROP = os.path.join(IMG, "crop")
os.makedirs(CROP, exist_ok=True)

d = Document()
st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
for s in d.sections:
    s.left_margin = s.right_margin = Inches(0.9); s.top_margin = s.bottom_margin = Inches(0.8)


def code(text, size=8):
    for line in text.rstrip().splitlines() or [""]:
        p = d.add_paragraph(); p.paragraph_format.space_after = Pt(0)
        r = p.add_run(line if line else " "); r.font.name = "Consolas"; r.font.size = Pt(size)


def para(t, bold=False, italic=False):
    p = d.add_paragraph(); r = p.add_run(t); r.bold = bold; r.italic = italic; return p


def bullets(items):
    for i in items:
        d.add_paragraph(i, style="List Bullet")


def table(rows, header=True, widths=None):
    t = d.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Light Grid Accent 1"
    for i, row in enumerate(rows):
        for j, c in enumerate(row):
            cell = t.cell(i, j); cell.text = ""
            run = cell.paragraphs[0].add_run(str(c)); run.font.size = Pt(9)
            if i == 0 and header: run.bold = True
    d.add_paragraph()


def shot(name, box, caption, w=6.6):
    im = Image.open(os.path.join(IMG, name)).convert("RGB").crop(box)
    out = os.path.join(CROP, name); im.save(out)
    d.add_picture(out, width=Inches(w))
    p = d.add_paragraph(caption); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.runs[0].italic = True; p.runs[0].font.size = Pt(9)


def rd(*parts):
    return open(os.path.join(R, *parts), encoding="utf-8").read()


# ---------------- title ----------------
h = d.add_heading("CSE 332 Project: Design Your Own CPU and OS", 0)
para("32-bit single-cycle MIPS CPU (Verilog / ModelSim), assembler and a MIN-MAX-MEAN program", italic=True)
para("North South University, CSE 332 Computer Organization and Architecture, Summer 2026")
para("Name / ID / Group: ______________________________   (fill in before submission)", bold=True)

# ---------------- 1 ISA ----------------
d.add_heading("1. ISA study", 1)
para("The CPU is a 32-bit single-cycle design with separate instruction and data memories. The ISA is a MIPS subset "
     "chosen to run three kinds of programs: simple arithmetic/logic, condition checking, and loops, plus procedure calls.")
d.add_heading("1.1 Design decisions and reasoning", 2)
bullets([
    "Instruction length 32 bits, fixed: fetch and decode stay trivial in a single-cycle datapath, exactly as in MIPS.",
    "Three operands per instruction (rd, rs, rt): avoids extra register-copy instructions and keeps the ALU path simple.",
    "Load/store architecture: only lw/sw touch memory, all other operands are registers or immediates. This keeps the ALU away from the memory port.",
    "32 general-purpose registers with MIPS names (5-bit fields). $zero is hard-wired to 0, $ra ($31) holds the return address for jal, $sp ($29) is the stack pointer.",
    "Three formats (R, I, J) as in MIPS. R for register operations and shifts, I for immediates, memory and branches, J for j/jal.",
    "Operation categories: arithmetic (add, sub, addi), logic (and, or, xor, nor, andi, ori, lui), comparison (slt, slti), shifts (sll, srl), memory (lw, sw), branches (beq, bne, bgez), jumps (j, jal, jr). That is enough for if/else, loops, arrays and function calls in C-like programs.",
    "Input/output is memory-mapped through the data memory: programs write results to fixed addresses (MAX at 0x40, MIN at 0x44, MEAN at 0x48, SUM at 0x4C) that are read in ModelSim.",
])
d.add_heading("1.2 Instruction formats", 2)
table([["Format", "31-26", "25-21", "20-16", "15-11", "10-6", "5-0"],
       ["R", "op = 0", "rs", "rt", "rd", "shamt", "funct"],
       ["I", "op", "rs", "rt", "immediate (16)", "", ""],
       ["J", "op", "address (26)", "", "", "", ""]])
d.add_heading("1.3 Instruction table", 2)
table([["Type", "Instruction", "Opcode", "Funct", "Operation"],
       ["Arithmetic", "add rd,rs,rt", "00", "20", "rd = rs + rt"],
       ["Arithmetic", "sub rd,rs,rt", "00", "22", "rd = rs - rt"],
       ["Arithmetic", "addi rt,rs,imm", "08", "-", "rt = rs + sign_ext(imm)"],
       ["Logic", "and / or / xor / nor", "00", "24/25/26/27", "bitwise operation"],
       ["Logic", "andi / ori", "0C / 0D", "-", "rt = rs op zero_ext(imm)"],
       ["Logic", "lui rt,imm", "0F", "-", "rt = imm << 16"],
       ["Compare", "slt rd,rs,rt", "00", "2A", "rd = (rs < rt) signed"],
       ["Compare", "slti rt,rs,imm", "0A", "-", "rt = (rs < imm)"],
       ["Shift", "sll rd,rt,shamt", "00", "00", "rd = rt << shamt  (added)"],
       ["Shift", "srl rd,rt,shamt", "00", "02", "rd = rt >> shamt  (added)"],
       ["Memory", "lw rt,off(rs)", "23", "-", "rt = Mem[rs+off]"],
       ["Memory", "sw rt,off(rs)", "2B", "-", "Mem[rs+off] = rt"],
       ["Branch", "beq rs,rt,label", "04", "-", "if equal, PC = PC+4+off*4"],
       ["Branch", "bne rs,rt,label", "05", "-", "if not equal, branch"],
       ["Branch", "bgez rs,label", "01 (rt=1)", "-", "if rs >= 0, branch"],
       ["Jump", "j label", "02", "-", "PC = {PC+4[31:28], addr, 00}"],
       ["Jump", "jal label", "03", "-", "$ra = PC+4; PC = target  (added)"],
       ["Jump", "jr rs", "00", "08", "PC = rs  (added)"],
       ["Pseudo", "li, move, nop", "-", "-", "addi or lui+ori; add rd,rs,$zero; sll $0,$0,0"]])
d.add_heading("1.4 Register table (MIPS names)", 2)
table([["Number", "Name", "Use", "Example value in the MIN/MAX/MEAN run"],
       ["0", "$zero", "constant 0", "0"], ["2-3", "$v0-$v1", "return values", "$v0 = 41 (mean), $v1 = 410 (sum)"],
       ["4-7", "$a0-$a3", "arguments", "$a1 = 10 (n)"], ["8-15", "$t0-$t7", "temporaries", "$t4 = 410 (running sum)"],
       ["16-23", "$s0-$s7", "saved", "$s0 = 410"], ["29", "$sp", "stack pointer", "512"],
       ["31", "$ra", "return address", "128 (address after the last jal)"]])
d.add_heading("1.5 Benchmark programs and how the ISA guides them", 2)
bullets([
    "Arithmetic and logic: add, sub, and, or, xor, nor, shifts, lui/ori for 32-bit constants (test1.s).",
    "Conditions: slt/slti with beq/bne, bgez for the sign test inside divide. C equivalent: if (a == 10) s = 1; else s = 2;",
    "Loops: counter + bne/beq + j back-edge, for example the sum 1..10 and the array scans in max/min/mean.",
    "Procedures: jal saves the return address in $ra, jr $ra returns. A function that calls another (mean calls divide) saves $ra on the stack with sw/lw using $sp. This is why a stack pointer and lw/sw are part of the ISA.",
])

# ---------------- 2 Assembler ----------------
d.add_heading("2. Assembler", 1)
para("The assembler (tools/assembler.py, Python 3) is a two-pass assembler. Pass 1 strips comments, records labels and expands "
     "pseudo-instructions (li becomes addi or lui+ori, move becomes add, nop becomes sll $0,$0,0). Pass 2 encodes every instruction "
     "and resolves branch offsets (PC-relative, in words) and jump targets. It writes three files: .hex (one 8-digit hex word per line, no address, "
     "read by $readmemh), .bin (32 binary digits per line, no address) and .lst (address, machine code and source).")
para("Build and run (no compile step is needed):")
code("python tools/assembler.py asm/test1.s sim/test1\npython tools/assembler.py asm/os_minmaxmean.s sim/os")
para("Testing: both programs were assembled and executed on the CPU; the results in Sections 5 and 6 match the hand-computed values. "
     "Sample machine code (start of os_minmaxmean, from os.lst):")
code("".join(open(os.path.join(R, "sim", "os.lst")).readlines()[:12]))

# ---------------- 3 CPU ----------------
d.add_heading("3. Full CPU (Verilog)", 1)
para("Modules (rtl/cpu_parts.v, rtl/mips_cpu.v): pc_reg, instr_mem ($readmemh loads the program), regfile (32x32, two read ports, one write port, $0 fixed to 0), "
     "alu (AND, OR, ADD, XOR, NOR, SLL, SUB, SLT, SRL, LUI), data_mem (256 words), control, and the top-level mips_cpu that connects them.")
d.add_heading("3.1 JAL, JR, SLL and SRL: what changed", 2)
table([["Unit", "Change", "Reason"],
       ["Control unit", "New outputs JAL, JR, Shift. RegDst and WriteSrc widened to 2 bits.", "decode jal, jr, sll, srl"],
       ["Register file / write mux", "Destination-register mux gets a third input, constant 31. Write-data mux gets a third input, PC+4.", "jal stores the return address in $ra"],
       ["PC multiplexer", "Priority: JR (Read data 1) > Jump (26-bit target) > taken branch > PC+4.", "jr returns to the address held in $ra"],
       ["ALU", "SLL and SRL operations; ALU input A is chosen from shamt (instr[10:6]) when Shift = 1.", "constant shifts reuse the ALU"],
       ["Data memory", "No change; jr/jal do not use it.", "-"]])
para("Challenges and reasoning:", bold=True)
bullets([
    "jal produces two results in the same cycle: the new PC and the link value. The link value (PC+4) goes through the register-file write-data mux to $31 while the PC mux takes the jump target, so no extra cycle or register is needed.",
    "jr takes its target from the register-file output, so a new path from Read data 1 to the PC mux was added, and it has to win over the Jump and branch inputs. RegWrite is 0 for jr.",
    "Nested calls overwrite $ra (mean calls divide), so software saves $ra on the stack before the inner jal and restores it before jr.",
    "Single cycle, no delay slot: every branch and jump target is computed from PC+4.",
    "For sll/srl, the second source (rt) is the data operand, so the shift amount enters the ALU on input A instead of rs.",
])

d.add_heading("3.2 Datapath and control (modified)", 2)
d.add_picture(os.path.join(IMG, "datapath.png"), width=Inches(6.7))
p = d.add_paragraph("Figure 0: Single-cycle datapath in the textbook layout. Gray/black = original datapath, blue = control signals, "
    "red = hardware added for JAL, JR, SLL, SRL (and bne, bgez, zero-extended immediates). New units: JR multiplexer in front of the PC, "
    "3-input write-register multiplexer ($31 for JAL), second write-data multiplexer (PC+4 for JAL), ALU input-A multiplexer (shamt for SLL/SRL), "
    "branch logic for beq/bne/bgez, and the extra control outputs JR, JAL, Shift, ZeroExt, BranchNE, BranchGEZ.")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.runs[0].italic = True; p.runs[0].font.size = Pt(9)

# ---------------- 4 assembly programs ----------------
d.add_heading("4. Assembly programs", 1)
d.add_heading("4.1 Initial test program (test1.s)", 2)
para("Exercises ALU/logic, shifts, loop (sum 1..10 = 55), if/else, bgez, a procedure call square(7) = 49 and a nested call sumsq(3,4) = 25, "
     "and stores results in data memory.")
d.add_heading("4.2 MIN / MAX / MEAN program (os_minmaxmean.s)", 2)
para("main stores the ten integers 12, 45, 7, 89, 23, 56, 3, 78, 34, 63 with li + sw (no .data segment), then calls max, min and mean with jal. "
     "mean sums the array and calls divide (the course-provided subroutine) with jal/jr. The provided subroutine divides by the constant 2; since the mean of ten numbers needs a division by 10, "
     "the divisor is taken from $a1 instead. The algorithm (repeated subtraction with bgez) is unchanged. Expected: MAX = 89, MIN = 3, SUM = 410, MEAN = 41.")

# ---------------- 5 simulation ----------------
d.add_heading("5. Simulation in ModelSim 20.1 (results)", 1)
para("Steps: (1) assemble the program, (2) vlib work; vlog rtl/cpu_parts.v rtl/mips_cpu.v tb/cpu_tb.v, (3) vsim work.cpu_tb with the generic PROG set to the hex file, "
     "(4) run -all (3000 clock cycles, the program ends in a self-loop), (5) inspect register file, data memory and instruction memory. "
     "The testbench also compares the results with the expected values and prints ALL TESTS PASSED for both programs (run_all.ps1).")
d.add_heading("5.1 MIN / MAX / MEAN program", 2)
shot("os_dmem.png", (0, 150, 1100, 650), "Figure 1: Data memory (decimal). Left column = word index in hex. Row 00000000 holds the ten inputs; "
     "row 00000010 holds 89 (byte 0x40, MAX), 3 (0x44, MIN), 41 (0x48, MEAN), 410 (0x4C, SUM). The 128 at word 0x7F is the $ra saved on the stack.")
shot("os_rf.png", (0, 150, 1100, 250), "Figure 2: Register file (decimal, row label = first register of the row): $v0 = 41, $v1 = 410, $t4 = 410, $a1 = 10, $s0 = 410, $sp = 512, $ra = 128.")
shot("os_imem.png", (0, 150, 1000, 650), "Figure 3: Instruction memory (hex machine code loaded from os.hex), starting at address 0.")
shot("os_wave.png", (0, 150, 1552, 700), "Figure 4: Waveform of clk, pc, instr, alu_y and MemWrite for the first 1500 ns.")
d.add_heading("5.2 Initial assembly test program", 2)
shot("test1_t1rf.png", (0, 150, 1000, 250), "Figure 5: Register file (hex) after test1.s. Row 8: $t0 = 0xd (13), $t1 = 7, $t2 = 2, $t3 = 0xb (11), $t4 = 9, $t5 = 0xfffffff4, $t6 = 1, $t7 = 0x28 (40). "
     "Row 16: $s2 = 0x37 (55), $s3 = 1, $s4 = 7, $s5 = 0x31 (49), $s6 = 0x19 (25), $s7 = 0x12345678. Row 24: $t8 = 5, $t9 = 0x12345678.")
shot("test1_t1dm.png", (0, 150, 1100, 260), "Figure 6: Data memory after test1.s: mem[0] = 55, mem[4] = 49, mem[8] = 25, mem[12] = 305419896 (0x12345678).")
d.add_heading("5.3 Test results (transcript)", 2)
tr = rd("sim", "dump_os.txt")
code(tr[: tr.index("===== INSTRUCTION")], 8)

# ---------------- 6 code ----------------
d.add_heading("Appendix A: Verilog code", 1)
for f in ("cpu_parts.v", "mips_cpu.v"):
    d.add_heading("rtl/" + f, 2); code(rd("rtl", f), 7.5)
d.add_heading("tb/cpu_tb.v", 2); code(rd("tb", "cpu_tb.v"), 7.5)
d.add_heading("Appendix B: Assembly code", 1)
for f in ("test1.s", "os_minmaxmean.s"):
    d.add_heading("asm/" + f, 2); code(rd("asm", f), 8)
d.add_heading("Appendix C: Machine code listings (address, hex, binary, source)", 1)
for f in ("test1.lst", "os.lst"):
    d.add_heading("sim/" + f, 2); code(rd("sim", f), 6.5)
d.add_heading("Appendix D: Assembler source", 1)
code(rd("tools", "assembler.py"), 7.5)

out = os.path.join(R, "docs", "CSE332_Project_Report.docx")
d.save(out); print("saved", out)
