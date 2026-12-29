---
title: Zero-overhead loops
mnemonics: []
defs: []
summary: Hardware loops. The registers lc, ls and le repeat a block of code without any instruction or cycle per pass.
group: Control flow and synchronization
control: {lc: "passes left", ls: "address of the loop's first bundle", le: "address of the loop's last 16-byte window"}
status: {}
api: []
see_also: [j, jl, jnzd]
---
## Description

A zero-overhead loop has no instruction. Three registers describe it: `ls` (start), `le` (end) and `lc` (count). `ls` and `le` hold 20 bits, `lc` 32.
They are written by `movxm`, `add.nc` and the other moves. When the fetch of the program reaches the window at `le` and `lc` is not 1, it counts `lc`
down and continues at `ls` ([control flow](../core/control-flow.md#zero-overhead-loops)).

`le` is the address of the last 16 bytes of the body, not of its last instruction. In the form that compilers emit, the last bundle of the body is a
16-byte bundle at `le`, and every pass runs the bundles from `ls` to the end of it.

## Operation

The fetch unit makes the test. It reads program memory in 16-byte windows ahead of execution. Its address `fc` has 20 bits, and a jump sets it to the
target with all bits.

    after fetching the window at fc & 0x3FF0:
        if fc == le and lc != 1:           # all 20 bits
            lc = (lc - 1) mod 2**32
            fc = ls
        else:
            fc = (fc + 16) mod 2**20

The program counter `pc`, from which `jl` takes the link, works on bundles and has a count of its own, `lci`:

    after the bundle at address pc:
        if it is the fifth delay slot of a taken jump:   pc = target
        elif pc == le and lci != 1:                      pc = ls;  lci = lci - 1
        else:                                            pc = pc + size

A write of `lc` sets `lci` too. Bundles decode across the stream of fetched windows.

No instruction reads `lci` or `fc`. The host reads `Core_LCI` (0x30FC0), `Core_LC` (0x30F60), `Core_LS` (0x30F40), `Core_LE` (0x30F50), `Core_PC`
(0x30F00) and `Core_FC` (0x30F10). In a core that waits at a lock, `pc` is the address of the bundle in issue, and `lci` has already counted the
bundle after it. `lc` has counted up to four windows more, and `fc`, the next window to fetch, is the fifth.

After a core reset `lc` = 0, `ls` = 0 and `le` = 0xFFFFF. This `le` matches no fetch, so no loop is active.

![Three passes of a loop of three 16-byte bundles: what is fetched, the value of lc and what is in issue, cycle by cycle; the fetch turns back to ls four cycles before the issue does](../figures/loop-count.svg)

## Corner cases

* The body runs `lc` times. All 32 bits count and the count is unsigned: 1 runs the body once, 0x10001 runs it 65537 times,
  and 0 steps to 0xFFFFFFFF, which gives 2**32 passes. After the loop ends by itself, `lc` is 1.
* The whole window at `le` belongs to the body. A bundle that starts in it and ends beyond takes its remaining bytes from
  the window of `ls`.
* The low 4 bits of `ls` do not select bytes of program memory (as for a jump target): a pass starts at the first byte of the
  window. They stay in `fc` and enter the program counter. Hand-written assembly marks the first bundle of a loop with `.p2align 4`.
* `le` has to have the low 4 bits of the `fc` that comes to it. With `ls` and all targets multiples of 16, an `le` with any
  low bit set matches no fetch and the loop does not run.
* With more than one bundle in the last window, the program counter goes back to `ls` after the first of them, while the stream of bundles goes on.
  Only the `lr` of a later `jl` shows it.
* A fetch of the window at `le` that comes from outside the loop, by a jump into the body or by straight code, is tested like any pass.
* A jump out of a loop leaves `ls` and `le` as they are, and `lc` counted as the next point says. The delay slots of a jump at the end of the body
  continue at `ls`.
* **After a jump out of a loop, `lc` can be lower than the passes made would give.** The fetch runs on past a taken jump: up to five windows after the
  one that holds the jump are fetched before the target. They follow the loop, from `le` on at `ls`. Every fetch of the window at `le` counts `lc`
  down while it is not 1, although nothing of that window runs. A jump in the first window of a loop of n windows, with its delay slots in that window
  too and `lc` = 10, leaves

  | n | 1 | 2 | 3 | 4 to 6 | 7 and more |
  |---|---|---|---|---|---|
  | `lc` | 4 | 7 | 8 | 9 | 10 |

* An instruction of the body that reads `lc` sees it already counted down for the windows fetched ahead, up to four beyond that of the reading bundle.

## Timing

A loop costs no cycle: a pass takes one cycle per bundle, also when bundles straddle windows.

**A write of `lc`, `ls` or `le` counts only for the windows that are fetched after it**, so it has to stand far enough before the end of the loop. The
fetch is four windows ahead of the window that holds the last byte of the issuing bundle, and the write takes effect after the fetches of the next
bundle's cycle:

    writer's last byte in window W, the next bundle ends in window N (W or W + 1, bundles being at most 16 bytes)
    the first window that is compared with the new value is N + 5

In code of 16-byte bundles the window of `le` therefore has to lie 96 bytes after the writer's window. 80 bytes are enough if the bundle after the
writer ends in the writer's window. Below that distance the loop does not see the write. The same holds for an `lc` that is rewritten inside the loop.

![A write of lc, ls or le in window 0 and the fetches from cycle 3 on that see it: the first one is that of the window 96 bytes behind](../figures/loop-set-up.svg)

A jump empties the fetched windows. A writer in the bundle of the jump or before it counts for the whole target, one in delay slot k for the windows
from target + 16 k on. The program counter sees a write from the third bundle after the writer on.

llvm-aie keeps 7 bundles of 16 bytes between the set-up and the end of the loop, one or two more than the hardware needs
([differences](../differences.md#llvm-aie-where-it-is-stricter-than-the-hardware)).

The shortest body is one 16-byte window.

## Notes

- All instructions that write `lc` (`movxm`, `movx`, `mova`, `mov`, `add.nc`) behave the same.
- Stalls (a bank conflict, a wait of a thousand cycles at a lock) change nothing, because the fetch stands with the core.

