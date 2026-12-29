"""Figures about the tile around the core: control packets, the address map, host memory, trace, stream switch, DMA descriptors."""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass

from common import load

from figures.svg import Figure

LEFT = 14
# The words of a packet have one colour in every figure here.
STREAM, CONTROL, DATA = "a", "b", "c"


@dataclass
class Bits:
    """A field of a word. A text that does not fit goes below the cell, at a tick: `side` is where it runs to from there."""

    low: int
    width: int
    text: str
    kind: str = "none"
    side: str = "middle"


def word(f: Figure, x: float, y: float, fields: list[Bits], *, cell: float, high: float = 20, rest: str = "0", bits: int = 32, dash: bool = False) -> None:
    """A word bit by bit, the highest bit at the left. Bits of no field show `rest`."""
    taken = {b for v in fields for b in range(v.low, v.low + v.width)}
    for b in range(bits):
        if b not in taken:
            f.cell(x + (bits - 1 - b) * cell, y, cell, high, rest, "none", "s")
    for v in fields:
        px, w = x + (bits - v.low - v.width) * cell, v.width * cell
        if dash:
            f.rect(px, y, w, high, v.kind, line=False, opacity=0.35)
            f.path(f"M{px} {y}h{w}v{high}h{-w}z", "lq dash")
            f.text(px + w / 2, y + high / 2 + 4.2, v.text, "", "middle")
        elif len(v.text) * 7.3 <= w - 4 or len(v.text) * 6.1 <= w - 1:
            f.cell(px, y, w, high, v.text, v.kind, "" if len(v.text) * 7.3 <= w - 4 else "s")
        else:
            f.rect(px, y, w, high, v.kind)
            at = {"start": px + 7, "middle": px + w / 2, "end": px + w - 7}[v.side]
            f.line(px + w / 2, y + high, px + w / 2, y + high + 4)
            f.text(at, y + high + 13, v.text, "s", v.side)


def ruler(f: Figure, x: float, y: float, cell: float, bits: int = 32) -> None:
    for b in range(bits):
        f.text(x + (bits - 1 - b) * cell + cell / 2, y, str(b), "xs q", "middle")


def dashed(f: Figure, x: float, y: float, w: float, h: float, text: str, kind: str) -> None:
    """A cell that is there only sometimes."""
    f.rect(x, y, w, h, kind, line=False, opacity=0.35)
    f.path(f"M{x} {y}h{w}v{h}h{-w}z", "lq dash")
    f.text(x + w / 2, y + h / 2 + 3.5, text, "s", "middle")


# --- control packets ---------------------------------------------------------------------------------------------------------

def control_packet() -> Figure:
    """The words of a request and of its response, bit by bit; what the response takes over from the request has its own colours."""
    x, cell = 108, 19.5
    f = Figure(x + 32 * cell + LEFT, 0, "The bits of a control packet and of the response to it")
    kind, ident = "d", "e"
    y = 14.0
    f.text(LEFT, y + 10, "request", "t w")
    ruler(f, x, y + 10, cell)
    y += 16
    f.text(LEFT, y + 14, "stream header", "t")
    word(f, x, y, [Bits(31, 1, "odd parity", "h", "start"), Bits(21, 7, "sender's column", STREAM), Bits(16, 5, "sender's row", STREAM),
                   Bits(12, 3, "type", kind), Bits(0, 5, "stream id", STREAM)], cell=cell)
    y += 38
    f.text(LEFT, y + 14, "control header", "t")
    word(f, x, y, [Bits(31, 1, "odd parity", "h", "start"), Bits(24, 5, "response id", ident), Bits(22, 2, "operation", CONTROL, "end"),
                   Bits(20, 2, "words - 1", CONTROL, "start"),
                   Bits(0, 20, "address", CONTROL)], cell=cell)
    y += 38
    f.text(LEFT, y + 14, "data of a write", "t")
    word(f, x, y, [Bits(0, 32, "data word 0", DATA)], cell=cell)
    y += 24
    word(f, x, y, [Bits(0, 32, "up to data word 3", DATA)], cell=cell, dash=True)
    y += 40
    f.text(LEFT, y + 10, "response", "t w")
    ruler(f, x, y + 10, cell)
    y += 16
    f.text(LEFT, y + 14, "stream header", "t")
    word(f, x, y, [Bits(31, 1, "odd parity", "h", "start"), Bits(21, 7, "tile's column", STREAM), Bits(16, 5, "tile's row", STREAM),
                   Bits(12, 3, "type or 7", kind), Bits(0, 5, "response id", ident)], cell=cell)
    y += 38
    f.text(LEFT, y + 14, "data of a read", "t")
    word(f, x, y, [Bits(0, 32, "data word 0", DATA)], cell=cell)
    y += 24
    word(f, x, y, [Bits(0, 32, "up to data word 3", DATA)], cell=cell, dash=True)
    f.height = y + 20 + LEFT
    return f


