---
title: Host accesses
summary: "What the host may read and write in a running, hanging or stopped array: what is harmless, what loses a dispatch, what halts the firmware until a reboot, and how to tell."
---

**Most bad accesses of the host do nothing. A bad read in columns 0 to 3 is the exception: it loses the dispatch, or halts the NPU until a reboot.**

The host does not reach a register or a memory of the array by itself. Every such access is made by the NPU's own processor, which runs the firmware. The
host asks for it in three ways:

- operations of a transaction, inside a dispatch: `write32`, `blockwrite`, `maskwrite32`, `maskpoll32` and the address patch,
- the driver's register read and write (`AIE_TILE_READ`, `AIE_TILE_WRITE`; XRT's `read_aie_reg`), which also work while a dispatch runs or hangs,
- the driver's coredump.

![A bad read of the host. A transaction's read is made by the firmware thread of the context, a register read of the driver by the management thread. In columns 0 to 3 the bus error goes back to the thread that made the read: in the first case the dispatch is lost, in the second the firmware halts. Columns 4 to 7 answer 0.](../figures/host-access-read.svg)

An address is made of column, row and offset in the tile: column << 25 | row << 20 | offset. Row 0 is the shim, row 1 the memtile, rows 2 to 5 are
core tiles.

## What a bad access does

Some accesses are answered with a bus error. A write then does nothing. What a read does depends on the column and on the way it was asked for:

| access that gets the bus error | columns 0 to 3 | columns 4 to 7 |
|---|---|---|
| write: `write32`, `blockwrite`, `AIE_TILE_WRITE` | nothing is written | nothing is written |
| read in a transaction: `maskpoll32`, and the read inside `maskwrite32` and the address patch | **the dispatch is lost**; the next one works | returns 0 |
| the driver's register read, `AIE_TILE_READ` | **the firmware halts: only a reboot helps** | returns 0 |

The driver gives a lost dispatch up 4.7 to 6.4 s after its start, and the next dispatch is right. A wrong access of a *core* does none of this
([faults](faults.md)).

The columns are those of the array. With firmware protocol 6.12 and later, `xdna-driver` gives every context all 8 columns.

The rows are measured to a different extent:

- Transactions: in all columns.
- The driver's register read: in columns 0 and 1, where it halts the firmware, and in column 5, where it returns 0. Because the reads of transactions
  change their behaviour between columns 3 and 4, treat all of columns 0 to 3 as dangerous for the driver's read, too.
- The driver's register write: at one address, offset 0x38004 of the core tile in column 1, row 2.

## Which addresses get a bus error

The host sees the same [address map](registers.md) as a control packet.

- A word without a register in a 16-byte line that has one reads 0, with no error.
- A line without any register is answered with a bus error. An example is offset 0x38004 of a core tile: AMD's register
  reference AM029 has `Core_Status` there, but it describes the next generation of the core; here it is at 0x32004.
- So is any address of a tile that does not exist (rows 6 to 31).
- **So is an access of program memory that meets an instruction fetch of its 8 KB bank**, although the address is documented.

A write to a [privileged register](registers.md#privileged-registers) is something else: it is ignored without an error. The shim's `ME_AXIMM_Config`
(0x1E020) ignores writes from transactions and from the driver's register write, as it ignores those of control packets.

A `maskpoll32` that waits for a value other than 0 at an address that reads 0 never ends.

A [control packet](control-packets.md#errors) to such an address does no harm: a read is answered with 0 and packet type 7, and a flag is set in the tile.

## Running and stopped tiles

### Registers

The driver's register read and write reach the registers of a context's tiles while its dispatch runs or hangs. This was tried with registers of the
stream switch and the DMA, and with control and status registers, of shim and core tiles. Such a read costs a running core next to nothing: while the
host polls a register of its tile, 1 or 2 of 100 [`lda.tm`](registers.md#time) of the core wait 1 or 2 cycles.

Some reads change something: a read in the area of [`LOCK_REQUEST`](control-packets.md#locks) performs a lock request. A tool that dumps a whole tile has to
leave that area out.

### Program memory of a core tile

Program memory has two banks of 8 KB, at offsets 0x20000..0x21FFF and 0x22000..0x23FFF. An access of the host that meets an
[instruction fetch](program-memory.md) of its bank gets the bus error, so the two banks of a running core behave differently:

| access | the bank that the core runs from | the other bank |
|---|---|---|
| write | lost | lands |
| read in a transaction or by the driver | bus error: lost dispatch or halted firmware in columns 0 to 3, 0 in columns 4 to 7 | right, in every column tried |
| coredump | zeros | right |

So **a register read of a running core's program memory can halt the firmware**, although every address in it is documented.

All three kinds of write are lost in the running bank, `write32`, `blockwrite` and the masked write, and land in the other one (tried in columns 1 and 5, the masked write in column 5).
In columns 0 to 3 a masked write into the running bank costs the dispatch, because it reads first. An access that is lost in this way sets the events `PM_REG_ACCESS_FAILURE` (55) and `AXI_MM_SLAVE_ERROR` (58) of the core module, if the
firmware survives it.

A core that waits at a lock or is `done` does not fetch, so nothing disturbs an access to its program memory. A [coredump](#the-coredump) has both of its
banks.

### Data memory

Data memory is part of the map, so its addresses get no bus error. Whether accesses of the host compete with a core or the DMA for a
[bank](../core/memory.md#two-levels-of-arbitration) of it, and what that costs, is not measured.

## While a dispatch hangs

A second process can look into a hanging dispatch, and repair it, with the driver's register read and write. There is time for it: the driver gives the
dispatch up 4.7 to 6.4 s after its start, and a read, a write and a read back of a register took 23 ms, with the start of the process.

**A dispatch whose cause of waiting is removed in time ends normally.** For example, a transaction that waits for data of a paused DMA channel of the shim
returns 20 ms after another process has ended the pause, without an error, also 4.5 s after its start. The next dispatch is right too.

Two other causes of a wait can be removed by a register write:

- A request that waits at a [broken lock](faults.md#broken-locks) is served when a 1 is written to the lock's flag bit.
- A core that stands at an `lda.tm` or `st.tm` with the [processor bus off](faults.md#tile-register-accesses) goes on when the host switches the bus on.

A [task-complete token](dma.md#task-queues-and-tokens) that was lost cannot be put back:

- A token that finds no route is dropped. Restoring the route afterwards does not end the hang.
- The control register of S2MM 0 (0x1D200) holds the pause and, in bits 15:8, the id of the token. A write that ends the pause but changes the id does not
  end the hang either. So write back the id that the transaction had set.

## How to tell what happened

A lost dispatch and a halted firmware look different from outside:

| sign | dispatch lost to a bad read | firmware halted by a bad register read |
|---|---|---|
| the call that fails | the command ends in state 8, `TIMEOUT`, with fatal error type 0xC and exception 0xD | the register read fails with "Timer expired" (-62) after 5 s |
| what follows | the next dispatch works | every request fails with "No such device" (-19) |
| kernel log | the driver's report, with `TXN OP ID`, `Fatal error type` and `Fatal error exception type` | then `smu cmd 4 failed, 0xff` (command 4 is `POWER_OFF`) |
| [the firmware's program counter](#the-firmwares-program-counter) | moves on | stands still |

After a halt, do nothing more and [reboot](#after-a-halt-of-the-firmware).

### The firmware's program counter

The host can read the program counter of the firmware's processor at any time, at offset 0x1002C of the NPU's PCI BAR 0. With the firmware
`npu.sbin` 1.1.2.65 it reads 0x148CC while the firmware sleeps and 0xEB47 when a bad register read has halted it. Scratch register 14 (BAR 0 + 0x100A4) then
holds 0xFE00000C. Sampling the program counter does not slow the NPU's work.

### The operation and the address

Three things name the access that got the bus error.

**The driver's report** after a lost dispatch has the index of the transaction operation that failed: `TXN OP ID` in the kernel log, `txn_op_idx` in the
data of the command.

**The firmware's log** has the address, for a lost dispatch and for a halt, if it was switched on beforehand. The driver's debugfs files
`fw_log_level` (write 4, its debug level) and then `fw_log_dump_to_dmesg` (write 1) switch it on and send it to the kernel log. The argument of the line
with type 12 is the address plus a number that says who asked:

| line in the log | asked by | address |
|---|---|---|
| `Type: 12, Arg: 0x72238004` | a transaction: 0x70000000 + address | 0x02238004: column 1, row 2, offset 0x38004 |
| `Type: 12, Arg: 0xd2221000` | the driver's register read: 0xD0000000 + address | 0x02221000: column 1, row 2, offset 0x21000 (program memory) |

The line after it names the firmware's thread: `Index: 15` is the context's thread, `Index: 16` the management thread.

**The tile's event.** Every bad access that the firmware survives sets `AXI_MM_SLAVE_ERROR` in its tile, a write as much as a read. This was checked for
writes in columns 1 and 5 and for reads in column 5.

| tile | event | status bit |
|---|---|---|
| core tile | 58 | 0x34204 bit 26 |
| memtile | 138 | 0x94210 bit 10 |
| shim | 64 | 0x34208 bit 0 |

A bad access of program memory also sets event 55. The control port's handler status (0x3FF30) stays 0.

A bad read in columns 4 to 7 returns 0 to the host without an error. The event then tells an address that nothing answered from a register that holds 0.
[Reading and clearing the flags](faults.md#reading-and-clearing-the-flags) says how to use it.

## The coredump

The coredump that the driver takes at a hang has the whole program memory of a core that waits at a lock or is done. Of a core that still runs it has
only the bank that the core does not fetch from; the other one reads as zeros. This was seen with cores in columns 1, 2, 3 and 5, and also for a
hardware loop of one bundle. So the dump is a safe way to the program of a running core, but it shows only one of the two banks.

A coredump that is asked for earlier, while the context still runs, **stops the context** (fatal error type 0), whether a core fetches or not.

## Why a bad read can halt the firmware

The firmware's processor, an Xtensa core, takes the bus error of a read as an exception (cause 0xD, "load, data error").

- A read in a transaction raises it in the context's firmware thread. The driver's hang detection replaces that thread, and only the dispatch is lost.
- The driver's register read raises it in the firmware's management thread, and the whole firmware halts.

Why the bus error of a read does not reach the firmware from columns 4 to 7 is not known, neither for transactions nor for the driver's read. The shim's
`ME_AXIMM_Config` register, which has bits that block errors, is not the reason: it reads 0 in column 0 and 0xC in all other columns, 1 to 3 included.

## After a halt of the firmware

**Reboot.** Nothing that was tried revives a halted firmware. A driver reload changes nothing, and commands in a wrong order to the SMU take the screen
down. Two other processors of the chip take part in starting the NPU: the SMU (system management unit) switches its power, and the PSP (platform security
processor) loads and starts its firmware.

The halted processor never sleeps (its `PWAITMODE` stays 0). The SMU answers `POWER_OFF` for such an NPU with 0xFF after 0.16 to 0.46 s, and every load
of the driver starts with this command. That the SMU wants a firmware that has suspended before it powers the NPU off is inferred.

| attempt | result |
|---|---|
| load the driver again; wait longer for the firmware (20 s) | `POWER_OFF` fails, and there is no answer |
| `POWER_ON` and a new start of the firmware by the PSP, without `POWER_OFF`, also with another firmware version | the PSP accepts both, but the processor does not start: nothing has reset it |
| the interrupts `PWRMGMT_INTR` and `SEC_INTR`; other arguments of `POWER_OFF`; PCI D3hot | nothing happens |
| the reset bit `LX3_RESET`, at BAR 0 + 0x10D10 for the NPU | the write is ignored |
| suspend, tried twice | neither suspend reached S0i3, the state in which the chip powers down, and nothing was reset |
| function level reset, tried once | the NPU leaves the PCI bus and does not come back |
| reset of the bus of the NPU's PCI bridge, tried only with a stopped SMU | the same as the function level reset |

About these:

- `LX3_RESET` is what AMD's GPU driver uses to reset the SMU's processor, a block of the same family. The driver has the address for generation 14 of
  that block but writes it only for a discrete GPU whose firmware it loads itself; the register header of the APU's generation (14.0.0) does not name
  it. On an APU the PSP holds the reset.
- With a firmware that runs, about 95% of the suspends of the tested machine reach S0i3, so the halted NPU is probably why these two did not.
- AMD knows of the function level reset: Linux switches it off for this device (`quirk_no_flr`, commit 806140e9a332: "triggering an FLR causes the
  device to hang").

AMD's maintainers name no other way in public either: "We can't support FLR on aie2 devices due to hardware issues" (FLR is the function level reset), and
if a new context does not help, "power cycle is required".

The reset of the NPU's processor belongs to the PSP. The PSP's release notes for Phoenix have "Release IPU RSMU Hard Resets before accessing CRU" (RSMU: a
reset and security unit beside each block; CRU: the unit with the firmware flags and the program counter). Probably the PSP's `START` command releases a
reset that only a power-off sets again. This is inferred: it fits a `START` that is accepted on a halted firmware and changes nothing. The next NPU
generation (AIE4) has a working function level reset: there the SMU resets the firmware.

Hibernation was not tried. It powers the chip off as a reboot does but keeps the session.

## Other states that only a reboot ends

Besides a halt by a bad read, these need a reboot:

- the state after [shim buffer descriptors with AxQoS 1 or 15](dma.md#settings-that-need-a-reboot),
- a firmware that refuses to suspend,
- a stopped SMU.

**`POWER_OFF` can stop the SMU of the whole chip.** It was sent once to an NPU that was on without a started firmware, and once to one stuck in a
function level reset. Both times it got no answer, no other SMU command got one afterwards, and the screen went black within seconds. An
ordinary unload of the driver was followed by a stop of the SMU once, too. The SMU does answer `POWER_OFF` for an NPU that is off, for one whose
firmware sleeps and for one whose firmware has halted.

**Never scan the SoC's register bus (SMN)** for the NPU's block: a read of an address that nobody owns can reset the machine (data fabric sync flood).

## Rules for tools and debuggers

1. In columns 0 to 3, read only memory and lines of 16 bytes that hold a register, in a tile that exists. A poll, a masked write and an address patch are
   reads, too.
2. Do not read the program memory of a core that runs with a register read. Take it from the coredump.
3. In columns 4 to 7, do not trust a 0: clear `AXI_MM_SLAVE_ERROR` before the read and look at it afterwards.
4. Check a new transaction for bad reads before it runs. The register map and the rules above are enough to do it in software.
5. Switch the firmware's log on before an experiment that may go wrong.
6. After a halt, reboot.
