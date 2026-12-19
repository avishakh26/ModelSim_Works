"""Draws the single-cycle datapath in the textbook style (gray datapath, blue control,
new hardware for JAL / JR / SLL / SRL / bne / bgez in red).  Output: docs/images/datapath.svg + .png"""
import os, subprocess, html

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
K, G, B, RD = "#111", "#8a8a8a", "#1aa3e8", "#e01010"   # black, gray, control blue, new = red
o = []
FONT = "Arial, Helvetica, sans-serif"


def line(pts, c=G, w=2.2, arrow=False):
    d = " ".join(f"{x},{y}" for x, y in pts)
    m = ""
    if arrow:
        m = f' marker-end="url(#ar{ {K:"k",G:"g",B:"b",RD:"r"}[c] })"'
    o.append(f'<polyline points="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"{m}/>')


def dot(x, y, c=K):
    o.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{c}"/>')


def text(x, y, s, c=K, sz=15, anchor="start", b=False):
    o.append(f'<text x="{x}" y="{y}" fill="{c}" font-size="{sz}" font-family="{FONT}" text-anchor="{anchor}"'
             f'{" font-weight=\"bold\"" if b else ""}>{html.escape(s, quote=False)}</text>')


def box(x, y, w, h, c=K, sw=2):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="{c}" stroke-width="{sw}"/>')


def ell(cx, cy, rx, ry, c=K, sw=2):
    o.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#fff" stroke="{c}" stroke-width="{sw}"/>')


def poly(pts, c=K, sw=2):
    d = " ".join(f"{x},{y}" for x, y in pts)
    o.append(f'<polygon points="{d}" fill="#fff" stroke="{c}" stroke-width="{sw}"/>')


def mux(x, y, w, h, c=G, top="1", bot="0", tc=None):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{w/2}" fill="#fff" stroke="{c}" stroke-width="2"/>')
    tc = tc or c
    cy = y + h / 2
    for i, ch in enumerate("Mux"):
        text(x + w / 2, cy - 14 + i * 16, ch, tc, 14, "middle", True)


# ------------------------------------------------------------------ canvas
W, H = 1300, 1110
o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
o.append('<defs>' + "".join(
    f'<marker id="ar{n}" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto" markerUnits="userSpaceOnUse">'
    f'<path d="M0,0 L9,4.5 L0,9 z" fill="{c}"/></marker>' for n, c in (("k", K), ("g", G), ("b", B), ("r", RD))) + '</defs>')
o.append(f'<rect width="{W}" height="{H}" fill="#fff"/>')

BUS = 238          # instruction bus x
# ------------------------------------------------------------------ fetch
box(48, 403, 36, 114); text(66, 465, "PC", K, 16, "middle", True)
box(113, 437, 111, 161)
text(122, 456, "Read", K, 15); text(122, 472, "address", K, 15)
text(218, 520, "Instruction", K, 15, "end"); text(218, 536, "[31–0]", K, 15, "end")
text(168, 570, "Instruction", K, 15, "middle", True); text(168, 587, "memory", K, 15, "middle", True)
line([(84, 460), (113, 460)], K, 2.2, True); dot(92, 460)
line([(92, 460), (92, 85), (155, 85)], K, 2.2, True)
line([(110, 172), (155, 172)], K, 2.2, True); text(104, 177, "4", K, 16, "end")
poly([(155, 55), (213, 82), (213, 148), (155, 200)]); text(176, 135, "Add", K, 16, "middle", True)
line([(224, 525), (BUS, 525)], K); dot(BUS, 525)
line([(BUS, 62), (BUS, 870)], K)

# PC+4 line
line([(213, 115), (305, 115), (305, 125)], K)  # tiny jog replaced below
o.pop()
line([(213, 125), (718, 125)], K, 2.2, True)
dot(305, 125); dot(655, 125); dot(480, 125)
line([(655, 125), (655, 87), (918, 87)], G, 2.2, True)