def control_packet_operations() -> Figure:
    """Per operation: the words that go to the port, those that come back, and where TLAST is."""
    wide, head, small, high, x, back = 90, 98, 36, 20, 92, 496
    f = Figure(back + wide + 4 * small + LEFT, 0, "The words of the request and of the response for each operation of a control packet")
    f.text(LEFT, 22, "operation", "t s q")
    for px, name in ((x, "request"), (back, "response")):
        f.text(px, 22, name, "t s q")
        f.text(px + wide + (head if px == x else 0), 22, "1 to 4 data words", "t s q")
    f.rect(438, 13, 4, 11, "m", line=False)
    f.text(447, 22, "TLAST", "s")

    def packet(px: float, y: float, headers: list[tuple[str, str, int]], data: bool) -> None:
        for text, kind, w in headers:
            f.cell(px, y, w, high, text, kind, "s")
            px += w
        if data:
            for k in range(4):
                if k == 0:
                    f.cell(px, y, small, high, "data", DATA, "s")
                else:
                    dashed(f, px, y, small, high, "data", DATA)
                px += small
        f.rect(px - 2, y - 3, 4, high + 6, "m", line=False)
    y = 34.0
    for op, name, data, header, answer in ((0, "write", True, False, False), (1, "read", False, True, True), (2, "write", True, True, False),
                                           (3, "read", False, True, True), (3, "nothing", True, False, False)):
        f.text(LEFT, y + 14, str(op), "w")
        f.text(LEFT + 18, y + 14, name, "t")
        packet(x, y, [("stream header", STREAM, wide), ("control header", CONTROL, head)], data)
        if header:
            f.arrow(x + wide + head + 4 * small + 14, y + high / 2, back - 10, y + high / 2)
            if not data:
                f.line(x + wide + head + 8, y + high / 2, x + wide + head + 4 * small + 14, y + high / 2, "l")
            packet(back, y, [("stream header", STREAM, wide)], answer)
        else:
            f.text(back, y + 14, "none", "t q")
        y += 32
    f.height = y - 12 + LEFT
    return f


# --- the ways into a tile ----------------------------------------------------------------------------------------------------

def tile_ways() -> Figure:
    """The areas of a core tile's map, and what reaches them; blue is what the core's processor bus reaches."""
    areas = [("0x00000", "data memory", False), ("0x10000", "memory module, DMA, lock values", True), ("0x20000", "program memory", False),
             ("0x24000", "program memory error injection", False),
             ("0x30000", "the core's register file", False), ("0x31500", "core module, stream switch", True), ("0x40000", "LOCK_REQUEST", False),
             ("0x60000", "clock, reset, isolation", True)]
    x, w, high, top, right = 246, 262, 26, 44, 564
    end = top + len(areas) * high
    f = Figure(746, end + 34, "The three ways into a core tile and the areas of its address map that each reaches")
    f.path(f"M{LEFT} 14H640V{end + 20}H{LEFT}z", "lq")
    f.text(LEFT + 10, 32, "core tile", "t w")
    f.text(x, 32, "offset", "t s q")
    for k, (offset, name, bus) in enumerate(areas):
        y = top + k * high
        f.rect(x, y, w, high, "a" if bus else "none")
        f.text(x + 8, y + 17, offset, "s q" if not bus else "s")
        f.text(x + 62, y + 17, name, "t" if name != "LOCK_REQUEST" else "")
        if bus:
            f.arrow(214, y + high / 2, x - 1, y + high / 2)
    reached = [top + k * high + high / 2 for k, a in enumerate(areas) if a[2]]
    f.line(214, reached[0], 214, reached[-1], "l")
    middle = (reached[0] + reached[-1]) / 2
    f.rect(LEFT + 10, middle - 30, 72, 60, "a")
    f.text(LEFT + 46, middle + 4, "core", "t w", "middle")
    f.line(LEFT + 82, middle, 214, middle, "l")
    f.text(155, middle - 22, "processor bus", "t", "middle")
    f.text(155, middle - 8, "0x80000 + offset", "s", "middle")
    f.text(155, middle + 16, "lda.tm, st.tm", "s", "middle")
    # the whole map
    f.path(f"M{x + w + 6} {top + 1}h8V{end - 1}h-8", "l")
    port, host = top + 56, end - 40
    f.rect(right - 22, port - 22, 84, 44, "paper")
    f.text(right + 20, port - 3, "control port", "t s", "middle")
    f.text(right + 20, port + 11, "TileControl", "s", "middle")
    f.arrow(right - 22, port, x + w + 16, port)
    f.arrow(732, port, right + 63, port)
    f.text(690, port - 20, "control", "t", "middle")
    f.text(690, port - 7, "packets", "t", "middle")
    f.rect(656, host - 22, 76, 44, "paper")
    f.text(694, host - 3, "firmware", "t", "middle")
    f.text(694, host + 12, "for the host", "t s", "middle")
    f.arrow(656, host, x + w + 16, host)
    return f


