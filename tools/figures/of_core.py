"""Figures of single topics of the core and the tile: register ports, events, a lock's masters, a loopback, addresses, a copy, routes, host accesses."""

from __future__ import annotations

from collections.abc import Iterator

from figures.svg import Figure
from figures.timing import HIGH, MARGIN, STEP, axis, cycle, memory

ADDRESS, VALUE = "b", "c"  # of a register write, as in the figures of the packets
MEMORIES = (("south", "b"), ("west", "d"), ("north", "c"), ("own", "a"))  # by address bits 17:16, in the colours of the figures about memory


def write_port() -> Figure:
    """Three results on the one port of the r registers in one cycle."""
    slow, middle, fast = cycle("INV_mRx", "d0"), cycle("MUL", "d0"), cycle("MOVA", "dst")
    last = slow + 3
    f, t = axis("The results of inv, mul and mova reach the write port of the r registers in one cycle: only mova, issued last, writes its register", label=130, wide=62, last=last)
    t.numbers(24, last)
    y = 34.0
    for text, result in (("inv r8, r1", slow), ("mul r9, r2, r3", middle), ("mova r10, #5", fast)):
        t.label(y, text)
        at = slow - result + 1
        t.own(at, y, result, {1: ("issue", "none"), result: ("result", "b")})
        if at > 1:
            f.text(t.x(at) - 8, y + 15, f"{at - 1} behind", "t s q", "end")
        y += STEP
    t.band(slow, 30, y - 2)
    f.text(t.x(slow + 1) + 8, 49, "one write port", "t s")
    y += 14
    for register in ("r8", "r9", "r10"):
        t.label(y, register)
        t.cell(1, y, "old value", "h", cycles=slow)
        t.cell(slow + 1, y, *(("new value", "c") if register == "r10" else ("old value", "e")), cycles=last - slow)
        y += STEP
    f.height = y - STEP + HIGH + MARGIN
    return f


def x_port() -> Figure:
    """The lanes and banks of the x write port, for two pairs of registers."""
    wide, side, gap = 78, 30, 32
    f = Figure(2 * (MARGIN + side + 4 * wide) + gap, 0, "Two results on the write port of the x registers: x0 and x3 use different banks and both get the later result; x0 and x2 use the same ones, "
               "and x0 keeps its old value")
    behind = cycle("VLDA_dmx_lda_x_idx_imm", "dst") - cycle("VSRS_2x_mv_x_srs_cm_srsSign0", "dst")
    for case, later in enumerate((3, 2)):
        left = MARGIN + case * (side + 4 * wide + gap)
        x = left + side
        f.text(x, 24, "vlda x0", "w")
        f.text(x + 62, 24, "then", "t")
        f.text(x + 96, 24, f"vsrs x{later}", "w")
        f.text(x + 158, 24, f"{behind} bundles later", "t")
        lanes, banks, registers = 56, 106, 176
        for lane, half in enumerate(("lower", "upper")):
            px = x + 2 * lane * wide
            f.text(px + wide, lanes - 6, f"lane {lane}, 32 bytes", "t s q", "middle")
            f.cell(px, lanes, 2 * wide, HIGH, f"vsrs, {half} half", "b", "s")
            for odd in range(2):
                bx, middle = px + odd * wide, px + (odd + 0.5) * wide
                f.rect(bx, banks, wide, 40, "none")
                f.text(middle, banks + 14, f"{half} {('even', 'odd')[odd]}", "t s", "middle")
                writer = later if later % 2 == odd else 0 if not odd else None
                if writer is None:
                    f.text(middle, banks + 32, "idle", "t s q", "middle")
                else:
                    f.cell(bx + 8, banks + 20, wide - 16, 16, f"to x{writer}", "b" if writer else "a", "s")
                    f.arrow(middle, lanes + HIGH, middle, banks - 1)
                    f.arrow(middle, banks + 40, middle, registers + (0 if writer else STEP) - 1)
                for row, register in enumerate((later, 0)):
                    if register % 2 == odd:
                        right = register == later
                        f.cell(bx, registers + row * STEP, wide, HIGH, f"vsrs {half}" if right or writer == 0 else "old value", "c" if right else "e", "s")
        for row, register in enumerate((later, 0)):
            f.text(left, registers + row * STEP + 15, f"x{register}")
    f.height = 176 + STEP + HIGH + MARGIN
    return f