# jump address
text(205, 40, "Instruction [25–0]", K, 15)
line([(BUS, 62), (357, 62)], K, 2.2, True); dot(BUS, 62)
text(330, 55, "26", K, 14, "end"); text(425, 78, "28", K, 14)
ell(385, 52, 28, 30, K); text(385, 48, "Shift", K, 14, "middle", True); text(385, 64, "left 2", K, 14, "middle", True)
text(433, 40, "Jump address [31–0]", K, 15)
line([(413, 62), (972, 62), (972, 88), (1005, 88)], K, 2.2, True)
line([(480, 125), (480, 62)], K); text(489, 100, "PC + 4 [31–28]", K, 15)

# branch adder
poly([(718, 92), (822, 126), (822, 190), (718, 222)], G)
text(742, 165, "Add", K, 16, "middle", True); text(808, 168, "ALU", G, 15, "end"); text(808, 184, "result", G, 15, "end")
ell(670, 205, 27, 30, G); text(670, 201, "Shift", G, 14, "middle", True); text(670, 217, "left 2", G, 14, "middle", True)
line([(697, 205), (718, 205)], G, 2.2, True)
line([(822, 160), (918, 160)], G, 2.2, True)
# branch mux (PCSrc) and jump mux
mux(918, 73, 22, 112, G); text(912, 92, "0", G, 14, "end"); text(912, 165, "1", G, 14, "end")
mux(1005, 73, 26, 114, K, tc=K); text(1000, 92, "1", K, 14, "end"); text(1000, 176, "0", K, 14, "end")
line([(940, 130), (965, 130), (965, 172), (1005, 172)], G, 2.2, True)

# JR mux (new) and PC feedback
mux(1085, 73, 28, 114, RD)
text(1080, 92, "1", RD, 14, "end"); text(1080, 176, "0", RD, 14, "end")
line([(1031, 130), (1050, 130), (1050, 172), (1085, 172)], K, 2.2, True)
line([(1113, 130), (1135, 130), (1135, 12), (28, 12), (28, 460), (48, 460)], K, 2.2, True)

# ------------------------------------------------------------------ control unit
CX, CY, CRX, CRY = 437, 332, 40, 150
ell(CX, CY, CRX, CRY, B, 2.4)
text(CX, CY + 5, "Control", B, 17, "middle", True)
line([(BUS, 332), (397, 332)], K, 2.2, True); dot(BUS, 332)
text(252, 325, "Instruction [31–26]", K, 15)
names = ["RegDst", "Jump", "JR", "Branch", "BranchNE", "BranchGEZ", "MemRead", "MemtoReg", "JAL",
         "MemWrite", "ALUOp", "ALUSrc", "Shift", "ZeroExt", "RegWrite"]
new = {"JR", "BranchNE", "BranchGEZ", "JAL", "Shift", "ZeroExt"}
cy = {n: 206 + 18 * i for i, n in enumerate(names)}
import math
def edge(y):
    return CX + CRX * math.sqrt(max(0, 1 - ((y - CY) / CRY) ** 2))
def col(n): return RD if n in new else B
def ctl(n, route):
    y = cy[n]; c = col(n)
    pts = [(edge(y) - 1, y)] + route
    line(pts, c, 2.2, True)
for n in names:
    text(484, cy[n] - 4, n + ("[1:0]" if n in ("RegDst", "MemtoReg") else ""), col(n), 15)
    # label sits on top of the long horizontal line

ctl("RegDst", [(466, 206), (466, 170), (230, 170), (230, 745), (397, 745), (397, 696)])
ctl("Jump", [(620, 224), (620, 42), (1018, 42), (1018, 73)])
ctl("JR", [(1099, 242), (1099, 187)])
ctl("Branch", [(838, 260)])
ctl("BranchNE", [(838, 278)])
ctl("BranchGEZ", [(838, 296)])
ctl("MemRead", [(950, 314), (950, 571)])
ctl("MemtoReg", [(1021, 332), (1021, 590)])
ctl("JAL", [(1089, 350), (1089, 590)])
ctl("MemWrite", [(905, 368), (905, 571)])
ctl("ALUOp", [(612, 386), (612, 742), (700, 742), (700, 757)])
ctl("ALUSrc", [(692, 404), (692, 601), (662, 601), (662, 613)])
ctl("Shift", [(664, 422), (664, 535)])
ctl("ZeroExt", [(586, 440), (586, 735), (520, 735), (520, 742)])
ctl("RegWrite", [(505, 458), (505, 502)])
# bring RegWrite etc. stubs: fix the first point of the RegWrite route (starts at its own y)