# --- the host's memory from a core -------------------------------------------------------------------------------------------

CORE, WIRE, PASS, SHIM, HOST = LEFT, 94, 326, 380, 660  # the left edges of the columns


def column(f: Figure, y: float, end: float) -> None:
    """The core, the memtile and the shim of one column and the host's memory, from left to right."""
    for x, w, name in ((CORE, 66, "core"), (PASS, 44, "memtile"), (SHIM, 254, "shim"), (HOST, 78, "host memory")):
        f.rect(x, y, w, end - y)
        f.text(x + w / 2, y - 6, name, "t w", "middle")


def label(f: Figure, y: float, step: str) -> None:
    f.text(WIRE, y - 16, step[0], "s w")
    f.text(WIRE + 12, y - 16, step[1:].strip(), "t s")


def wire(f: Figure, y: float, step: str, words: list[tuple[str, str, float]], to: float) -> None:
    """A packet on its way from the core to the shim."""
    label(f, y, step)
    x = float(WIRE)
    for text, kind, w in words:
        f.cell(x, y - 10, w, 20, text, kind, "s")
        x += w
    f.line(CORE + 66, y, WIRE, y, "l")
    f.arrow(x, y, to - 1, y)


def unit(f: Figure, x: float, y: float, w: float, text: str, *, h: float = 28, below: str = "") -> None:
    f.rect(x, y - h / 2, w, h, "paper")
    f.text(x + w / 2, y + (3.5 if not below else -3), text, "s", "middle")
    if below:
        f.text(x + w / 2, y + 11, below, "s", "middle")


def host_read() -> Figure:
    f = Figure(HOST + 78 + LEFT, 214, "A core reads the host's memory: two control packets to the shim, and the data comes back")
    column(f, 34, 200)
    a, b, c = 74, 122, 170
    wire(f, a, "1  address of the data", [("header", STREAM, 58), ("0x1D004 + 32 n", CONTROL, 94), ("address", DATA, 62)], SHIM + 10)
    wire(f, b, "2  start", [("header", STREAM, 58), ("0x1D214", CONTROL, 94), ("n", DATA, 62)], SHIM + 10)
    unit(f, SHIM + 10, (a + b) / 2, 84, "TileControl", h=b - a + 28)
    f.arrow(SHIM + 94, a, SHIM + 125, a)
    f.arrow(SHIM + 94, b, SHIM + 125, b)
    unit(f, SHIM + 126, a, 116, "descriptor n")
    unit(f, SHIM + 126, b, 116, "queue of MM2S 0")
    unit(f, SHIM + 126, c, 116, "MM2S 0")
    f.arrow(SHIM + 184, b + 14, SHIM + 184, c - 15)
    f.arrow(HOST, c, SHIM + 243, c)
    f.line(SHIM + 126, c, WIRE + 214, c, "l")
    label(f, c, "3  data")
    for k in range(4):
        f.cell(WIRE + k * 53.5, c - 10, 53.5, 20, "data", DATA, "s")
    f.arrow(WIRE, c, CORE + 67, c)
    return f


