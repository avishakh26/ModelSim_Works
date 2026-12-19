// ============================================================================
// CSE332 Assignment 4 - 32-bit ALU (AND, OR, NOR, ADD, SUB, SLT)
// Model: hierarchical + structural (32 instances of a 1-bit ALU slice),
//        slice built from dataflow (assign) logic and small behavioural muxes.
//
// Control word Op[3:0]:
//   Op[0]   = Ainvert   (1 -> use ~A)
//   Op[1]   = Binvert   (Bnegate, 1 -> use ~B; also the carry-in of bit 0)
//   Op[3:2] = result-mux select: 00 AND, 01 OR, 10 ADD(sum), 11 SLT(Less)
//
//   Operation   Op     How
//   AND         0000   A & B
//   OR          0100   A | B
//   ADD         1000   A + B
//   SUB         1010   A + ~B + 1
//   NOR         0011   ~A & ~B  (= ~(A|B))
//   SLT         1110   A - B, then bit0 = Set = Ov ^ sum[31]
// ============================================================================

// 2-to-1 multiplexer (behavioural)
module mux2x1 (input A, B,        // data inputs
               input Sel,         // select: 0 -> A, 1 -> B
               output reg Q);     // selected output
  always @(*) if (Sel == 1'b0) Q = A; else Q = B;
endmodule

// 4-to-1 multiplexer (behavioural)
module mux4x1 (input A, B, C, D,  // data inputs (select 00,01,10,11)
               input [1:0] Sel,   // select
               output reg Q);     // selected output
  always @(*)
    if (Sel == 2'b00) Q = A;
    else if (Sel == 2'b01) Q = B;
    else if (Sel == 2'b10) Q = C;
    else Q = D;
endmodule

// Enhanced 1-bit ALU slice (full adder + AND/OR + input inverters)
module full_adder_en (input A, B,          // operand bits
                      input Less,          // SLT bit (only used by bit 0)
                      input Ainvert,       // invert A
                      input Binvert,       // invert B
                      input Cin,           // carry in
                      input [1:0] Sel,     // result select = Op[3:2]
                      output Result,       // result bit
                      output Cout);        // carry out
  wire N1, N2, andX, orX, Sum;
  wire ainv = ~A;
  wire binv = ~B;
  mux2x1 m_a (A, ainv, Ainvert, N1);       // A or ~A
  mux2x1 m_b (B, binv, Binvert, N2);       // B or ~B
  assign andX = N1 & N2;                   // dataflow logic
  assign orX  = N1 | N2;
  assign Sum  = N1 ^ N2 ^ Cin;             // full-adder sum
  assign Cout = (N1 & Cin) | (N1 & N2) | (N2 & Cin);  // full-adder carry
  mux4x1 m_r (andX, orX, Sum, Less, Sel, Result);     // choose operation
endmodule

// 32-bit ALU built from 32 slices
module alu32 (input  [31:0] A, B,         // operands
              input  [3:0]  Op,           // control word (see table above)
              output [31:0] Result,       // ALU result
              output Cout,                // carry out of bit 31
              output Ov,                  // signed overflow = C30 ^ C31
              output Zero);               // 1 when Result == 0
  wire [31:0] C;                          // C[i] = carry out of bit i
  wire Set, sum31;

  // bit 0: carry-in = Binvert (+1 for subtraction), Less input = Set
  full_adder_en FA0 (A[0], B[0], Set,  Op[0], Op[1], Op[1],   Op[3:2], Result[0], C[0]);

  // bits 1..30: Less = 0, carry rippled from the previous bit
  genvar i;
  generate
    for (i = 1; i < 31; i = i + 1) begin : g
      full_adder_en FA (A[i], B[i], 1'b0, Op[0], Op[1], C[i-1], Op[3:2], Result[i], C[i]);
    end
  endgenerate

  // bit 31 (most significant)
  full_adder_en FA31 (A[31], B[31], 1'b0, Op[0], Op[1], C[30], Op[3:2], Result[31], C[31]);

  assign Cout  = C[31];
  assign Ov    = C[30] ^ C[31];                          // overflow
  assign sum31 = (A[31]^Op[0]) ^ (B[31]^Op[1]) ^ C[30];  // adder output of MSB
  assign Set   = Ov ^ sum31;                             // less-than for SLT
  assign Zero  = (Result == 32'b0);
endmodule
