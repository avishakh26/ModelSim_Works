# Rebuilds everything: assemble -> compile -> simulate both programs in ModelSim.
# Usage (PowerShell):  .\run_all.ps1
$ms   = "C:\intelFPGA\20.1\modelsim_ase\win32aloem"
$root = $PSScriptRoot
Set-Location "$root\sim"
python "$root\tools\assembler.py" "$root\asm\test1.s" test1
python "$root\tools\assembler.py" "$root\asm\os_minmaxmean.s" os
if (-not (Test-Path work)) { & "$ms\vlib.exe" work | Out-Null }
& "$ms\vlog.exe" "$root\rtl\cpu_parts.v" "$root\rtl\mips_cpu.v" "$root\tb\cpu_tb.v"
foreach ($p in "test1", "os") {
    Write-Host "=== $p ==="
    & "$ms\vsim.exe" -c -voptargs=+acc work.cpu_tb "-gPROG=`"$p.hex`"" "-gDUMP=`"dump_$p.txt`"" -do "run -all; quit -f" |
        Select-String -Pattern "PASS|FAIL|mem\[0x0000004|mem\[0x0000000"
}
