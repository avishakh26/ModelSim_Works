K,R,B,G="#222","#d00000","#1f5fbf","#777"
o=[]
def line(pts,c=K,w=1.6,dash=None,arrow=False):
    d=" ".join(f"{x},{y}" for x,y in pts)
    o.append(f'<polyline points="{d}" fill="none" stroke="{c}" stroke-width="{w}"'+(f' stroke-dasharray="{dash}"' if dash else '')+(f' marker-end="url(#a{"r" if c==R else "b" if c==B else "k"})"' if arrow else '')+'/>')
def dot(x,y,c=K): o.append(f'<circle cx="{x}" cy="{y}" r="3" fill="{c}"/>')
import html
def text(x,y,s,c=K,sz=11,anchor="start",b=False):
    s=html.escape(s,quote=False); o.append(f'<text x="{x}" y="{y}" fill="{c}" font-size="{sz}" text-anchor="{anchor}"'+(' font-weight="bold"' if b else '')+f'>{s}</text>')
def rect(x,y,w,h,label=None,c=K,fill="#fff",lines=None,r=0):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{c}" stroke-width="1.8"/>')
    if label:
        for i,l in enumerate(label.split("|")): text(x+w/2,y+h/2+4+(i-(label.count("|"))/2)*14,l,c,11,"middle",True)
def ell(cx,cy,rx,ry,label,c=K,fill="#fff"):
    o.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{c}" stroke-width="1.8"/>')
    for i,l in enumerate(label.split("|")): text(cx,cy+4+(i-(label.count("|"))/2)*13,l,c,10.5,"middle",True)
def mux(x,y,w,h,c=K,labels=("0","1")):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#fff" stroke="{c}" stroke-width="1.8"/>')
    text(x+w/2,y+h/2+4,"M|u|x".replace("|",""),c,9,"middle",True)
def sel(x,y,name,c=B,up=False):  # select stub
    y2=y+14 if not up else y-14
    line([(x,y),(x,y2)],c,1.4); text(x,y2+(12 if not up else -3),name,c,10,"middle",True)
def ctl(y,name,c=B): line([(440,y),(466,y)],c,1.4); text(470,y+4,name,c,10.5,b=True)

W,H=1420,800
# --- title
TITLE=(20,26)
text(20,26,"Modified single-cycle MIPS datapath: JAL, JR, SLL, SRL added (new hardware in RED)",K,16,b=True)
# --- PC + fetch
rect(30,400,50,70,"PC"); rect(150,385,100,110,"Instruction|memory")
text(153,402,"Read address",K,8.5); text(250,478,"Instr[31-0]",K,9,"end")
line([(80,435),(150,435)],arrow=True); dot(120,435)
line([(120,435),(120,100),(170,100)],arrow=True)
o.append(f'<polygon points="170,72 230,97 230,127 170,152" fill="#fff" stroke="{K}" stroke-width="1.8"/>'); text(190,116,"Add",K,11,b=True)
line([(150,140),(170,140)],arrow=True); text(140,144,"4",K,11,"end",True)
line([(250,435),(285,435)]); dot(285,435)
line([(285,45),(285,590)])                       # instruction bus
# PC+4 bus
line([(230,112),(700,112)]); dot(262,112)
line([(700,112),(730,112)],arrow=True); dot(700,112)
line([(700,112),(700,62),(820,62),(820,105),(830,105)],arrow=True)
text(560,106,"PC+4",K,10)
# jump address
line([(285,45),(328,45)],arrow=True); ell(360,45,32,18,"Shift|left 2")
line([(392,45),(870,45),(870,140),(900,140)],arrow=True); text(500,40,"Jump address [31-0]  ( {PC+4[31-28], Instr[25-0]<<2} )",K,10)
# control
ell(400,230,58,88,"Control")
line([(285,230),(342,230)],arrow=True); text(292,224,"Instr[31-26]",K,9.5)
for i,(n,c) in enumerate([("RegDst",B),("Jump",B),("Branch",B),("MemWrite",B),("MemtoReg",B),("ALUSrc",B),("RegWrite",B),("ALUOp",B),("JAL",R),("JR",R),("Shift",R)]):
    ctl(160+i*13.5,n,c)
