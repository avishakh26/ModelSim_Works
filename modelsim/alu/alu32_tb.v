`timescale 1ns/1ps
module alu32_tb;
  reg  [31:0] A, B;
  reg  [3:0]  Op;
  wire [31:0] Result;
  wire Cout, Ov, Zero;
  reg  [31:0] expected;
  integer i, errors;
  alu32 dut (A, B, Op, Result, Cout, Ov, Zero);

  // ops: AND 0000, OR 0100, ADD 1000, SUB 1010, NOR 0011, SLT 1110
  function [31:0] model(input [31:0] a, b, input [3:0] op);
    case (op)
      4'b0000: model = a & b;
      4'b0100: model = a | b;
      4'b1000: model = a + b;
      4'b1010: model = a - b;
      4'b0011: model = ~(a | b);
      4'b1110: model = ($signed(a) < $signed(b)) ? 32'd1 : 32'd0;
      default: model = 32'bx;
    endcase
  endfunction

  task check;
    begin
      #10; expected = model(A, B, Op);
      if (Result !== expected) begin
        errors = errors + 1;
        $display("FAIL op=%b A=%h B=%h got=%h exp=%h", Op, A, B, Result, expected);
      end else
        $display("PASS op=%b A=%h B=%h Result=%h Zero=%b Ov=%b", Op, A, B, Result, Zero, Ov);
    end
  endtask

  reg [3:0] ops [0:5];
  initial begin
    errors = 0;
    ops[0]=4'b0000; ops[1]=4'b0100; ops[2]=4'b1000; ops[3]=4'b1010; ops[4]=4'b0011; ops[5]=4'b1110;
    // directed tests (clear waveform)
    A = 32'h0000000F; B = 32'h000000F0; Op = 4'b0000; check; // AND
    Op = 4'b0100; check;                                      // OR
    Op = 4'b0011; check;                                      // NOR
    A = 32'd25; B = 32'd17; Op = 4'b1000; check;              // ADD 42
    Op = 4'b1010; check;                                      // SUB 8
    A = 32'd5;  B = 32'd9;  Op = 4'b1110; check;              // SLT 1
    A = 32'd9;  B = 32'd5;  Op = 4'b1110; check;              // SLT 0
    A = -32'd3; B = 32'd2;  Op = 4'b1110; check;              // SLT signed 1
    A = 32'h7FFFFFFF; B = 32'd1; Op = 4'b1000; check;         // ADD overflow
    A = 32'd7; B = 32'd7; Op = 4'b1010; check;                // SUB -> Zero
    // random tests over the six supported controls
    for (i = 0; i < 200; i = i + 1) begin
      A = $random; B = $random; Op = ops[$urandom % 6]; check;
    end
    $display("DONE: %0d errors", errors);
    $stop;
  end
endmodule