def event_cycles() -> Figure:
    """Each kind of event in the cycle of its instruction in which it shows."""
    last, before = 8, 3
    f, t = axis("The cycle of an instruction in which each of its events shows, from cycle 1 for a call to cycle 8 for a byte store", label=146, wide=73, last=last)
    t.numbers(24, last)
    stores = [(memory(n, "store") - before, text) for n, text in (("ST_dms_sts_idx_imm", "st, vst"), ("VST_FLUSH_512_2D", "vst.flush"), ("VST_2D_SRS_2x_dm_sts_srs_cm_srsSign0", "vst.srs"),
                                                                 ("VST_PUSH_544_CONV_bfp16ebs16_fp32", "vst.push.conv"), ("ST_s8_idx_imm", "st.s8"))]
    groups: list[list[tuple[str, str, list[tuple[int, str]], bool]]] = [
        [("INSTR_EVENT_0, _1", "none", [(1, "event")], False), ("INSTR_CALL, _RETURN", "none", [(1, "jl, ret")], False), ("INSTR_VECTOR", "none", [(1, "vector")], False)],
        [("INSTR_LOAD", "a", [(2, "loads")], False), ("INSTR_STORE", "b", stores, False)],
        [("INSTR_STREAM_PUT", "f", [(2, "mov ms")], False), ("INSTR_STREAM_GET", "f", [(6, "mov .., ss")], False)],
        [("INSTR_CASCADE_PUT", "g", [(2, "vmov mcd")], False), ("INSTR_CASCADE_GET", "g", [(6, "vmov scd")], False)],
        [("INSTR_LOCK_.._REQ", "d", [(2, "acq, rel")], False), ("LOCK_.., memory module", "d", [(5, "served")], False)],
        [("MEMORY_STALL", "e", [(5, "lda, st")], True), ("LOCK_STALL", "e", [(5, "acq, rel")], True), ("CASCADE_STALL", "e", [(6, "vmov scd")], True)]]
    row, tall, space, y = 20, 30, 3, 32.0
    end = y + sum(sum((tall if name == "INSTR_STORE" else row) + space for name, *_ in rows) + 8 for rows in groups) - 8 - space
    for c in range(1, last + 2):
        f.line(t.x(c), y, t.x(c), end, "k")
    for rows in groups:
        for name, kind, marks, goes_on in rows:
            high = tall if name == "INSTR_STORE" else row
            f.text(MARGIN, y + high / 2 + 3.5, name, "s")
            for c, text in marks:
                f.cell(t.x(c), y, t.wide, high, "" if text == "vst.push.conv" else text, kind, "s")
                if text == "vst.push.conv":  # (too long for one line)
                    f.text(t.x(c + 0.5), y + 12, "vst.push", "s", "middle")
                    f.text(t.x(c + 0.5), y + 24, ".conv", "s", "middle")
                if goes_on:
                    f.arrow(t.x(c + 1), y + high / 2, t.x(c + 1) + 40, y + high / 2, "lq")
            y += high + space
        y += 8
    f.height = end + MARGIN
    return f


def lock_priority() -> Figure:
    """A lock's list of masters, answer by answer."""
    ring = [("south core", "b"), ("own core", "a"), ("north core", "c"), ("east core", "f"), *((n, "g") for n in ("S2MM 0", "S2MM 1", "MM2S 0", "MM2S 1")), ("none seen", "none")]
    left, wide, high = MARGIN + 78, 70, 20
    f = Figure(left + 9 * wide + MARGIN, 0, "The nine places of a lock's priority list after each answer: the last one moves to the front, and after nine answers the list is as at the start")
    f.text(left - 12, 38, "answers so far", "t s q", "end")
    f.text(left, 20, "first", "t s q")
    f.text(left + 9 * wide, 20, "last", "t s q", "end")
    f.arrow(left + 30, 16.5, left + 9 * wide - 28, 16.5, "lq")
    for k in range(9):
        f.text(left + (k + 0.5) * wide, 38, str(k + 1), "s q", "middle")
    y = 44.0
    for answers in range(10):
        f.text(left - 12, y + 14, str(answers), "s", "end")
        for k in range(9):
            name, kind = ring[(k - answers) % 9]
            f.cell(left + k * wide, y, wide, high, name, kind, "s")
        y += high
    f.height = y + MARGIN
    return f


