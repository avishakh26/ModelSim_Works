# CSE332 Project – 32-bit Single-Cycle MIPS CPU, Assembler and Mini-OS (ModelSim)

## 1. Folder layout
| Path | Content |
|---|---|
| `tools/assembler.py` | Two-pass assembler (Python). Emits `.hex`, `.bin` (no address) and `.lst` (with address) |
| `asm/test1.s` | Initial assembly test (ALU, logic, shifts, loop, branch, `jal`/`jr`, nested call) |
| `asm/os_minmaxmean.s` | "Mini OS": `main` calls `max`, `min`, `mean` (→ `divide`) |
| `rtl/cpu_parts.v`, `rtl/mips_cpu.v` | Verilog: PC, instr. memory, register file, ALU, data memory, control, top level |
| `tb/cpu_tb.v` | Testbench: runs program, dumps registers / data memory / instruction memory, self-checks |
| `sim/` | Generated `*.hex`, `*.bin`, `*.lst`, `dump_*.txt`, ModelSim `work` library |
| `run_all.ps1` | One command rebuild + simulate in ModelSim 20.1 |

## 2. ISA design (and reasoning, MIPS perspective)
* **32-bit fixed-length instructions, 3 formats** (as in MIPS) – fixed length makes fetch/decoding trivial in a single-cycle design.
* **Three-operand register form** (`add rd, rs, rt`) – avoids extra move instructions; memory is accessed **only by `lw`/`sw`** (load/store architecture), keeping the ALU path simple.
* **32 general registers** `$zero..$ra` (MIPS names; `$0` hard-wired to 0, `$ra`=`$31` for `jal`, `$sp`=`$29` for the stack). 5-bit fields.

| Format | 31‥26 | 25‥21 | 20‥16 | 15‥11 | 10‥6 | 5‥0 |
|---|---|---|---|---|---|---|
| R | op=0 | rs | rt | rd | shamt | funct |
| I | op | rs | rt | immediate[15:0] | | |
| J | op | address[25:0] | | | | |

| Type | Instr | op | funct | Meaning |
|---|---|---|---|---|
| Arith | add / sub | 00 | 20 / 22 | rd = rs ± rt |
| Arith | addi | 08 | – | rt = rs + sext(imm) |
| Logic | and / or / xor / nor | 00 | 24/25/26/27 | bitwise |
| Logic | andi / ori / lui | 0C / 0D / 0F | – | immediate logic, `lui` loads upper half |
| Compare | slt / slti | 00 / 0A | 2A / – | rd = (rs < rt) signed |
| Shift | **sll / srl** | 00 | 00 / 02 | rd = rt << / >> shamt |
| Memory | lw / sw | 23 / 2B | – | load / store word |
| Branch | beq / bne / bgez | 04 / 05 / 01 (rt=1) | – | PC-relative, offset in words |
| Jump | j / **jal** | 02 / 03 | – | 26-bit pseudo-direct; jal also `$ra = PC+4` |
| Jump | **jr** | 00 | 08 | PC = rs |
| Pseudo | li, move, nop | – | – | `addi`/`lui+ori`, `add rd,rs,$zero`, `sll $0,$0,0` |

Why this set: arithmetic + logic + `slt`/branches give conditions and loops; `lw/sw` + `jal/jr` + `$sp` give procedures and recursion; `lui/ori` build any 32-bit constant, so C-like integer programs (loops, if/else, function calls, arrays) can run.
`bgez` is included because the provided divide subroutine uses it.

I/O: memory-mapped through data memory – the program writes results to fixed data-memory addresses (MAX `0x40`, MIN `0x44`, MEAN `0x48`, SUM `0x4C`) which are inspected in ModelSim.

## 3. Datapath / control changes for JAL, JR, SLL, SRL
| Unit | Change | Why |
|---|---|---|
| Control | new signals `JAL`, `JR`, `Shift`; `RegDst` and `WriteSrc` widened to 2 bits | decode jal / jr / sll / srl |
| Register file | write-register mux gets 3rd input constant **31**; write-data mux gets 3rd input **PC+4** | `jal` saves return address in `$ra` |
| PC mux | priority: `JR` → rs value, `Jump` → `{PC+4[31:28], addr26, 00}`, branch → PC+4+off·4, else PC+4 | `jr` returns to caller using `$ra` read from the register file |
| ALU | ops SLL, SRL added; ALU input A mux selects `shamt` (instr[10:6]) when `Shift=1` | constant shifts reuse the ALU |
| Register file | `jr` has `RegWrite=0`; `jal` has `RegWrite=1` | jr must not write anything |

Challenges: (1) `jal` needs *two* results in one cycle – new PC (jump target) and `$ra` (PC+4) – solved by writing `PC+4` through the register-file write-data mux while the PC mux takes the jump address. (2) `jr` takes its target from the register-file output, so the PC mux gains a path from `Read data 1`, which must have priority over `Jump`/branch. (3) Nested calls (`mean → divide`) overwrite `$ra`, so software saves it on the stack (`sw $ra,0($sp)`). (4) Single-cycle, no delay slots: branch/jump targets use `PC+4`.

## 4. Assembler – build, run, test
`python tools/assembler.py asm/test1.s sim/test1` (needs Python 3, no compile step). Pass 1 expands pseudo-ops and records labels; pass 2 encodes. Output `*.hex` has one 8-digit hex word per line without address (`$readmemh`), `*.bin` the same in binary (`$readmemb`). Tested by assembling both programs and by running them on the CPU (results below).

## 5. How to run in ModelSim
Command line: `.\run_all.ps1`. GUI: create project, add `rtl/*.v` and `tb/cpu_tb.v`, compile, `vsim work.cpu_tb` (override generics `PROG` = `"test1.hex"` or `"os.hex"` with the files in the working directory), `run -all`, then inspect `dut/RF/r`, `dut/DMEM/mem`, `dut/IMEM/mem` in the Objects/Memory window.

## 6. Results (ModelSim 20.1, both programs: *ALL TESTS PASSED*)
**Initial assembly test (`test1.s`)** – registers: `$t0=13 $t1=7 $t2=2 $t3=11 $t4=9 $t5=0xFFFFFFF4 $t6=1 $t7=40 $t8=5 $t9=0x12345678 $s2=55 $s3=1 $s4=7 $s5=49 $s6=25 $s7=0x12345678`; data memory `[0]=55, [4]=49, [8]=25, [12]=0x12345678`.

**Mini-OS (`os_minmaxmean.s`)** – input {12,45,7,89,23,56,3,78,34,63}, sum 410:
| Address | Value |
|---|---|
| 0x40 | **89** (MAX) |
| 0x44 | **3** (MIN) |
| 0x48 | **41** (MEAN = 410 / 10) |
| 0x4C | 410 (SUM) |

Note: the course divide routine divides by the constant 2; for a mean of ten numbers it was generalised to use `$a1` as divisor (same algorithm and structure). Full dumps: `sim/dump_test1.txt`, `sim/dump_os.txt`.
Screenshots required by the outline: open `dut/DMEM/mem` in ModelSim's Memory List after `run -all` (or use the dump files).
