// cpu_tb.v - testbench. Select the program with:  vsim -gPROG=... or +define
// Runs for N cycles, then dumps registers and data memory to the transcript and to dump_<name>.txt
`timescale 1ns/1ps
module cpu_tb;
    parameter PROG  = "test1.hex";
    parameter DUMP  = "dump_test1.txt";
    parameter CYCLES = 3000;
    reg clk = 0, reset = 1;
    integer i, fd, errors = 0;

    mips_cpu #(.PROGRAM(PROG)) dut(.clk(clk), .reset(reset));
    always #5 clk = ~clk;                       // 100 MHz

    task check_reg(input [4:0] n, input [31:0] exp);
        begin
            if (dut.RF.r[n] !== exp) begin
                errors = errors + 1;
                $display("FAIL  reg[%0d] = %h, expected %h", n, dut.RF.r[n], exp);
            end else $display("PASS  reg[%0d] = %h", n, exp);
        end
    endtask
    task check_mem(input [31:0] byte_addr, input [31:0] exp);
        begin
            if (dut.DMEM.mem[byte_addr>>2] !== exp) begin
                errors = errors + 1;
                $display("FAIL  mem[0x%h] = %0d, expected %0d", byte_addr, dut.DMEM.mem[byte_addr>>2], exp);
            end else $display("PASS  mem[0x%h] = %0d", byte_addr, exp);
        end
    endtask

    initial begin
        #12 reset = 0;
        repeat (CYCLES) @(posedge clk);
        #1;
        // ---------- dump ----------
        fd = $fopen(DUMP, "w");
        $display("\n===== REGISTER FILE =====");
        $fdisplay(fd, "===== REGISTER FILE =====");
        for (i = 0; i < 32; i = i + 1) begin
            $display("$%0d\t= 0x%h (%0d)", i, dut.RF.r[i], $signed(dut.RF.r[i]));
            $fdisplay(fd, "$%0d\t= 0x%h (%0d)", i, dut.RF.r[i], $signed(dut.RF.r[i]));
        end
        $display("\n===== DATA MEMORY (non-zero words) =====");
        $fdisplay(fd, "\n===== DATA MEMORY (non-zero words) =====");
        for (i = 0; i < 256; i = i + 1)
            if (dut.DMEM.mem[i] !== 32'd0) begin
                $display("mem[0x%h] = 0x%h (%0d)", i*4, dut.DMEM.mem[i], $signed(dut.DMEM.mem[i]));
                $fdisplay(fd, "mem[0x%h] = 0x%h (%0d)", i*4, dut.DMEM.mem[i], $signed(dut.DMEM.mem[i]));
            end
        $display("\n===== INSTRUCTION MEMORY (first 64 words) =====");
        $fdisplay(fd, "\n===== INSTRUCTION MEMORY =====");
        for (i = 0; i < 64; i = i + 1) begin
            $display("imem[0x%h] = %h", i*4, dut.IMEM.mem[i]);
            $fdisplay(fd, "imem[0x%h] = %h", i*4, dut.IMEM.mem[i]);
        end

        // ---------- self checks ----------
        $display("\n===== SELF CHECK (%0s) =====", PROG);
        if (PROG == "test1.hex") begin
            check_reg(8,  32'd13);  check_reg(9,  32'd7);   check_reg(10, 32'd2);
            check_reg(11, 32'd11);  check_reg(12, 32'd9);   check_reg(13, 32'hFFFFFFF4);
            check_reg(14, 32'd1);   check_reg(15, 32'd40);  check_reg(24, 32'd5);
            check_reg(25, 32'h12345678);
            check_reg(18, 32'd55);  check_reg(19, 32'd1);   check_reg(20, 32'd7);
            check_reg(21, 32'd49);  check_reg(22, 32'd25);  check_reg(23, 32'h12345678);
            check_mem(0, 32'd55);   check_mem(4, 32'd49);   check_mem(8, 32'd25);
            check_mem(12, 32'h12345678);
        end else begin
            check_mem(32'h40, 32'd89);   // MAX
            check_mem(32'h44, 32'd3);    // MIN
            check_mem(32'h48, 32'd41);   // MEAN
            check_mem(32'h4C, 32'd410);  // SUM
        end
        if (errors == 0) $display("\n*** ALL TESTS PASSED ***");
        else             $display("\n*** %0d TEST(S) FAILED ***", errors);
        $fclose(fd);
        $stop;
    end
endmodule