def loopback() -> Figure:
    """The four queues between a stream write and the read of the same core."""
    word, high, gap, y = 21, 26, 24, 40
    double = 2 * word
    middle = 134
    x = MARGIN + 50.0
    f = Figure(2 * (MARGIN + 50) + 3 * gap + 9 * word + 4 * double + middle, 0,
               "A loopback as four queues: 3 words in the output port, 2 in the pairing register, 31 double words in the stream switch, 4 words in the input port; a core reset leaves the middle 27 double words")
    f.text(MARGIN, y + 17, "mov ms")
    f.arrow(x - 1, y + high / 2, x + gap - 5, y + high / 2)
    x += gap - 4
    start = x

    def name(x1: float, x2: float, text: str, holds: str) -> None:
        f.text((x1 + x2) / 2, y - 20, text, "t w", "middle")
        f.text((x1 + x2) / 2, y - 7, holds, "t s q", "middle")

    f.cells(x, y, word, high, [""] * 3, "a")
    name(x, x + 3 * word, "output port", "3 words")
    x += 3 * word
    f.arrow(x, y + high / 2, x + gap - 1, y + high / 2)
    x += gap
    f.cells(x, y, word, high, [""] * 2, "a")
    name(x, x + 2 * word, "pairing", "2 words")
    x += 2 * word
    f.arrow(x, y + high / 2, x + gap - 1, y + high / 2)
    x += gap
    switch = x
    f.cells(x, y, double, high, [""] * 2, "a")
    x += 2 * double
    f.rect(x, y, middle, high, "h")
    for at in (x + double, x + middle - double):
        f.line(at, y, at, y + high, "k")
    for k in (-6, 0, 6):
        f.rect(x + middle / 2 + k - 1, y + high / 2 - 1, 2, 2, "mq", line=False)
    stays = x
    x += middle
    f.cells(x, y, double, high, [""] * 2, "a")
    x += 2 * double
    name(switch, x, "stream switch", "31 double words")
    f.arrow(x, y + high / 2, x + gap - 1, y + high / 2)
    x += gap
    f.cells(x, y, word, high, [""] * 4, "a")
    name(x, x + 4 * word, "input port", "4 words")
    x += 4 * word
    f.arrow(x, y + high / 2, x + gap - 5, y + high / 2)
    f.text(x + gap, y + 17, "mov .., ss")
    f.width = x + gap + 73 + MARGIN
    for x1, x2, text in ((start, stays - 4, "emptied by a core reset"), (stays, stays + middle, "27 double words stay"), (stays + middle + 4, x, "emptied by a core reset")):
        f.span(x1, x2, y + high + 28, text, "t s q")
    f.height = y + high + 32 + MARGIN
    return f


def address_bits() -> Figure:
    """Three addresses of loads or stores bit by bit: which memory, which byte, which event."""
    left, cell, high = MARGIN + 66, 20, 20
    right = left + 20 * cell
    f = Figure(right + 236 + MARGIN, 0, "Address bits 19:18 decide on the event, bits 17:16 choose the data memory and bits 15:0 the byte: 0x00000 is byte 0 of the south memory with event 60, 0x5A010 byte 0xA010 of the west memory without an event, "
               "0xB0020 byte 0x0020 of the own memory with event 60")
    f.span(left, left + 2 * cell - 3, 26, "event", "t s q")
    f.span(left + 2 * cell, left + 4 * cell, 26, "memory", "t s q")
    f.span(left + 4 * cell + 3, right, 26, "byte", "t s q")
    for b in range(20):
        f.text(left + (19 - b + 0.5) * cell, 41, str(b), "xs q", "middle")
    y = 46.0
    for address in (0x00000, 0x5A010, 0xB0020):
        name, kind = MEMORIES[address >> 16 & 3]
        inside = address >> 18 == 1  # 0x40000..0x7FFFF
        f.text(MARGIN, y + 14, f"0x{address:05X}")
        for b in range(20):
            f.cell(left + (19 - b) * cell, y, cell, high, str(address >> b & 1), ("none" if inside else "e") if b > 17 else kind if b > 15 else "h", "s")
        f.arrow(right + 6, y + high / 2, right + 28, y + high / 2)
        f.cell(right + 32, y, 52, high, name, kind, "s")
        f.text(right + 92, y + 14, f"byte 0x{address & 0xFFFF:04X}", "s")
        f.cell(right + 176, y, 60, high, "no event" if inside else "event 60", "none" if inside else "e", "s")
        y += high + 8
    f.height = y - 8 + MARGIN
    return f


