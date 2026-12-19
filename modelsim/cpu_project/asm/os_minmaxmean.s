# os_minmaxmean.s - "mini OS": main() calls MAX, MIN and MEAN (which calls DIVIDE).
# No .data segment: the ten integers are loaded with li and stored with sw.
#
# Data memory map (byte addresses)
#   0x00 .. 0x24 : the ten input integers
#   0x40         : MAX result   (expected 89)
#   0x44         : MIN result   (expected 3)
#   0x48         : MEAN result  (expected 41, sum = 410)
#   0x4C         : SUM          (expected 410)
#   stack grows down from 0x200
main:
    li   $sp, 512
    li   $t0, 12
    sw   $t0, 0($zero)
    li   $t0, 45
    sw   $t0, 4($zero)
    li   $t0, 7
    sw   $t0, 8($zero)
    li   $t0, 89
    sw   $t0, 12($zero)
    li   $t0, 23
    sw   $t0, 16($zero)
    li   $t0, 56
    sw   $t0, 20($zero)
    li   $t0, 3
    sw   $t0, 24($zero)
    li   $t0, 78
    sw   $t0, 28($zero)
    li   $t0, 34
    sw   $t0, 32($zero)
    li   $t0, 63
    sw   $t0, 36($zero)

    li   $a0, 0             # a0 = base address of array
    li   $a1, 10            # a1 = n
    jal  max
    sw   $v0, 64($zero)     # MAX -> 0x40

    li   $a0, 0
    li   $a1, 10
    jal  min
    sw   $v0, 68($zero)     # MIN -> 0x44

    li   $a0, 0
    li   $a1, 10
    jal  mean
    sw   $v0, 72($zero)     # MEAN -> 0x48
    sw   $v1, 76($zero)     # SUM  -> 0x4C
halt:
    j    halt

# ---------------- max(a0 = base, a1 = n) -> v0 ----------------
max:
    lw   $v0, 0($a0)
    li   $t0, 1
maxloop:
    beq  $t0, $a1, maxdone
    sll  $t1, $t0, 2
    add  $t1, $t1, $a0
    lw   $t2, 0($t1)
    slt  $t3, $v0, $t2      # v0 < t2 ?
    beq  $t3, $zero, maxskip
    move $v0, $t2
maxskip:
    addi $t0, $t0, 1
    j    maxloop
maxdone:
    jr   $ra

# ---------------- min(a0 = base, a1 = n) -> v0 ----------------
min:
    lw   $v0, 0($a0)
    li   $t0, 1
minloop:
    beq  $t0, $a1, mindone
    sll  $t1, $t0, 2
    add  $t1, $t1, $a0
    lw   $t2, 0($t1)
    slt  $t3, $t2, $v0      # t2 < v0 ?
    beq  $t3, $zero, minskip
    move $v0, $t2
minskip:
    addi $t0, $t0, 1
    j    minloop
mindone:
    jr   $ra

# ---------------- mean(a0 = base, a1 = n) -> v0 = sum / n, v1 = sum ----------------
mean:
    addi $sp, $sp, -4
    sw   $ra, 0($sp)        # nested call -> save return address
    li   $t4, 0             # sum
    li   $t5, 0             # i
meanloop:
    beq  $t5, $a1, meandiv
    sll  $t6, $t5, 2
    add  $t6, $t6, $a0
    lw   $t7, 0($t6)
    add  $t4, $t4, $t7
    addi $t5, $t5, 1
    j    meanloop
meandiv:
    move $s0, $t4           # keep sum
    move $a0, $t4           # dividend = sum, divisor = a1 (= n)
    jal  divide
    move $v1, $s0
    lw   $ra, 0($sp)
    addi $sp, $sp, 4
    jr   $ra

# ---------------- divide(a0 = dividend, a1 = divisor) -> v0 = quotient ----------------
# Course-provided subroutine, with the hard-coded divisor 2 replaced by $a1
# (the mean of ten numbers needs a division by 10).
divide:
    move $t0, $a0           # dividend
    move $t1, $a1           # divisor
    li   $t2, 0             # quotient
dloop:
    sub  $t0, $t0, $t1
    bgez $t0, increment_quotient
    j    end_division
increment_quotient:
    addi $t2, $t2, 1
    j    dloop
end_division:
    move $v0, $t2
    jr   $ra