def host_write() -> Figure:
    f = Figure(HOST + 78 + LEFT, 214, "A core writes the host's memory: two control packets and a data packet, split by their stream id in the shim")
    column(f, 34, 200)
    a, b, c = 74, 122, 170
    wire(f, a, "1  address of the data", [("id 0", STREAM, 58), ("0x1D004 + 32 n", CONTROL, 94), ("address", DATA, 62)], SHIM + 10)
    wire(f, b, "2  start", [("id 0", STREAM, 58), ("0x1D20C", CONTROL, 94), ("n", DATA, 62)], SHIM + 10)
    unit(f, SHIM + 10, (a + b) / 2, 84, "TileControl", h=b - a + 28)
    f.arrow(SHIM + 94, a, SHIM + 125, a)
    f.arrow(SHIM + 94, b, SHIM + 125, b)
    unit(f, SHIM + 126, a, 116, "descriptor n")
    unit(f, SHIM + 126, b, 116, "queue of S2MM 1")
    unit(f, SHIM + 126, c, 116, "S2MM 1")
    f.arrow(SHIM + 184, b + 14, SHIM + 184, c - 15)
    wire(f, c, "3  data", [("id 1", STREAM, 58), *[("data", DATA, 39)] * 4], SHIM + 10)
    unit(f, SHIM + 10, c, 84, "South 3")
    f.arrow(SHIM + 94, c, SHIM + 125, c)
    f.arrow(SHIM + 242, c, HOST - 1, c)
    return f


def host_fence() -> Figure:
    """Time runs down, half a pixel per cycle: the lock is there only after the write is visible."""
    core, lock, dma, host = 138, 300, 446, 600
    f = Figure(host + 40 + LEFT, 424, "A fence: the core reads the host's memory only after the lock that the write releases")
    end = 410
    for x, name in ((core, "core"), (lock, "shim lock"), (dma, "shim DMA"), (host, "host memory")):
        f.text(x, 24, name, "t w", "middle")
    sent, tried, written, released, got, asked, back = 56, 80, 124, 142, 170, 212, 386
    f.arrow(core + 9, sent, dma - 9, sent)
    f.text(core + 18, sent - 6, "write, last word", "t s")
    f.arrow(core + 9, asked, dma - 9, asked)
    f.text(core + 18, asked - 6, "read", "t s")
    f.arrow(dma - 9, back, core + 9, back)
    f.text(core + 18, back - 6, "data", "t s")
    for x in (core, dma):
        f.rect(x - 8, 34, 16, end - 34, "none")
    for x, w, parts in ((lock, 34, ((34, released, "0", "h"), (released, got + 8, "1", "e"), (got + 8, end, "0", "h"))),
                        (host, 80, ((34, written, "old", "h"), (written, end, "new", DATA)))):
        for y1, y2, text, kind in parts:
            f.rect(x - w / 2, y1, w, y2 - y1, kind)
            f.text(x, (y1 + y2) / 2 + 4, text, "", "middle")
    for y, answer in ((tried, "refused"), (got, "taken")):
        f.arrow(core + 9, y, lock - 18, y)
        f.arrow(lock - 17, y + 16, core + 9, y + 16)
        f.text(core + 18, y - 5, "try", "t s")
        f.text(core + 18, y + 11.5, answer, "t s")
    f.arrow(dma + 8, written, host - 41, written)
    f.arrow(dma - 8, released, lock + 18, released)
    f.text((dma + lock) / 2 + 4, released - 6, "release", "t s", "middle")
    f.arrow(dma + 8, asked + 70, host - 41, asked + 70)
    f.arrow(host - 40, back - 46, dma + 9, back - 46)
    for y1, y2, cycles in ((sent, got + 16, "233 to 292"), (got + 16, back, "about 400")):
        f.path(f"M{core - 24} {y1}h8M{core - 24} {y2}h8M{core - 20} {y1}V{y2}", "lq")
        f.text(core - 30, (y1 + y2) / 2 - 2, cycles, "t s", "end")
        f.text(core - 30, (y1 + y2) / 2 + 11, "cycles", "t s", "end")
    return f


# --- trace -------------------------------------------------------------------------------------------------------------------

FIELD = re.compile(r"([01x])|\{(\w+(?:[ /-]\w+)*):(\d+)\}")


