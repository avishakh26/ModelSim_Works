// mips_cpu.v - top level: 32-bit single-cycle CPU, separate instruction / data memory
`timescale 1ns/1ps
module mips_cpu #(parameter PROGRAM = "program.hex")(input clk, input reset);
    wire [31:0] pc, instr, pc_plus4;
    wire [31:0] rd1, rd2, imm, alu_a, alu_b, alu_y, mem_rd, wdata;
    wire [4:0]  waddr;
    wire        zero;
    wire        RegWrite, ALUSrc, MemRead, MemWrite, Branch, BranchNE, BranchGEZ,
                Jump, JAL, JR, Shift, ZeroExt;
    wire [1:0]  RegDst, WriteSrc;
    wire [3:0]  ALUCtl;

    // ---- instruction fetch ----
    instr_mem #(.FILE(PROGRAM)) IMEM(.addr(pc), .instr(instr));
    assign pc_plus4 = pc + 32'd4;

    // ---- control ----
    control CU(.op(instr[31:26]), .funct(instr[5:0]), .rt(instr[20:16]),
               .RegWrite(RegWrite), .RegDst(RegDst), .ALUSrc(ALUSrc),
               .MemRead(MemRead), .MemWrite(MemWrite), .WriteSrc(WriteSrc),
               .Branch(Branch), .BranchNE(BranchNE), .BranchGEZ(BranchGEZ),
               .Jump(Jump), .JAL(JAL), .JR(JR), .Shift(Shift),
               .ZeroExt(ZeroExt), .ALUCtl(ALUCtl));

    // ---- register file (write-register mux: rt / rd / $ra(31)) ----
    assign waddr = (RegDst == 2'd0) ? instr[20:16] :
                   (RegDst == 2'd1) ? instr[15:11] : 5'd31;
    assign wdata = (WriteSrc == 2'd0) ? alu_y :
                   (WriteSrc == 2'd1) ? mem_rd : pc_plus4;   // 2: JAL link
    regfile RF(.clk(clk), .reset(reset), .we(RegWrite),
               .ra1(instr[25:21]), .ra2(instr[20:16]), .wa(waddr), .wd(wdata),
               .rd1(rd1), .rd2(rd2));

    // ---- sign / zero extend, ALU ----
    assign imm   = ZeroExt ? {16'd0, instr[15:0]} : {{16{instr[15]}}, instr[15:0]};
    assign alu_a = Shift ? {27'd0, instr[10:6]} : rd1;         // shamt for SLL/SRL
    assign alu_b = ALUSrc ? imm : rd2;
    alu ALU(.a(alu_a), .b(alu_b), .ctl(ALUCtl), .y(alu_y), .zero(zero));

    // ---- data memory ----
    data_mem DMEM(.clk(clk), .we(MemWrite), .addr(alu_y), .wd(rd2), .rd(mem_rd));

    // ---- next PC logic ----
    wire eq        = (rd1 == rd2);
    wire take_br   = (Branch & eq) | (BranchNE & ~eq) | (BranchGEZ & ~rd1[31]);
    wire [31:0] br_target = pc_plus4 + {imm[29:0], 2'b00};
    wire [31:0] j_target  = {pc_plus4[31:28], instr[25:0], 2'b00};
    wire [31:0] next_pc   = JR ? rd1 :
                            Jump ? j_target :
                            take_br ? br_target : pc_plus4;
    pc_reg PCR(.clk(clk), .reset(reset), .next_pc(next_pc), .pc(pc));
endmodule