# register file
rect(420,330,130,150,fill="#fff"); text(485,474,"Registers",K,11,"middle",True)
text(424,356,"Read register 1",K,9); text(424,388,"Read register 2",K,9); text(424,422,"Write register",K,9); text(424,458,"Write data",K,9)
text(546,356,"Read data 1",K,9,"end"); text(546,404,"Read data 2",K,9,"end")
sel(485,480,"RegWrite",B)
line([(285,352),(420,352)],arrow=True); text(300,347,"Instr[25-21]",K,9)
line([(285,386),(420,386)],arrow=True); text(300,381,"Instr[20-16]",K,9)
# write-register mux (3-input)  NEW
rect(345,412,30,72,c=R); text(360,452,"Mux",R,9,"middle",True)
line([(310,386),(310,424),(345,424)],arrow=True); dot(310,386)
line([(285,447),(345,447)],R,arrow=True); text(289,443,"Instr[15-11]",R,8.5)
line([(300,472),(345,472)],R,arrow=True); text(302,468,"5'd31 ($ra)",R,8.5)
text(342,420,"0",R,9,"end"); text(342,445,"1",R,9,"end")
line([(375,440),(402,440),(402,422),(420,422)],R,arrow=True)
line([(354,484),(354,498)],B,1.4); text(350,510,"RegDst",B,10,"end",True); line([(368,484),(368,498)],R,1.4); text(372,510,"JAL",R,10,"start",True)
# sign extend / shamt / alu ctrl taps
rect(400,540,70,40,"Sign|extend"); line([(285,560),(400,560)],arrow=True); text(300,555,"Instr[15-0]",K,9)
line([(285,520),(620,520),(620,383),(630,383)],R,arrow=True); text(292,534,"Instr[10-6] (shamt)",R,9.5)
line([(285,590),(672,590)],arrow=True); text(300,585,"Instr[5-0]",K,9)
# ALU-A mux NEW, ALUSrc mux, ALU
rect(630,335,28,66,c=R); text(644,372,"Mux",R,9,"middle",True); text(626,356,"0",R,9,"end"); text(626,387,"1",R,9,"end")
line([(550,352),(630,352)],arrow=True); dot(570,352)
line([(658,368),(675,368),(675,360),(690,360)],R,arrow=True)
sel(644,401,"Shift",B); 
mux(630,420,28,70); text(626,439,"0",K,9,"end"); text(626,479,"1",K,9,"end")
line([(550,400),(610,400),(610,435),(630,435)],arrow=True); dot(610,400)
line([(470,560),(590,560),(590,475),(630,475)],arrow=True); dot(590,560); dot(590,475)
line([(590,560),(590,175),(620,175)],arrow=True)
line([(658,455),(675,455),(675,430),(690,430)],arrow=True)
sel(644,490,"ALUSrc",B)
o.append(f'<polygon points="690,340 770,365 770,425 690,450 690,410 705,395 690,380" fill="#fff" stroke="{K}" stroke-width="1.8"/>'); text(730,400,"ALU",K,12,"middle",True)
text(766,360,"Zero",K,9,"end")
ell(720,590,48,26,"ALU|control"); line([(720,564),(720,452)],B,1.5,arrow=True); text(724,548,"ALUOp",B,9.5); line([(720,564),(720,552)],B)
text(722,632,"(ALUControl 0101 = SLL, 0110 = SRL)",R,9.5,"middle")
# branch path
ell(650,175,30,18,"Shift|left 2")
o.append(f'<polygon points="730,82 790,107 790,137 730,162" fill="#fff" stroke="{K}" stroke-width="1.8"/>'); text(750,126,"Add",K,11,b=True)
line([(680,175),(705,175),(705,148),(730,148)],arrow=True)
line([(790,122),(810,122),(810,135),(830,135)],arrow=True)
mux(830,90,28,66); text(826,109,"0",K,9,"end"); text(826,139,"1",K,9,"end")
# AND gate for PCSrc
o.append(f'<path d="M800,205 h14 a16,16 0 0 1 0,32 h-14 z" fill="#fff" stroke="{K}" stroke-width="1.8"/>')
text(784,214,"Branch",B,9.5,"end",True); line([(786,213),(800,213)],B,1.4)
line([(770,372),(790,372),(790,230),(800,230)],arrow=True); text(740,226,"Zero^BNE",K,9)
line([(830,221),(844,221),(844,156)],arrow=True); text(850,200,"PCSrc",K,10)
line([(858,123),(880,123),(880,110),(900,110)],arrow=True)
# Jump mux
mux(900,90,28,70); text(896,113,"0",K,9,"end"); text(896,143,"1",K,9,"end"); sel(914,160,"Jump",B)
# JR mux NEW
rect(960,90,28,70,c=R); text(974,129,"Mux",R,9,"middle",True); text(956,113,"0",R,9,"end"); text(956,143,"1",R,9,"end"); sel(974,160,"JR",R)
line([(928,125),(945,125),(945,110),(960,110)],arrow=True)
line([(570,352),(570,20),(945,20),(945,140),(960,140)],R,arrow=True); text(600,16,"Read data 1 (rs = $ra)  to PC  (JR)",R,10)
line([(988,125),(1010,125),(1010,8),(15,8),(15,435),(30,435)],arrow=True)
# data memory
rect(830,395,100,100,"Data|memory"); text(834,423,"Address",K,9); text(834,483,"Write data",K,9); text(926,423,"Read data",K,9,"end")
sel(880,495,"MemWrite",B)
line([(770,420),(830,420)],arrow=True); dot(800,420)
line([(800,420),(800,510),(960,510),(960,440),(980,440)],arrow=True)
line([(610,435),(610,530),(815,530),(815,480),(830,480)],arrow=True); dot(610,435)
line([(930,420),(955,420),(955,415),(980,415)],arrow=True)
mux(980,400,28,70); text(976,419,"1",K,9,"end"); text(976,444,"0",K,9,"end"); sel(994,470,"MemtoReg",B)
line([(1008,435),(1030,435),(1030,420),(1050,420)],arrow=True)
# JAL data mux NEW
rect(1050,400,28,70,c=R); text(1064,439,"Mux",R,9,"middle",True); text(1046,424,"0",R,9,"end"); text(1046,456,"1",R,9,"end"); sel(1064,470,"JAL",R)
line([(262,112),(262,700),(1040,700),(1040,450),(1050,450)],R,arrow=True); dot(262,112,R); text(560,694,"PC+4  ->  $ra  (JAL)",R,10)
line([(1078,435),(1110,435),(1110,650),(395,650),(395,458),(420,458)],arrow=True)
# legend / notes
rect(1130,520,270,210,fill="#fafafa",r=6)
text(1142,542,"Legend",K,12,b=True)
line([(1142,556),(1182,556)],R,2.5); text(1190,560,"new hardware / signals",R,10.5)
line([(1142,574),(1182,574)],K,2.5); text(1190,578,"original datapath",K,10.5)
line([(1142,592),(1182,592)],B,2.5); text(1190,596,"control signals",B,10.5)
for i,s in enumerate(["JAL: $31 <- PC+4, PC <- jump address","  write-reg mux = $31, write-data mux = PC+4","JR : PC <- Read data 1 ($ra), RegWrite = 0","SLL/SRL: ALU A = shamt (Instr[10-6]),","  ALU B = rt, ALUControl 0101 / 0110"]):
    text(1142,622+i*17,s,K,10)
svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial, Helvetica, sans-serif"><defs>'
for n,c in (("k",K),("r",R),("b",B)):
    svg+=f'<marker id="a{n}" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="{c}"/></marker>'
svg+=f'</defs><rect width="{W}" height="{H}" fill="#fff"/>'+"".join(o[:1])+'<g transform="translate(0,40)">'+"".join(o[1:])+'</g>'+'</svg>'
open("datapath_modified.svg","w",encoding="utf-8").write(svg)
import fitz
d=fitz.open("datapath_modified.svg"); pdf=fitz.open("pdf",d.convert_to_pdf()); pdf[0].get_pixmap(dpi=130).save("datapath_modified.png")
