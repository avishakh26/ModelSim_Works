// cpu_parts.v - building blocks of the 32-bit single-cycle CPU
`timescale 1ns/1ps

// ---------------- Program counter ----------------
module pc_reg(input clk, input reset, input [31:0] next_pc, output reg [31:0] pc);
    always @(posedge clk or posedge reset)
        if (reset) pc <= 32'd0; else pc <= next_pc;
endmodule

// ---------------- Instruction memory (read-only, loaded from file) ----------------
module instr_mem #(parameter FILE = "program.hex", parameter WORDS = 256)
                  (input [31:0] addr, output [31:0] instr);
    reg [31:0] mem [0:WORDS-1];
    integer i;
    initial begin
        for (i = 0; i < WORDS; i = i + 1) mem[i] = 32'd0;
        $readmemh(FILE, mem);
    end
    assign instr = mem[addr[31:2] % WORDS];
endmodule

// ---------------- Register file: 32 x 32, $0 = 0, 2 read / 1 write ----------------
module regfile(input clk, input reset, input we,
               input [4:0] ra1, ra2, wa, input [31:0] wd,
               output [31:0] rd1, rd2);
    reg [31:0] r [0:31];
    integer i;
    always @(posedge clk or posedge reset) begin
        if (reset) begin
            for (i = 0; i < 32; i = i + 1) r[i] <= 32'd0;
        end else if (we && wa != 5'd0)
            r[wa] <= wd;
    end
    assign rd1 = (ra1 == 5'd0) ? 32'd0 : r[ra1];
    assign rd2 = (ra2 == 5'd0) ? 32'd0 : r[ra2];
endmodule

// ---------------- ALU ----------------
// ALUControl: 0 AND, 1 OR, 2 ADD, 3 XOR, 4 NOR, 5 SLL, 6 SUB, 7 SLT, 8 SRL, 9 LUI
module alu(input [31:0] a, b, input [3:0] ctl, output reg [31:0] y, output zero);
    always @(*) begin
        case (ctl)
            4'd0: y = a & b;
            4'd1: y = a | b;
            4'd2: y = a + b;
            4'd3: y = a ^ b;
            4'd4: y = ~(a | b);
            4'd5: y = b << a[4:0];          // a = shamt, b = rt
            4'd6: y = a - b;
            4'd7: y = ($signed(a) < $signed(b)) ? 32'd1 : 32'd0;
            4'd8: y = b >> a[4:0];
            4'd9: y = {b[15:0], 16'd0};     // LUI
            default: y = 32'd0;
        endcase
    end
    assign zero = (y == 32'd0);
endmodule

// ---------------- Data memory (word-addressed storage, byte address in) ----------------
module data_mem #(parameter WORDS = 256)
                 (input clk, input we, input [31:0] addr, input [31:0] wd, output [31:0] rd);
    reg [31:0] mem [0:WORDS-1];
    integer i;
    initial for (i = 0; i < WORDS; i = i + 1) mem[i] = 32'd0;
    always @(posedge clk) if (we) mem[addr[31:2] % WORDS] <= wd;
    assign rd = mem[addr[31:2] % WORDS];
endmodule

// ---------------- Control unit ----------------
// JAL/JR/SLL/SRL support is what the project adds to the base CPU:
//   JAL  : PC <- jump target, $ra <- PC+4  (RegDst=2 selects $31, WriteSrc=2 selects PC+4)
//   JR   : PC <- Read data 1 (rs)
//   SLL/SRL : ALU input A <- shamt (Shift=1)
module control(input [5:0] op, input [5:0] funct, input [4:0] rt,
               output reg RegWrite, output reg [1:0] RegDst, output reg ALUSrc,
               output reg MemRead, output reg MemWrite, output reg [1:0] WriteSrc,
               output reg Branch, output reg BranchNE, output reg BranchGEZ,
               output reg Jump, output reg JAL, output reg JR, output reg Shift,
               output reg ZeroExt, output reg [3:0] ALUCtl);
    always @(*) begin
        // defaults
        RegWrite=0; RegDst=2'd0; ALUSrc=0; MemRead=0; MemWrite=0; WriteSrc=2'd0;
        Branch=0; BranchNE=0; BranchGEZ=0; Jump=0; JAL=0; JR=0; Shift=0;
        ZeroExt=0; ALUCtl=4'd2;
        case (op)
            6'h00: begin                         // R-type
                RegWrite = 1; RegDst = 2'd1;
                case (funct)
                    6'h20: ALUCtl = 4'd2;        // add
                    6'h22: ALUCtl = 4'd6;        // sub
                    6'h24: ALUCtl = 4'd0;        // and
                    6'h25: ALUCtl = 4'd1;        // or
                    6'h26: ALUCtl = 4'd3;        // xor
                    6'h27: ALUCtl = 4'd4;        // nor
                    6'h2A: ALUCtl = 4'd7;        // slt
                    6'h00: begin ALUCtl = 4'd5; Shift = 1; end   // sll
                    6'h02: begin ALUCtl = 4'd8; Shift = 1; end   // srl
                    6'h08: begin RegWrite = 0; JR = 1; end       // jr
                    default: RegWrite = 0;
                endcase
            end
            6'h08: begin RegWrite=1; ALUSrc=1; ALUCtl=4'd2; end                 // addi
            6'h0A: begin RegWrite=1; ALUSrc=1; ALUCtl=4'd7; end                 // slti
            6'h0C: begin RegWrite=1; ALUSrc=1; ALUCtl=4'd0; ZeroExt=1; end      // andi
            6'h0D: begin RegWrite=1; ALUSrc=1; ALUCtl=4'd1; ZeroExt=1; end      // ori
            6'h0F: begin RegWrite=1; ALUSrc=1; ALUCtl=4'd9; ZeroExt=1; end      // lui
            6'h23: begin RegWrite=1; ALUSrc=1; MemRead=1; WriteSrc=2'd1; ALUCtl=4'd2; end // lw
            6'h2B: begin ALUSrc=1; MemWrite=1; ALUCtl=4'd2; end                 // sw
            6'h04: Branch = 1;                                                  // beq
            6'h05: BranchNE = 1;                                                // bne
            6'h01: if (rt == 5'd1) BranchGEZ = 1;                               // bgez
            6'h02: Jump = 1;                                                    // j
            6'h03: begin Jump = 1; JAL = 1; RegWrite = 1; RegDst = 2'd2; WriteSrc = 2'd2; end // jal
            default: ;
        endcase
    end
endmodule