def frame(f: Figure, x: float, y: float, text: str, colour: dict[str, str], *, cell: float, high: float = 18) -> float:
    """"0{e:3}{d:4}": bits and fields from the top bit on. Returns the x behind it."""
    for m in FIELD.finditer(text):
        if m[1]:
            f.cell(x, y, cell, high, m[1], "none", "s")
            x += cell
        else:
            f.cell(x, y, int(m[3]) * cell, high, m[2], colour.get(m[2], "none"), "s")
            x += int(m[3]) * cell
    return x


def frames(title: str, rows: list[tuple[str | tuple[str, ...], str]], colour: dict[str, str]) -> Figure:
    cell, step = 17.5, 23
    f = Figure(LEFT * 2 + 32 * cell + 152, 0, title)
    # The length of a frame, not places in a word: most frames can start anywhere.
    for bits in (0, 4, 8, 16, 24, 32):
        x = LEFT + bits * cell
        f.text(x, 22, f"{bits} bits" if bits == 32 else str(bits), "s q", "middle" if bits else "start")
        f.line(x, 26, x, 31)
    y = 33.0
    for code, name in rows:
        for part in (code,) if isinstance(code, str) else code:
            x = frame(f, LEFT, y, part, colour, cell=cell)
            y += step
        f.text(x + 8, y - step + 13, name, "t s")
    f.height = y - step + 18 + LEFT
    return f


def event_time_frames() -> Figure:
    """The frames with their lengths to scale."""
    rows = [(("11110x00{timer:24}", "{timer:32}"), "start"), ("0{e:3}{d:4}", "event e, distance d"), ("100{e:3}{d:10}", "event e, distance d"),
            ("101{e:3}{d:18}", "event e, distance d"),
            ("1100{m:8}{d:4}", "events m, distance d"), ("110100{m:8}{d:10}", "events m, distance d"),
            ("110101{m:8}{d:18}", "events m, distance d"),
            ("1110{n:4}", "the last frame again, n times"), ("110110{n:10}", "the last frame again, n times"), ("110111{x:26}", "stop"), ("11111110", "filler")]
    return frames("The frames of an event-time trace, bit by bit", rows, {"timer": "e", "e": "a", "d": "c", "m": "b", "n": "d"})


def event_time_example() -> Figure:
    """Sixteen cycles with three events, and the frames that say so."""
    cell, x, n = 38, 78, 16
    f = Figure(x + n * cell + LEFT, 0, "Events on a time axis and the event-time frames that record them")
    active = {2: (1,), 5: (0, 2), 6: (1,), 7: (1,), 8: (1,), 9: (1,), 13: (2,)}
    for c in range(n):
        f.text(x + c * cell + cell / 2, 22, "T" if c == 0 else f"T+{c}", "s q", "middle")
    y = 28.0
    for e in range(3):
        f.text(LEFT, y + 14, f"event {e}", "t")
        for c in range(n):
            f.rect(x + c * cell, y, cell, 18, ("b" if len(active[c]) > 1 else "a") if e in active.get(c, ()) else "none")
        y += 21
    y += 14
    for c1, c2, d in ((0, 2, 2), (3, 5, 2), (10, 13, 3)):
        f.span(x + c1 * cell, x + c2 * cell, y, f"d = {d}")
    below = y + 46
    bit, at = 11, float(LEFT)
    items = [(0, ""), (2, "0{001:3}{0010:4}"), (5, "1100{00000101:8}{0010:4}"), (6, "0{001:3}{0000:4}"), (8, "1110{0011:4}"), (13, "0{010:3}{0011:4}")]
    gap = (f.width - 2 * LEFT - (6 * 8 + 8) * bit) / 5
    for c, code in items:
        w = 16 * bit if code.startswith("1100") else 8 * bit
        if c == 0:
            f.cell(at, below, w, 18, "start, T", "e", "s")
        else:
            px = at
            for m in re.finditer(r"([01])|\{([01]+):\d+\}", code):
                if m[1]:
                    f.cell(px, below, bit, 18, m[1], "none", "s")
                    px += bit
                else:
                    kind = "d" if code.startswith("1110") else "c" if len(m[2]) == 4 else "b" if len(m[2]) == 8 else "a"
                    f.cell(px, below, len(m[2]) * bit, 18, m[2], kind, "s")
                    px += len(m[2]) * bit
        top = x + c * cell + cell / 2
        f.path(f"M{top} {y + 6}V{y + 14}L{at + w / 2} {below - 14}V{below - 2}", "lq", arrow=True)
        at += w + gap
    f.height = below + 18 + LEFT
    return f


