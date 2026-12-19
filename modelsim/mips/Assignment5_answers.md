# CSE332 Assignment 5 – JAL, JR, SLL, SRL

## 1. Datapath changes (add to the given single-cycle figure)
| # | Change | Why |
|---|--------|-----|
| 1 | **Write-register mux → 3 inputs**: `Instr[20:16]` (0), `Instr[15:11]` (1), **constant 5'd31** (select with `JAL`) | JAL writes $ra ($31) |
| 2 | **Write-data mux → extra stage**: after the MemtoReg mux add a 2:1 mux, 0 = (MemtoReg result), 1 = **PC+4**, select = `JAL` | $ra ← PC+4 |
| 3 | **Final PC mux → extra stage**: after the Jump mux add a 2:1 mux, 0 = (Jump/branch result), 1 = **Read data 1** (register rs = $ra), select = `JR` | JR jumps to the address in the register |
| 4 | **ALU input-A mux (new)**: 0 = Read data 1, 1 = **{27'b0, Instr[10:6]}** (shamt), select = `Shift`; ALU input B stays Read data 2 (rt) | SLL/SRL shift rt by shamt |
| 5 | New control outputs from the Control box: `JAL`, `JR`, `Shift` | |
| 6 | JAL reuses the existing J path: `Instr[25:0] << 2` joined with `PC+4[31:28]`, `Jump = 1` | same target as J |

![Modified datapath](datapath_modified.png)

Files: `datapath_modified.png` (image) and `datapath_modified.svg` (editable).

## 2. Truth table (page 3)
| Instruction | RegDst | ALUSrc | MemToReg | RegWrite | MemWrite | PCSrc | ALUcont | Jump | JR | JAL | Shift |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **JAL** | x (reg = $31 forced) | x | x (data = PC+4) | **1** | 0 | 0 | x | **1** | 0 | **1** | 0 |
| **JR**  | x | x | x | **0** | 0 | 0 | x | 0 | **1** | 0 | 0 |
| **SLL** | 1 | 0 | 0 | 1 | 0 | 0 | **0101** | 0 | 0 | 0 | **1** |
| **SRL** | 1 | 0 | 0 | 1 | 0 | 0 | **0110** | 0 | 0 | 0 | **1** |

(`x` = don't care; the implemented `control.v` outputs 0 for them.)
JR is an R-type (opcode 000000, funct 001000), SLL funct 000000, SRL funct 000010, JAL opcode 000011.

## 3. Examples (decoded)
| Assembly | Fields | Machine code |
|---|---|---|
| `sll $t0, $t1, 4` | op 0, rs 0, rt 9, rd 8, shamt 4, funct 0x00 | `0x00094100` |
| `srl $t0, $t1, 2` | op 0, rs 0, rt 9, rd 8, shamt 2, funct 0x02 | `0x00094082` |
| `jal 0x00400020` | op 3, target = 0x00400020 >> 2 = 0x00100008 | `0x0C100008` |
| `jr $ra` | op 0, rs 31, rt 0, rd 0, shamt 0, funct 0x08 | `0x03E00008` |

Behaviour: `jal L` → `$31 ← PC+4; PC ← L`.  `jr $ra` → `PC ← $31`.
`sll $t0,$t1,4` → `$t0 ← $t1 << 4`.  `srl $t0,$t1,2` → `$t0 ← $t1 >> 2` (logical).

## 4. Code
`control.v` (modified, compiles in ModelSim with 0 errors). Fixes to the template: duplicate `Jump` port removed, `wire reg` → `reg`, `temp` widths made consistent (8 bits), default assignments added so there are no latches.
