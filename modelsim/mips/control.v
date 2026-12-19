// file: control.v  -- CSE332 Assignment 5
// Main control unit extended with JAL, JR, SLL, SRL.
//
// New control signals (added to the original single-cycle datapath):
//   JAL   : 1 for jal. Write-register mux forces $31 ($ra) and write-data mux
//           selects PC+4 (so $ra <- PC+4); PC takes the jump address (Jump=1).
//   JR    : 1 for jr. Final PC mux selects Read-data-1 (register rs, i.e. $ra
//           in "jr $ra"); RegWrite=0.
//   Shift : 1 for sll/srl/sra (constant shift). ALU input A is taken from
//           the shamt field (Instr[10:6], zero-extended) instead of Read data 1;
//           ALU input B stays Read data 2 (rt), ALUSrc=0.
`timescale 1ns/1ns

module Control_unit(input  [5:0] Opcode,
                    input  [5:0] Func,
                    input        Zero,
                    output reg   MemtoReg,
                    output reg   MemWrite,
                    output reg   ALUSrc,
                    output reg   RegDst,
                    output reg   RegWrite,
                    output reg   Jump,
                    output reg   JR,
                    output reg   JAL,
                    output reg   Shift,
                    output       PCSrc,
                    output reg [3:0] ALUControl);

reg [7:0] temp;
reg Branch, BNE;

always @(*) begin
    // defaults (avoid latches)
    temp       = 8'b00000000;
    ALUControl = 4'b0000;
    JR         = 1'b0;
    JAL        = 1'b0;
    Shift      = 1'b0;

    case (Opcode)
        6'b000000: begin                                // R-type
            temp = 8'b11000000;                         // RegWrite, RegDst
            case (Func)
                6'b100000: ALUControl = 4'b0000;        // ADD
                6'b100001: ALUControl = 4'b0000;        // ADDU
                6'b100010: ALUControl = 4'b0001;        // SUB
                6'b100011: ALUControl = 4'b0001;        // SUBU
                6'b100100: ALUControl = 4'b0010;        // AND
                6'b100101: ALUControl = 4'b0011;        // OR
                6'b100110: ALUControl = 4'b0100;        // XOR
                6'b100111: ALUControl = 4'b1010;        // NOR
                6'b101010: ALUControl = 4'b1000;        // SLT
                6'b101011: ALUControl = 4'b1001;        // SLTU
                6'b000000: begin ALUControl = 4'b0101; Shift = 1'b1; end // SLL  (shamt)
                6'b000010: begin ALUControl = 4'b0110; Shift = 1'b1; end // SRL  (shamt)
                6'b000011: begin ALUControl = 4'b0111; Shift = 1'b1; end // SRA  (shamt)
                6'b000100: ALUControl = 4'b1011;        // SLLV
                6'b000110: ALUControl = 4'b1100;        // SRLV
                6'b000111: ALUControl = 4'b1101;        // SRAV
                6'b001000: begin                        // JR  (jump to register, $ra)
                               temp = 8'b00000000;      // no register write
                               JR   = 1'b1;
                           end
                default:   ALUControl = 4'b0000;
            endcase
        end

        6'b100011: begin temp = 8'b10100100; ALUControl = 4'b0000; end // LW
        6'b101011: begin temp = 8'b00101000; ALUControl = 4'b0000; end // SW
        6'b000100: begin temp = 8'b00010000; ALUControl = 4'b0001; end // BEQ
        6'b000101: begin temp = 8'b00010001; ALUControl = 4'b0001; end // BNE
        6'b001000: begin temp = 8'b10100000; ALUControl = 4'b0000; end // ADDI
        6'b001001: begin temp = 8'b10100000; ALUControl = 4'b0000; end // ADDIU
        6'b001100: begin temp = 8'b10100000; ALUControl = 4'b0010; end // ANDI
        6'b001101: begin temp = 8'b10100000; ALUControl = 4'b0011; end // ORI
        6'b001110: begin temp = 8'b10100000; ALUControl = 4'b0100; end // XORI
        6'b001010: begin temp = 8'b10100000; ALUControl = 4'b1000; end // SLTI
        6'b001011: begin temp = 8'b10100000; ALUControl = 4'b1001; end // SLTIU
        6'b001111: begin temp = 8'b10100000; ALUControl = 4'b1110; end // LUI
        6'b000010: begin temp = 8'b00000010; ALUControl = 4'b0010; end // J
        6'b000011: begin                                // JAL: RegWrite + Jump, $ra <- PC+4
                       temp = 8'b10000010;
                       JAL  = 1'b1;
                   end
        default:   temp = 8'b00000000;                  // NOP / unsupported
    endcase
end

// order: RegWrite, RegDst, ALUSrc, Branch, MemWrite, MemtoReg, Jump, BNE
always @(*) {RegWrite, RegDst, ALUSrc, Branch, MemWrite, MemtoReg, Jump, BNE} = temp;

assign PCSrc = Branch & (Zero ^ BNE);

endmodule