# ------------------------------------------------------------------ register file
RX0, RY0, RW, RH = 431, 502, 149, 214
box(RX0, RY0, RW, RH, G)
for lab, y in (("Read", 523), ("Write", 626), ("Write", 679)):
    pass
text(RX0 + 8, 520, "Read", G, 15); text(RX0 + 8, 536, "register 1", G, 15)
text(RX0 + 8, 582, "Read", G, 15); text(RX0 + 8, 598, "register 2", G, 15)
text(RX0 + 8, 645, "Write", G, 15); text(RX0 + 8, 661, "register", G, 15)
text(RX0 + 8, 698, "Write", G, 15); text(RX0 + 8, 714, "data", G, 15)
text(RX0 + RW - 6, 540, "Read", G, 15, "end"); text(RX0 + RW - 6, 556, "data 1", G, 15, "end")
text(RX0 + RW - 6, 616, "Read", G, 15, "end"); text(RX0 + RW - 6, 632, "data 2", G, 15, "end")
text(RX0 + RW - 8, 706, "Registers", G, 15, "end", True)
# instruction taps
text(252, 507, "Instruction [25–21]", G, 15); line([(BUS, 512), (RX0, 512)], G, 2.2, True); dot(BUS, 512, G)
text(252, 577, "Instruction [20–16]", G, 15); line([(BUS, 582), (RX0, 582)], G, 2.2, True); dot(BUS, 582, G)
text(252, 637, "Instruction [15–11]", G, 15)
# write-register mux (3 inputs, new)
box(380, 588, 34, 108, RD, 2)
text(397, 630, "M", RD, 13, "middle", True); text(397, 645, "u", RD, 13, "middle", True); text(397, 660, "x", RD, 13, "middle", True)
o[-3] = o[-3];
text(376, 609, "0", RD, 13, "end"); text(376, 646, "1", RD, 13, "end"); text(376, 682, "2", RD, 13, "end")
line([(352, 582), (352, 605), (380, 605)], G, 2.2, True); dot(352, 582, G)
line([(BUS, 642), (380, 642)], G, 2.2, True); dot(BUS, 642, G)
line([(323, 678), (380, 678)], RD, 2.2, True); text(322, 673, "5'd31", RD, 14, "end")
line([(414, 650), (422, 650), (422, 645), (RX0, 645)], G, 2.2, True)
# regs outputs
line([(580, 548), (650, 548)], G, 2.2, True); dot(604, 548, G)
line([(580, 630), (647, 630)], G, 2.2, True); dot(596, 630, G)

# ------------------------------------------------------------------ sign extend / ALU control
ell(520, 800, 33, 58, G)
text(520, 792, "Sign-", G, 15, "middle", True); text(520, 809, "extend", G, 15, "middle", True)
text(252, 795, "Instruction [15–0]", G, 15); line([(BUS, 800), (487, 800)], G, 2.2, True); dot(BUS, 800, G)
text(470, 788, "16", G, 14, "end"); text(575, 790, "32", G, 14)
line([(553, 800), (630, 800), (630, 205), (643, 205)], G, 2.2, True)
dot(630, 683, G)
line([(630, 683), (647, 683)], G, 2.2, True)
ell(700, 805, 38, 48, G); text(700, 800, "ALU", G, 16, "middle", True); text(700, 818, "control", G, 16, "middle", True)
text(252, 865, "Instruction [5–0]", G, 15); line([(BUS, 870), (700, 870), (700, 853)], G, 2.2, True); dot(BUS, 870, G)
line([(738, 805), (760, 805), (760, 664)], B, 3.4, True)