def execution_frames() -> Figure:
    rows = [("11110010{program counter:24}", "start"), ("000{t:1}", "a conditional jump, t = 1: taken"), ("10{target:14}", "a jump to a register, a return"),
            ("01{value:30}", "lc set from a register"),
            ("1110{n:4}", "the last word again, n times"), ("110110{n:10}", "the last word again, n times"), ("11011100{program counter:24}", "stop"),
            ("0010", "filler inside a word"),
            ("11111110", "filler"), ("11111111", "set up again while a trace ran")]
    return frames("The frames of an execution trace, bit by bit", rows, {"program counter": "e", "t": "a", "target": "b", "value": "c", "n": "d"})


def execution_example() -> Figure:
    """Two words of a trace, the ones of the page's text, cut into their frames."""
    x, cell, high = 98, 19.5, 20
    f = Figure(x + 32 * cell + LEFT, 0, "Two words of an execution trace, cut into their frames")
    ruler(f, x, 22, cell)
    y = 28.0
    for code, parts in (("0x11108120", [("000{1:1}", "taken")] * 3 + [("000{0:1}", "not taken"), ("10{0x0120:14}", "jump to 0x120")]),
                        ("0xE3FEFEFE", [("1110{3:4}", "the word above, 3 more times")] + [("11111110", "filler")] * 3)):
        f.text(LEFT, y + 14, code)
        at = float(x)
        for bits, name in parts:
            end = frame(f, at, y, bits, {"0": "a", "1": "a", "0x0120": "b", "3": "d"}, cell=cell, high=high)
            f.rect(at, y, end - at, high, "o", line=False)
            f.text((at + end) / 2, y + high + 14, name, "t s", "middle")
            at = end
        y += 50
    f.height = y - 50 + high + 18 + LEFT
    return f


# --- the stream switch -------------------------------------------------------------------------------------------------------

