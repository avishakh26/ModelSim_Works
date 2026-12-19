# test1.s - initial assembly test: ALU/logic, shifts, branch+loop, procedure call (jal/jr)
# Expected register results are checked by the testbench.
main:
    li   $s0, 10            # s0 = 10
    li   $s1, 3             # s1 = 3
    add  $t0, $s0, $s1      # t0 = 13
    sub  $t1, $s0, $s1      # t1 = 7
    and  $t2, $s0, $s1      # t2 = 2
    or   $t3, $s0, $s1      # t3 = 11
    xor  $t4, $s0, $s1      # t4 = 9
    nor  $t5, $s0, $s1      # t5 = 0xFFFFFFF4
    slt  $t6, $s1, $s0      # t6 = 1  (3 < 10)
    sll  $t7, $s0, 2        # t7 = 40
    srl  $t8, $t7, 3        # t8 = 5
    lui  $t9, 0x1234        # t9 = 0x12340000
    ori  $t9, $t9, 0x5678   # t9 = 0x12345678

    # loop: s2 = 1 + 2 + ... + 10 = 55
    li   $s2, 0
    li   $a2, 1
loop:
    add  $s2, $s2, $a2
    addi $a2, $a2, 1
    slti $at, $a2, 11
    bne  $at, $zero, loop

    # condition: if (s0 == 10) s3 = 1 else s3 = 2
    li   $s3, 2
    li   $at, 10
    bne  $s0, $at, skip
    li   $s3, 1
skip:
    # bgez not taken for -5 -> falls through, s4 = 7
    li   $s4, 0
    li   $at, -5
    bgez $at, skip2         # not taken (-5 < 0)
    li   $s4, 7
skip2:
    # procedure call: s5 = square(7) = 49
    li   $a0, 7
    jal  square
    move $s5, $v0
    # nested call: s6 = square(s5 ... ) via sumsq(3,4) = 25
    li   $a0, 3
    li   $a1, 4
    jal  sumsq
    move $s6, $v0

    # store a few results to data memory
    sw   $s2, 0($zero)      # mem[0]  = 55
    sw   $s5, 4($zero)      # mem[4]  = 49
    sw   $s6, 8($zero)      # mem[8]  = 25
    sw   $t9, 12($zero)     # mem[12] = 0x12345678
    lw   $s7, 12($zero)     # s7 = 0x12345678 (load check)
end:
    j    end

square:                     # v0 = a0 * a0 (repeated addition)
    li   $v0, 0
    move $a3, $a0
sqloop:
    beq  $a3, $zero, sqdone
    add  $v0, $v0, $a0
    addi $a3, $a3, -1
    j    sqloop
sqdone:
    jr   $ra

sumsq:                      # v0 = a0^2 + a1^2   (nested jal, saves $ra on stack)
    addi $sp, $sp, -8
    sw   $ra, 0($sp)
    sw   $a1, 4($sp)
    jal  square             # a0 already set
    lw   $a0, 4($sp)        # a0 = a1
    sw   $v0, 4($sp)        # keep first square
    jal  square
    lw   $a2, 4($sp)
    add  $v0, $v0, $a2
    lw   $ra, 0($sp)
    addi $sp, $sp, 8
    jr   $ra