def copy() -> Figure:
    """A core sets up a copy from its data memory to its data memory: the six kinds of register writes, and the way of the data."""
    f = Figure(746, 0, "A copy that a core starts: it writes the stream switch, two descriptors and two task queues; the data goes from data memory through MM2S 0, the stream switch and S2MM 0 back to data memory")
    end = f.width - MARGIN
    f.cell(MARGIN, 14, end - MARGIN, 26, "", "none")
    f.text(f.width / 2, 31, "core", "t w", "middle")
    writes, units, high, low = 70, 134, 76, 236
    columns: dict[str, tuple[float, list[tuple[float, str, str, str, str]]]] = {  # unit: its left edge, (width, step, address, value, what the write sets) from left to right
        "MM2S 0": (MARGIN, [(96, "2", "0x1D000 + 32 n", "words 0 to 5", "descriptor n"), (84, "3", "0x1DE14", "n", "task queue")]),
        "stream switch": (268, [(84, "1", "0x3F104", "0x80000000", "slave DMA_0"), (84, "1", "0x3F004", "0x80000001", "master DMA0")]),
        "S2MM 0": (526, [(96, "2", "0x1D000 + 32 m", "words 0 to 5", "descriptor m"), (84, "3", "0x1DE04", "m", "task queue")])}
    middle = units + high - 18
    for unit, (x, parts) in columns.items():
        between = 26 if unit == "stream switch" else 10
        wide = sum(p[0] for p in parts) + between + 16
        f.rect(x, units, wide, high, "none")
        at = x + 8
        for w, step, address, value, what in parts:
            centre = at + w / 2
            f.arrow(centre, 40, centre, writes - 1)
            f.text(centre + 7, 60, step, "s w")
            f.cell(at, writes, w, 18, address, ADDRESS, "s")
            f.cell(at, writes + 18, w, 18, value, VALUE, "s")
            f.arrow(centre, writes + 36, centre, units + 9)
            f.rect(at, units + 10, w, 22, "paper")
            f.text(centre, units + 24.5, what, "t s", "middle")
            at += w + between
        f.text(x + wide / 2, middle + 4, unit, "t w" if unit == "stream switch" else "w", "middle")
    first, switch, second = columns["MM2S 0"][0], columns["stream switch"][0], columns["S2MM 0"][0]
    f.rect(MARGIN, low, end - MARGIN, 38, "none")
    f.text(f.width / 2, low + 23, "data memory", "t w", "middle")
    for x, name in ((first, "source"), (second, "destination")):
        f.cell(x + 38, low + 8, 130, 22, name, "f", "s")
    f.arrow(first + 103, low + 8, first + 103, units + high + 1)
    f.arrow(second + 103, units + high, second + 103, low + 7)
    a, b = switch + 50, switch + 160
    f.path(f"M{first + 206} {middle}H{a}V{units + 33}", arrow=True)
    f.path(f"M{b} {units + 32}V{middle}H{second - 1}", arrow=True)
    f.arrow(a + 42, units + 21, b - 43, units + 21)
    f.height = low + 38 + MARGIN
    return f


