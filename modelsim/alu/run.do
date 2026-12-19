# ModelSim script: vsim -do run.do   (or: do run.do inside ModelSim)
vlib work
vlog alu32.v alu32_tb.v
vsim -voptargs=+acc work.alu32_tb
add wave -radix hex -divider Inputs sim:/alu32_tb/A sim:/alu32_tb/B
add wave -radix binary sim:/alu32_tb/Op
add wave -radix hex -divider Outputs sim:/alu32_tb/Result sim:/alu32_tb/expected
add wave sim:/alu32_tb/Zero sim:/alu32_tb/Ov sim:/alu32_tb/Cout
run -all
wave zoom full
