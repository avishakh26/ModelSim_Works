vsim -voptargs=+acc work.cpu_tb -gPROG="os.hex" -gDUMP="dump_os.txt"
add wave -radix hex sim:/cpu_tb/clk sim:/cpu_tb/dut/pc sim:/cpu_tb/dut/instr sim:/cpu_tb/dut/alu_y sim:/cpu_tb/dut/MemWrite
run 1500 ns
view wave
wave zoom range 0ns 1500ns