# ------------------------------------------------------------------ shamt (new) / ALU input muxes
text(252, 721, "Instruction [10–6]", RD, 15); line([(BUS, 727), (620, 727), (620, 576), (650, 576)], RD, 2.2, True); dot(BUS, 727, RD)
text(612, 744, "5", RD, 13, "end")
mux(650, 535, 28, 56, RD); text(646, 552, "0", RD, 13, "end"); text(646, 580, "1", RD, 13, "end")
line([(678, 562), (703, 562)], G, 2.2, True)
mux(647, 613, 30, 90, G); text(643, 634, "0", G, 13, "end"); text(643, 687, "1", G, 13, "end")
line([(677, 658), (703, 658)], G, 2.2, True)
# ALU
poly([(703, 537), (803, 570), (803, 650), (703, 682), (703, 640), (724, 609), (703, 578)], K)
text(738, 614, "ALU", K, 16, "start", True)
text(752, 586, "Zero", K, 13); text(786, 628, "ALU", K, 13, "end"); text(786, 642, "result", K, 13, "end")
# branch logic (new) and its inputs
box(838, 252, 70, 52, RD)
text(873, 274, "Branch", RD, 14, "middle", True); text(873, 290, "logic", RD, 14, "middle", True)
line([(908, 278), (929, 278), (929, 185)], RD, 2.2, True)
line([(604, 500), (890, 500), (890, 304)], RD, 2.2, True)
line([(596, 490), (855, 490), (855, 304)], RD, 2.2, True)
dot(604, 500, RD); dot(596, 490, RD)
line([(596, 630), (596, 720), (842, 720)], G, 2.2, True)
# Rd1 -> JR path
line([(604, 548), (604, 28), (1070, 28), (1070, 88), (1085, 88)], RD, 2.2, True)

# ------------------------------------------------------------------ data memory
box(842, 571, 126, 190, G)
text(850, 606, "Address", G, 15); text(962, 598, "Read", G, 15, "end"); text(962, 614, "data", G, 15, "end")
text(850, 712, "Write", G, 15); text(850, 728, "data", G, 15)
text(905, 674, "Data", G, 15, "middle", True); text(905, 692, "memory", G, 15, "middle", True)
line([(803, 610), (842, 610)], G, 2.2, True); dot(818, 610, G)
line([(818, 610), (818, 775), (985, 775), (985, 670), (1007, 670)], G, 2.2, True)
line([(968, 610), (1007, 610)], G, 2.2, True)
mux(1007, 590, 28, 100, G)
text(1003, 614, "1", G, 13, "end"); text(1003, 675, "0", G, 13, "end")
# JAL write-data mux (new)
mux(1075, 590, 28, 110, RD); text(1071, 645, "0", RD, 13, "end"); text(1071, 685, "1", RD, 13, "end")
line([(1035, 640), (1075, 640)], G, 2.2, True)
line([(305, 125), (305, 935), (1050, 935), (1050, 680), (1075, 680)], RD, 2.2, True)
text(700, 928, "PC + 4 → $ra  (JAL link)", RD, 15)
line([(1103, 660), (1135, 660), (1135, 905), (419, 905), (419, 698), (RX0, 698)], G, 2.2, True)

# ------------------------------------------------------------------ remarks / legend
text(14, 1102, "ALUOp feeds the ALU control; in the Verilog this decode is inside the control module (ALUCtl).", "#555", 13)
box(480, 965, 760, 125, "#999", 1.5)
text(495, 990, "Legend", K, 16, "start", True)
line([(495, 1005), (540, 1005)], K, 2.4); text(550, 1010, "instruction fetch / PC path", K, 14)
line([(495, 1027), (540, 1027)], G, 2.4); text(550, 1032, "datapath (as in the textbook)", K, 14)
line([(495, 1049), (540, 1049)], B, 2.4); text(550, 1054, "control signals", K, 14)
line([(495, 1071), (540, 1071)], RD, 2.4); text(550, 1076, "new hardware: JAL, JR, SLL, SRL, bne, bgez, andi/ori/lui", K, 14)
text(780, 1010, "JAL: $31 <- PC+4, PC <- target", "#444", 13)
text(780, 1032, "JR: PC <- rs ($ra)", "#444", 13)
text(780, 1054, "SLL/SRL: ALU input A <- shamt", "#444", 13)
o.append("</svg>")
svg = "\n".join(o)
out_dir = os.path.join(R, "docs", "images")
sp = os.path.join(out_dir, "datapath.svg"); open(sp, "w", encoding="utf-8").write(svg)
edge_exe = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
png = os.path.join(out_dir, "datapath.png")
subprocess.run([edge_exe, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1.6",
                f"--window-size={W},{H}", f"--screenshot={png}", "file:///" + sp.replace("\\", "/")],
               check=True, capture_output=True)
print("wrote", png)
