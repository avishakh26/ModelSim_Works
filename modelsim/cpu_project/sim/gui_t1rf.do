vsim -voptargs=+acc work.cpu_tb -gPROG="test1.hex" -gDUMP="dump_test1.txt"
run -all
view memory
add mem -a decimal -d hex -wordsperline 8 /cpu_tb/dut/RF/r
