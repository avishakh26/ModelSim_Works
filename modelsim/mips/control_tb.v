`timescale 1ns/1ns
module control_tb;
  reg [5:0] Opcode, Func; reg Zero;
  wire MemtoReg, MemWrite, ALUSrc, RegDst, RegWrite, Jump, JR, JAL, Shift, PCSrc;
  wire [3:0] ALUControl;
  Control_unit dut(Opcode, Func, Zero, MemtoReg, MemWrite, ALUSrc, RegDst, RegWrite,
                   Jump, JR, JAL, Shift, PCSrc, ALUControl);
  task show(input [8*5:1] name, input [5:0] op, fn);
    begin Opcode = op; Func = fn; Zero = 0; #10;
      $display("%-5s op=%b fn=%b | RegDst=%b ALUSrc=%b MemToReg=%b RegWrite=%b MemWrite=%b PCSrc=%b ALUctl=%b Jump=%b JR=%b JAL=%b Shift=%b",
        name, op, fn, RegDst, ALUSrc, MemtoReg, RegWrite, MemWrite, PCSrc, ALUControl, Jump, JR, JAL, Shift);
    end
  endtask
  initial begin
    show("ADD",  6'b000000, 6'b100000);
    show("LW",   6'b100011, 6'b000000);
    show("SW",   6'b101011, 6'b000000);
    show("J",    6'b000010, 6'b000000);
    show("JAL",  6'b000011, 6'b000000);
    show("JR",   6'b000000, 6'b001000);
    show("SLL",  6'b000000, 6'b000000);
    show("SRL",  6'b000000, 6'b000010);
    Opcode = 6'b000100; Func = 0; Zero = 1; #10; $display("BEQ taken  PCSrc=%b", PCSrc);
    Opcode = 6'b000101; Zero = 0; #10;           $display("BNE taken  PCSrc=%b", PCSrc);
    $stop;
  end
endmodule