def route() -> Figure:
    """A column from north to south: the way of a request on channel 1 and of its response on channel 2."""
    f = Figure(556, 0, "The route of a control packet from a core through the memtile to the shim's TileControl on channel 1, and of the response back on channel 2; slot 0 of the shim's TileControl slave port leads to the firmware")
    left, wide, down, up, port = 78, 280, 158, 278, 76
    tiles = [("core tile", "row 2", 14, 84), ("memtile", "row 1", 132, 76), ("shim", "row 0", 242, 112)]
    for name, row, y, high in tiles:
        f.rect(left, y, wide, high, "none")
        f.text(left - 12, y + high / 2, name, "t w", "end")
        f.text(left - 12, y + high / 2 + 14, row, "t s q", "end")

    def at(x: float, y: float, text: str, kind: str) -> None:
        f.cell(x - port / 2, y, port, 20, text, kind, "s")

    core, memtile, shim = (t[2] for t in tiles)
    f.rect(down - port / 2, core + 8, up - down + port, 22, "paper")
    f.text((down + up) / 2, core + 23, "core", "t w", "middle")
    for x, kind, n in ((down, "a", 1), (up, "c", 2)):
        for y, text in ((core + 64, f"South {n}"), (memtile, f"North {n}"), (memtile + 56, f"South {n}"), (shim, f"North {n}")):
            at(x, y, text, kind)
        stops = [(core + 30, core + 64), (core + 84, memtile), (memtile + 20, memtile + 56), (memtile + 76, shim), (shim + 20, shim + 62)]
        for y1, y2 in stops:
            if n == 1:
                f.arrow(x, y1, x, y2 - 1)
            else:
                f.arrow(x, y2, x, y1 + 1)
    control = shim + 62
    f.rect(down - port / 2, control, up - down + port, 36, "paper")
    f.text((down + up) / 2, control + 22, "TileControl", "", "middle")
    f.text(down - 8, (core + 84 + memtile) / 2 + 3, "request", "t s", "end")
    f.text(up + 8, (core + 84 + memtile) / 2 + 3, "response", "t s")
    f.text(up + 8, shim + 45, "slot 1", "t s")
    f.arrow(up + port / 2, control + 18, 466, control + 18)
    f.text(up + port / 2 + 4, control + 13, "slot 0", "t s")
    f.rect(467, control + 2, 75, 32, "d")
    f.text(504.5, control + 22, "firmware", "t", "middle")
    f.text(412, control + 32, "task-complete tokens", "t s", "middle")
    f.height = shim + 112 + MARGIN
    return f


def host_access() -> Figure:
    """The two ways of a host's read to the array, and where its bus error ends."""
    f = Figure(746, 0, "A bad read of the host: from columns 0 to 3 the bus error goes back to the firmware's thread that made the read, where it costs the dispatch or halts the firmware; columns 4 to 7 answer 0")
    rows = (("transaction", "context's thread", "dispatch lost"), ("driver's register read", "management thread", "firmware halts"))
    top, step, cell = 48, 78, 25
    grid = 746 - MARGIN - 8 * cell
    f.text(MARGIN + 66, 24, "host", "t w", "middle")
    f.text(256, 24, "NPU's processor", "t w", "middle")
    f.text(grid + 4 * cell, 24, "array", "t w", "middle")
    f.rect(174, 34, 164, 2 * step + 6, "none")
    for k, (request, thread, result) in enumerate(rows):
        y = top + k * step
        f.rect(MARGIN, y + 8, 132, 34, "none")
        f.text(MARGIN + 66, y + 29, request, "t", "middle")
        f.arrow(MARGIN + 132, y + 25, 185, y + 25)
        f.rect(186, y, 140, 58, "paper")
        f.text(256, y + 18, thread, "t", "middle")
        f.cell(196, y + 28, 120, 22, "", "e")
        f.text(256, y + 43, result, "t", "middle")
        f.arrow(326, y + 14, grid - 1, y + 14)
        f.text((326 + grid) / 2, y + 9, "bad read", "t s", "middle")
        f.arrow(grid, y + 39, 317, y + 39)
        f.text((326 + grid) / 2, y + 34, "bus error", "t s", "middle")
    for row in range(6):
        for column in range(8):
            f.rect(grid + column * cell, 40 + row * 24, cell, 24, "e" if column < 4 else "h")
    for column in range(8):
        f.text(grid + (column + 0.5) * cell, 197, str(column), "s q", "middle")
    f.text(grid - 8, 197, "column", "t s q", "end")
    f.span(grid + 1, grid + 4 * cell - 3, 220, "bus error", "t s")
    f.span(grid + 4 * cell + 3, grid + 8 * cell - 1, 220, "reads 0", "t s")
    f.height = 224 + MARGIN
    return f


def all_figures() -> Iterator[tuple[str, Figure]]:
    yield "hazards-write-port", write_port()
    yield "hazards-vector-port", x_port()
    yield "events-cycles", event_cycles()
    yield "locks-priority", lock_priority()
    yield "streams-loopback", loopback()
    yield "faults-address-bits", address_bits()
    yield "dma-copy", copy()
    yield "control-packets-route", route()
    yield "host-access-read", host_access()