def stream_switch() -> Figure:
    """The ports of a core tile's switch by what is at their other end, with the number that a master's register names a slave by."""
    ports: dict[str, dict[str, list[tuple[str, int]]]] = {"MASTER": {}, "SLAVE": {}}
    for r in load("tile_registers"):
        if r["module"] == "CORE_MODULE" and (m := re.fullmatch(r"STREAM_SWITCH_(MASTER|SLAVE)_CONFIG_([A-Z_]+?)_?(\d*)", r["name"])):
            ports[m[1]].setdefault(m[2], []).append((m[3], (int(r["offset"], 16) & 0xFF) // 4))
    rows = [("NORTH", "north", "a"), ("WEST", "west", "a"), ("SOUTH", "south", "a"), ("EAST", "east", "a"), ("AIE_CORE", "core", "c"), ("DMA", "DMA", "d"),
            ("TILE_CTRL", "control port", "b"),
            ("FIFO", "FIFO", "h"), ("AIE_TRACE", "core trace", "e"), ("MEM_TRACE", "memory trace", "e")]
    assert {k for v in ports.values() for k in v} == {r[0] for r in rows}
    cell, high, step, name_w = 34, 18, 36, 92
    box = LEFT + name_w + 6 * cell + 34
    out = box + 70 + 34
    f = Figure(out + 6 * cell + name_w + LEFT, 0, "The slave and master ports of a core tile's stream switch")
    f.text(LEFT, 22, "slave ports, register 0x3F100 + 4 i", "t s q")
    f.text(out + 6 * cell + name_w, 22, "master ports, register 0x3F000 + 4 i", "t s q", "end")
    y = 46.0
    f.rect(box, y - 14, 70, len(rows) * step - 2, "none")
    f.text(box + 35, y + len(rows) * step / 2 - 22, "stream", "t w", "middle")
    f.text(box + 35, y + len(rows) * step / 2 - 7, "switch", "t w", "middle")
    for key, name, kind in rows:
        for side in ("SLAVE", "MASTER"):
            here = ports[side].get(key, [])
            if not here:
                continue
            x = box - 34 - len(here) * cell if side == "SLAVE" else out
            for k, (number, index) in enumerate(here):
                f.text(x + k * cell + cell / 2, y - 4, f"{index}", "s q", "middle")
                f.cell(x + k * cell, y, cell, high, number or "", kind)
            if key == rows[0][0]:
                f.text(x + cell / 2 - 13, y - 4, "i =", "s q", "end")
            if side == "SLAVE":
                f.text(x - 8, y + 13, name, "t", "end")
                f.arrow(box - 34, y + high / 2, box - 2, y + high / 2)
            else:
                f.text(x + len(here) * cell + 8, y + 13, name, "t")
                f.arrow(box + 70, y + high / 2, out - 2, y + high / 2)
        y += step
    f.height = y - step + high + LEFT + 4
    return f


# --- buffer descriptors ------------------------------------------------------------------------------------------------------

GROUPS = [("BASE_ADDRESS", "c"), ("BUFFER_LENGTH", "c"), ("PACKET", "a"), ("OUT_OF_ORDER", "a"), ("D0", "b"), ("D1", "f"), ("D2", "g"), ("ITERATION", "d"),
          ("LOCK", "e"), ("NEXT", "h"), ("VALID", "h")]
SHORT = {"BASE_ADDRESS": "address", "BASE_ADDRESS_LOW": "address 31:2", "BASE_ADDRESS_HIGH": "address 47:32", "BUFFER_LENGTH": "length",
         "ENABLE_COMPRESSION": "compress", "ENABLE_PACKET": "packet",
         "OUT_OF_ORDER_BD_ID": "out-of-order id", "PACKET_ID": "stream id", "PACKET_TYPE": "type", "D0_STEPSIZE": "step 0", "D1_STEPSIZE": "step 1",
         "D2_STEPSIZE": "step 2", "D0_WRAP": "wrap 0",
         "D1_WRAP": "wrap 1", "ITERATION_CURRENT": "iteration current", "ITERATION_WRAP": "iteration wrap", "ITERATION_STEPSIZE": "iteration step",
         "TLAST_SUPPRESS": "no TLAST", "NEXT_BD": "next", "USE_NEXT_BD": "use next",
         "VALID_BD": "valid", "LOCK_REL_VALUE": "release by", "LOCK_REL_ID": "lock", "LOCK_ACQ_ENABLE": "acquire", "LOCK_ACQ_VALUE": "acquire by",
         "LOCK_ACQ_ID": "lock", "SECURE_ACCESS": "secure",
         "BURST_LENGTH": "burst", "SMID": "SMID", "AXCACHE": "AxCACHE", "AXQOS": "AxQoS"}
SIDE = {"ENABLE_COMPRESSION": "end", "ENABLE_PACKET": "start", "TLAST_SUPPRESS": "end", "USE_NEXT_BD": "end", "VALID_BD": "start", "BURST_LENGTH": "start",
        "SECURE_ACCESS": "start"}


def descriptor(module: str, title: str) -> Figure:
    cell, x = 19.5, 82
    f = Figure(x + 32 * cell + LEFT, 0, title)
    f.text(LEFT, 20, "offset", "t s q")
    ruler(f, x, 20, cell)
    y = 26.0
    for r in load("tile_registers"):
        if r["module"] == module and re.fullmatch(r"DMA_BD0_\d", r["name"]):
            fields = [Bits(v["lsb"], v["width"], SHORT[v["name"]], next((k for g, k in GROUPS if g in v["name"]), "none"),
                           SIDE.get(v["name"], "middle")) for v in r["fields"]]
            f.text(LEFT, y + 14, f"+0x{int(r['offset'], 16) & 0x1F:02X}", "s")
            word(f, x, y, fields, cell=cell, rest="")
            y += 36 if any(len(v.text) * 6.1 > v.width * cell - 1 for v in fields) else 26
    f.height = y - 6 + LEFT
    return f


def all_figures() -> Iterator[tuple[str, Figure]]:
    yield "control-packet", control_packet()
    yield "control-packet-operations", control_packet_operations()
    yield "tile-ways", tile_ways()
    yield "host-memory-read", host_read()
    yield "host-memory-write", host_write()
    yield "host-memory-fence", host_fence()
    yield "trace-event-time-frames", event_time_frames()
    yield "trace-event-time-example", event_time_example()
    yield "trace-execution-frames", execution_frames()
    yield "trace-execution-example", execution_example()
    yield "stream-switch", stream_switch()
    yield "descriptor-core-tile", descriptor("MEMORY_MODULE", "The words of a buffer descriptor of a core tile's DMA")
    yield "descriptor-shim", descriptor("NOC_MODULE", "The words of a buffer descriptor of the shim's DMA")
