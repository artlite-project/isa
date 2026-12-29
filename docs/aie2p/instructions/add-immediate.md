---
title: Scalar add of an immediate
mnemonics: [add]
defs: [ADD_add_r_ri]
summary: Adds a 7-bit signed constant to a 32-bit register and writes the carry to srCarry.
group: Scalar arithmetic
control: {}
status: {srCarry: "the carry out of bit 31 of s0 + the sign-extended immediate; written every time, not sticky"}
api: ["+", "-"]
see_also: [add-sub]
---
## Description

`add d0, s0, #imm` adds a constant from -64 to 63 to a general register. The sum wraps. There is no `sub` with an
immediate: subtracting `k` is adding `-k`.

## Operation

    t = s0 + (imm mod 2**32)          # both unsigned: imm = -1 adds 0xFFFFFFFF
    d0 = t mod 2**32
    srCarry = bit 32 of t

## Corner cases

With a negative immediate `srCarry` is still the carry of an addition, the opposite of the borrow that a `sub` of the same
constant writes: `add r0, r1, #-1` sets it for every `r1` but 0, a `sub` of a register that holds 1 sets it only for
`r1` = 0. An immediate of 0 clears it.

## Timing

`s0` is read in cycle 1, and the new `srCarry` is ready for an `adc` or `sbc` in the next bundle. A `mov` to `srCarry` in the same bundle is lost:
the flag that the `add` writes stays.

## Notes

A wide subtraction of a small constant `k` > 0 is an addition of `-k`: `add lo, lo, #-k`, then `adc hi, hi, r` with `r` all
ones (the upper word of `-k`), not `sbc`. Peano emits this instruction for `x - k` too.

`add.nc` is another instruction, in the mv slot: it adds a constant without writing `srCarry`.

## Encoding, operands, conflicts

<!-- table: reference -->

![The bits of each form](../figures/encoding/add-immediate.svg)

### `add`

Slot `alu`.

| assembly | definition | encoding |
|---|---|---|
| `add $d0, $s0, #$imm` | `ADD_add_r_ri` | `s0[4:0] d0[4:0] imm[6:0] 110` |

| operand |  | registers or values | cycle |
|---|---|---|---|
| `d0` | written | `r0`-`r31` | 1 |
| `s0` | read | `r0`-`r31` | 1 |
| `imm` | read | -64 to 63 | - |
| `srCarry` | written | always | 1 |

### Conflicts

None: no port and no unit is shared with another instruction.

<!-- end table -->
