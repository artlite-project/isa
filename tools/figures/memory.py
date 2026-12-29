"""Figures about memory: banks and their arbiter, FIFOs, address windows, stores that meet, program memory."""

from __future__ import annotations

from collections.abc import Callable, Iterator

from figures.from_data import SLOT_COLOUR
from figures.svg import Figure

LEFT = 14
OWN = 0x70000  # where a core sees the data memory of its own tile

# The groups of a data memory bank's arbiter: colour, and the orders inside the group, state by state.
GROUPS: dict[str, tuple[str, list[list[str]]]] = {
    "core": ("a", [["lda", "ldb", "st"], ["st", "lda", "ldb"], ["ldb", "st", "lda"]]),
    "sides": ("c", [["south", "north"], ["south", "north"], ["north", "south"]]),
    "west": ("d", [["west"]]),
    "dma": ("g", [["MM2S 0", "MM2S 1", "S2MM 0"], ["MM2S 1", "S2MM 0", "MM2S 0"], ["S2MM 0", "MM2S 0", "MM2S 1"]]),
    "axi": ("e", [["S2MM 1", "AXI"], ["AXI", "S2MM 1"], ["AXI", "S2MM 1"], ["S2MM 1", "AXI"]])}
START = {"core": 0, "sides": 2}  # the state in which a new hardware context starts a group; of dma and axi it is not known
PLACES = {0: ["core", "dma", "sides", "west", "axi"], 1: ["dma", "core", "west", "sides", "axi"], 3: ["sides", "west", "core", "dma", "axi"], 4: ["west", "sides", "dma", "core", "axi"]}


def bank(address: int) -> int:
    return 2 * (address >> 14 & 3) + (address >> 5 & 1)


def dots(f: Figure, x: float, y: float) -> None:
    """Rows that are left out."""
    for k in (-5, 0, 5):
        f.rect(x - 1, y + k - 1, 2, 2, "mq", line=False)


# --- banks -----------------------------------------------------------------------------------------------------------------------------------


def banks() -> Iterator[tuple[str, Figure]]:
    """Every 32 bytes of the 64 KB in the column of its bank."""
    wide, high, gap = 82, 22, 16
    f = Figure(2 * LEFT + 8 * wide + 3 * gap, 0, "The addresses that each of the eight banks holds")
    for region in range(4):
        x, start = LEFT + region * (2 * wide + gap), OWN + region * 0x4000
        f.text(x + wide, 22, f"0x{start:05X} .. 0x{start + 0x3FFF:05X}", "s q", "middle")
        for side in range(2):
            f.text(x + (side + 0.5) * wide, 44, f"bank {bank(start + 32 * side)}", "t w", "middle")
        for row, line in enumerate((0, 1, 2, None, 255)):
            y = 52 + row * high
            for side in range(2):
                if line is None:
                    dots(f, x + (side + 0.5) * wide, y + high / 2)
                else:
                    f.cell(x + side * wide, y, wide, high, f"0x{start + 64 * line + 32 * side:05X}", "cd"[side])
    y = 52 + 5 * high + 20
    f.span(LEFT, LEFT + wide, y, "32 bytes", "t s q")
    f.span(LEFT + 2 * wide + gap, LEFT + 4 * wide + gap, y, "64 bytes", "t s q")
    f.height = y + 14
    yield "memory-banks", f


def conflicts() -> Iterator[tuple[str, Figure]]:
    """Accesses of one bundle, each in a row of its own over the eight banks; the fullest column gives the stall cycles."""
    cases: list[list[tuple[str, int, int]]] = [
        [("lda", 32, 0x0000), ("ldb", 32, 0x0020)],
        [("lda", 32, 0x4000), ("ldb", 32, 0x4040)],
        [("lda", 64, 0x0000), ("ldb", 64, 0x8000)],
        [("lda", 64, 0x8000), ("ldb", 64, 0x8040)],
        [("lda", 32, 0xC020), ("ldb", 32, 0xC060), ("st", 4, 0xC0A0)]]
    grid, wide, high = LEFT + 178, 54, 18
    f = Figure(grid + 8 * wide + 100, 0, "Which banks the accesses of one bundle use, and the stall cycles")
    f.text(LEFT, 22, "accesses of one bundle", "t s q")
    for b in range(8):
        f.text(grid + (b + 0.5) * wide, 22, f"bank {b}", "t s q", "middle")
    f.text(grid + 8 * wide + 14, 22, "stall cycles", "t s q")
    y = 32.0
    for case in cases:
        queue = [0] * 8
        for slot, size, address in case:
            f.text(LEFT, y + 13, f"{slot:3} {size:2} bytes at 0x{OWN + address:05X}", "s")
            used = {bank(address + k) for k in range(0, size, 32)}
            for b in range(8):
                f.cell(grid + b * wide, y, wide, high, slot if b in used else "", SLOT_COLOUR[slot] if b in used else "none", "s")
                queue[b] += b in used
            y += high
        f.text(grid + 8 * wide + 14, y - len(case) * high / 2 + 4, str(max(queue) - 1), "w")
        y += 12
    f.height = y + 2
    yield "memory-bank-conflicts", f


def slot_order() -> Iterator[tuple[str, Figure]]:
    """A load of the lda slot and a store of one address in every bundle: the arbiter's state decides who is first."""
    left, wide, high, bundles = LEFT + 118, 50, 24, 6
    f = Figure(left + 2 * bundles * wide + LEFT, 0, "A load in lda and a store in st at one bank, six bundles in a row: the arbiter's states and who is served first")
    f.text(LEFT, 41, "arbiter's state", "t s q")
    f.text(LEFT, 74, "served", "t s q")
    f.text(LEFT, 104, "lda reads", "t s q")
    state = 0
    for b in range(bundles):
        x = left + 2 * b * wide
        f.text(x + wide, 20, f"bundle {b + 1}", "t s q", "middle")
        want, served = ["lda", "st"], []
        for k in range(2):
            f.cell(x + k * wide, 28, wide, 20, str(state), "none")
            who = next(s for s in GROUPS["core"][1][state] if s in want)
            want.remove(who)
            served.append(who)
            f.cell(x + k * wide, 58, wide, high, who, SLOT_COLOUR[who])
            state = (state + 1) % 3
        f.text(x + wide, 104, "old" if served[0] == "lda" else "new", "w", "middle")
        if b:
            f.line(x, 12, x, 110, "lq dash")
    f.height = 122
    yield "memory-bank-order", f


# --- who reaches which memory --------------------------------------------------------------------------------------------------------------------


def tiles(f: Figure, x: float, y: float, names: list[str]) -> dict[str, tuple[float, float]]:
    """The outlines of a tile and its neighbours in the array, north on top. Returns the corner of each."""
    wide, high, gap = 200, 74, 34
    at = {"north": (1, 0), "west": (0, 1), "own": (1, 1), "east": (2, 1), "south": (1, 2)}
    out = {}
    for name in names:
        column, row = at[name]
        px, py = x + column * (wide + gap), y + row * (high + gap)
        f.rect(px, py, wide, high, "paper", round=4)
        f.text(px + 8, py + 14, "own tile" if name == "own" else f"{name} neighbour", "t s q")
        out[name] = px, py
    return out


def reach() -> Iterator[tuple[str, Figure]]:
    """The four data memories of a core."""
    f = Figure(2 * LEFT + 668, 318, "The four data memories that a core reaches, and their addresses")
    colour = {"south": "b", "west": "d", "north": "c", "own": "a"}
    base = {"south": 0x40000, "west": 0x50000, "north": 0x60000, "own": 0x70000}
    at = tiles(f, LEFT, 14, ["north", "west", "own", "east", "south"])
    for name, (x, y) in at.items():
        f.cell(x + 8, y + 22, 86, 44, "", colour.get(name, "none"))
        f.text(x + 51, y + (40 if name in base else 48), "data memory", "t s", "middle")
        if name in base:
            f.text(x + 51, y + 56, f"0x{base[name]:05X}", "", "middle")
        f.cell(x + 126, y + 22, 66, 44, "", "none")
        f.text(x + 159, y + 48, "core", "t s" + (" w" if name == "own" else ""), "middle")
    x, y = at["own"]
    f.arrow(x + 126, y + 44, x + 95, y + 44)
    f.path(f"M{x + 140} {y + 22}V{y - 17}H{x + 110}V{y - 64}H{x + 95}", arrow=True)
    f.path(f"M{x + 140} {y + 66}V{y + 85}H{at['west'][0] + 51}V{y + 67}", arrow=True)
    f.path(f"M{x + 170} {y + 66}V{y + 97}H{x + 110}V{y + 152}H{x + 95}", arrow=True)
    yield "memory-neighbours", f


def users() -> Iterator[tuple[str, Figure]]:
    """Everybody who can use a bank of one data memory, in the colours of the arbiter's groups."""
    wide, high, left = 150, 40, LEFT + 10
    f = Figure(2 * LEFT + 618, 332, "Who uses a tile's data memory, by the groups of the arbiter")

    def user(x: float, y: float, who: str, group: str, part: str = "") -> None:
        f.cell(x, y, wide, high, "", GROUPS[group][0])
        f.text(x + wide / 2, y + 17, who, "t s", "middle")
        f.text(x + wide / 2, y + 32, f"group {group}: {part}" if part else f"group {group}", "t s w", "middle")

    memory, east = left + wide + 50, left + 2 * wide + 104
    f.rect(LEFT, 90, memory + wide + 10 - LEFT, 152, "paper", round=4)
    f.text(LEFT + 10, 82, "own tile", "t s q")
    f.cell(memory, 100, wide, 132, "", "none")
    f.text(memory + wide / 2, 163, "data memory", "t", "middle")
    f.text(memory + wide / 2, 180, "eight banks", "t s q", "middle")
    for k, (who, group) in enumerate((("core", "core"), ("MM2S 0, MM2S 1, S2MM 0", "dma"), ("S2MM 1, control packets", "axi"))):
        y = 100 + k * 46
        user(left, y, who, group)
        f.arrow(left + wide, y + high / 2, memory - 1, y + high / 2)
    for y, who, part in ((14, "north neighbour's core", "south"), (278, "south neighbour's core", "north")):
        user(memory, y, who, "sides", part)
    f.arrow(memory + wide / 2, 54, memory + wide / 2, 99)
    f.arrow(memory + wide / 2, 278, memory + wide / 2, 233)
    user(east + 40, 146, "east neighbour's core", "west")
    f.arrow(east + 40, 166, memory + wide + 1, 166)
    f.width = east + 40 + wide + LEFT
    yield "memory-bank-users", f


def arbiter() -> Iterator[tuple[str, Figure]]:
    """The 20 steps of the upper level, below them the states of each group."""
    left, wide, high = LEFT + 40, 34, 18
    f = Figure(left + 20 * wide + LEFT, 0, "The 20 steps of a bank's arbiter, and the order inside each of its groups")
    f.text(LEFT, 45, "place", "t s q")
    for step in range(20):
        turn, place = divmod(step, 5)
        order = PLACES[place] if place != 2 else ["axi", *PLACES[(0, 1, 3, 4)[turn]][:4]]
        x = left + step * wide
        f.text(x + wide / 2, 45, str(place), "s", "middle")
        for k, group in enumerate(order):
            f.cell(x, 52 + k * high, wide, high, group, GROUPS[group][0], "s")
    for turn in range(4):
        f.span(left + turn * 5 * wide + 3, left + (turn + 1) * 5 * wide - 3, 26, f"turn {turn + 1}", "t s q")
    f.text(LEFT, 64, "first", "t s q")
    f.text(LEFT, 64 + 4 * high, "last", "t s q")
    y = 52 + 5 * high
    x = left + 8.5 * wide
    f.arrow(x, y + 22, x, y + 3)
    f.text(x + 8, y + 18, "a new context starts here", "t s q")
    y += 46
    x = float(left)
    f.text(LEFT, y + 20, "state", "t s q")
    f.text(LEFT, y + 40, "first", "t s q")
    for group, (kind, states) in GROUPS.items():
        wide = 46 if group in ("dma", "axi") else 40
        f.text(x, y + 4, group, "s w")
        for k, order in enumerate(states):
            if len(states) > 1:
                f.text(x + wide / 2, y + 20, str(k), "s", "middle")
            for j, who in enumerate(order):
                f.cell(x, y + 27 + j * high, wide, high, who, kind, "s")
            if START.get(group) == k:
                below = y + 27 + len(order) * high
                f.arrow(x + wide / 2, below + 16, x + wide / 2, below + 3)
                f.text(x + wide / 2 + 7, below + 14, "start", "t s q")
            x += wide
        x += 17
    f.height = y + 27 + 3 * high + 28
    yield "memory-bank-arbiter", f


def addresses() -> Iterator[tuple[str, Figure]]:
    """The core's 20-bit addresses in steps of 64 KB, for the two kinds of access."""
    wide, high = 45, 26
    f = Figure(2 * LEFT + 16 * wide, 0, "What the core's addresses reach, 64 KB by 64 KB")
    for k in range(0, 16, 2):
        f.line(LEFT + k * wide, 12, LEFT + k * wide, 24)
        f.text(LEFT + k * wide + 5, 21, f"0x{k:X}0000", "s q")
    y = 40
    f.text(LEFT, y + 10, "loads and stores", "t w")
    y += 18
    for k in range(16):
        name, kind = (("south", "b"), ("west", "d"), ("north", "c"), ("own", "a"))[k & 3]
        f.cell(LEFT + k * wide, y, wide, high, name, kind, "s", None if 4 <= k < 8 else 0.3)
    f.path(f"M{LEFT + 4 * wide} {y}h{4 * wide}v{high}h{-4 * wide}z", "o")
    f.span(LEFT + 2, LEFT + 4 * wide - 4, y + high + 20, "event 60", "t s q")
    f.span(LEFT + 4 * wide + 4, LEFT + 8 * wide - 4, y + high + 20, "the data memories", "t s q")
    f.span(LEFT + 8 * wide + 4, LEFT + 16 * wide - 2, y + high + 20, "event 60", "t s q")
    y += high + 46
    f.text(LEFT, y + 10, "lda.tm and st.tm", "t w")
    y += 18
    f.cell(LEFT, y, 8 * wide, high, "", "none")
    f.text(LEFT + 4 * wide, y + 17, "bus error", "t s", "middle")
    names = {1: ("memory", "module"), 3: ("core", "module"), 6: ("clock,", "reset")}
    for k in range(8):
        x = LEFT + (8 + k) * wide
        f.cell(x, y, wide, high, "", "f" if k in names else "none")
        if k in names:
            for j, word in enumerate(names[k]):
                f.text(x + wide / 2, y + 11 + 11 * j, word, "t s", "middle")
        else:
            f.text(x + wide / 2, y + 11, "bus", "t s", "middle")
            f.text(x + wide / 2, y + 22, "error", "t s", "middle")
    f.span(LEFT + 8 * wide + 4, LEFT + 16 * wide - 2, y + high + 20, "0x80000 + the register's offset in the tile", "t s q")
    f.height = y + high + 34
    yield "memory-addresses", f


# --- FIFOs ---------------------------------------------------------------------------------------------------------------------------------------

VECTORS = "abc"  # the colours of a stream's vectors, in its order
BYTE = 3  # pixels


def pieces(f: Figure, x: float, y: float, high: float, runs: list[tuple[int, int, str]], total: int) -> None:
    """A bar of `total` bytes; runs: (bytes, the vector that they are of or -1, text)."""
    f.rect(x, y, total * BYTE, high, "none")
    for count, vector, text in runs:
        f.cell(x, y, count * BYTE, high, text, VECTORS[vector] if vector >= 0 else "none", "s")
        x += count * BYTE


def outlined(f: Figure, y: float, text: str) -> None:
    """What becomes of the bytes in the outline of the bar at `y`, in the column of the registers."""
    f.rect(LEFT + 116 + 128 * BYTE + 14, y + 5, 14, 10, "none", line=False)
    f.path(f"M{LEFT + 116 + 128 * BYTE + 14} {y + 5}h14v10h-14z", "o")
    f.text(LEFT + 116 + 128 * BYTE + 36, y + 14, text, "t s")


def load_fifo() -> Iterator[tuple[str, Figure]]:
    """A stream of 64-byte vectors that starts 40 bytes behind a line's start: one fill, two pops."""
    start, base = 40, 0x70000
    room = 64 - start
    left, high, wide = LEFT + 116, 20, 192 * BYTE
    f = Figure(left + wide + LEFT, 0, "A fill and two pops of an unaligned stream: memory, FIFO and result")
    y = 34.0
    for k in range(3):
        f.text(left + k * 64 * BYTE + (5 if k else 0), y - 6, f"0x{base + 64 * k:05X}", "s q")
    f.text(LEFT, y + 14, "memory", "t")
    pieces(f, left, y, high, [(start, -1, ""), (64, 0, "x0"), (64, 1, "x1"), (room, 2, "x2")], 192)
    for k in range(1, 3):
        f.line(left + 64 * k * BYTE, y - 14, left + 64 * k * BYTE, y + high + 4, "lq dash")
    f.arrow(left + start * BYTE, y + high + 18, left + start * BYTE, y + high + 2)
    f.text(left + start * BYTE + 7, y + high + 16, f"p0 = 0x{base + start:05X}", "s")
    y += high + 46

    def fifo(vector: int) -> None:
        f.text(LEFT, y + 14, "lf0")
        pieces(f, left, y, high, [(room, vector, f"x{vector}")], 128)
        f.text(left + 128 * BYTE + 14, y + 14, f"p0 = 0x{base + start + 64 * vector:05X}, r24 = {room}", "s")

    f.text(LEFT, y - 6, "vlda.fill.512", "w")
    f.span(left, left + room * BYTE, y - 6, "")
    f.text(left, y - 13, f"end of line 0x{base:05X}", "s q")
    fifo(0)
    for k in range(2):
        y += high + 34
        f.text(LEFT, y - 6, f"vlda.pop.512 x{k}", "w")
        f.text(LEFT, y + 14, "lf0 and line", "t")
        pieces(f, left, y, high, [(room, k, f"x{k}"), (start, k, f"x{k}"), (room, k + 1, f"x{k + 1}")], room + 64)
        outlined(f, y, f"to x{k}")
        f.span(left + room * BYTE, left + (room + 64) * BYTE, y - 6, f"line 0x{base + 64 * (k + 1):05X}")
        f.path(f"M{left} {y}h{64 * BYTE}v{high}h{-64 * BYTE}z", "o")
        f.elbow(left + (64 + room / 2) * BYTE, y + high + 1, left + room / 2 * BYTE, y + high + 23)
        f.text(left + (64 + room / 2) * BYTE + 8, y + high + 14, "stays", "t s q")
        y += high + 24
        fifo(k + 1)
    f.height = y + high + 14
    yield "fifo-load", f


def store_fifo() -> Iterator[tuple[str, Figure]]:
    """Two pushes and a flush of a stream that starts 40 bytes behind a line's start."""
    start, base = 40, 0x70000
    room = 64 - start
    left, high, wide = LEFT + 116, 20, 192 * BYTE
    f = Figure(left + wide + LEFT, 0, "Two pushes and a flush of an unaligned stream: FIFO and memory")
    y = 34.0

    def registers(pushed: int, position: int) -> None:
        f.text(left + 128 * BYTE + 14, y + 14, f"p2 = 0x{base + start + 64 * pushed:05X}, r26 = {position}", "s")

    for k in range(2):
        f.text(LEFT, y - 6, f"vst.push.512 x{k}", "w")
        f.text(LEFT, y + 14, "sf and data", "t")
        pieces(f, left, y, high, [(start, k - 1, f"x{k - 1}" if k else ""), (room, k, f"x{k}"), (start, k, f"x{k}")], start + 64)
        outlined(f, y, "to memory")
        f.span(left, left + 64 * BYTE, y - 6, f"line 0x{base + 64 * k:05X}")
        f.path(f"M{left + 64 * BYTE} {y}v{high}h{-(64 if k else room) * BYTE}v{-high}z", "o")
        f.elbow(left + (64 + start / 2) * BYTE, y + high + 1, left + start / 2 * BYTE, y + high + 23)
        f.text(left + (64 + start / 2) * BYTE + 8, y + high + 14, "stays", "t s q")
        y += high + 24
        f.text(LEFT, y + 14, "sf")
        pieces(f, left, y, high, [(start, k, f"x{k}")], 128)
        registers(k + 1, -start)
        y += high + 34
    f.text(LEFT, y - 6, "vst.flush.512", "w")
    f.text(LEFT, y + 14, "sf")
    pieces(f, left, y, high, [(start, 1, "x1")], 128)
    f.path(f"M{left} {y}h{start * BYTE}v{high}h{-start * BYTE}z", "o")
    outlined(f, y - 24, "to memory")
    f.span(left, left + 64 * BYTE, y - 6, f"line 0x{base + 128:05X}")
    registers(2, 0)
    y += high + 46
    for k in range(3):
        f.text(left + k * 64 * BYTE + (5 if k else 0), y - 6, f"0x{base + 64 * k:05X}", "s q")
    f.text(LEFT, y + 14, "memory", "t")
    pieces(f, left, y, high, [(start, -1, ""), (64, 0, "x0"), (64, 1, "x1")], 192)
    for k in range(1, 3):
        f.line(left + 64 * k * BYTE, y - 14, left + 64 * k * BYTE, y + high + 4, "lq dash")
    f.height = y + high + 14
    yield "fifo-store", f


def levels() -> Iterator[tuple[str, Figure]]:
    """The bytes in the FIFO after each instruction of a 576-bit stream, for the start addresses with the most and the fewest bytes."""
    def load(start: int) -> list[tuple[str, int]]:
        count = 64 - start
        out = [("fill", count)]
        for name in ("fill", *["pop"] * 8, "fill"):
            count += 64 - (72 if name == "pop" else 0)
            out.append((name, count))
        return out

    def store(start: int) -> list[tuple[str, int]]:
        count, out = start, []
        for name in (*["push"] * 8, "flush", "push"):
            count += -64 + (72 if name == "push" else 0)
            out.append((name, count))
        return out

    for figure, what, steps, starts, title in (("fifo-load-level", "pop.576: bytes in lf0", load, (0, 63), "The bytes in the load FIFO after each fill and pop of 576-bit elements"),
                                               ("fifo-store-level", "push.576: bytes in sf", store, (0, 60), "The bytes in the store FIFO after each push and flush of 576-bit elements")):
        gap, tall, top = 26, 128, 36
        n = len(steps(0))
        wide = 330 / n
        f = Figure(2 * LEFT + 28 + 2 * n * wide + gap, top + tall + 32, title)
        for y in (0, 64, 128):
            f.text(LEFT + 20, top + tall - y + 3.5, str(y), "s q", "end")
        for k, start in enumerate(starts):
            x = LEFT + 28 + k * (n * wide + gap)
            f.text(x, 18, f"{what}, start & 63 = {start}", "s")
            for y in (0, 64, 128):
                f.line(x, top + tall - y, x + n * wide, top + tall - y, "k" if y == 64 else "lq")
            for j, (name, count) in enumerate(steps(start)):
                f.rect(x + j * wide + 3, top + tall - count, wide - 6, count, "a" if name in ("pop", "push") else "b")
                f.text(x + (j + 0.5) * wide, top + tall - count + (11 if count > 14 else -4), str(count), "s", "middle")
                f.text(x + (j + 0.5) * wide, top + tall + 16, name, "s", "middle")
        yield figure, f


# --- stores and program memory --------------------------------------------------------------------------------------------------------------------


def timeline(f: Figure, *, x: float, y: float, cycles: int, wide: float, rows: list[tuple[str, dict[int, tuple[str, str]], str]], high: float = 20) -> float:
    """Rows of cycles: (label, {cycle: (text, colour)}, what comes of it). Returns the y below."""
    for c in range(cycles):
        f.text(x + (c + 0.5) * wide, y + 10, str(c + 1), "s q", "middle")
    y += 16
    for label, cells, result in rows:
        f.text(LEFT, y + high / 2 + 4, label, "s")
        for c in range(1, cycles + 1):
            f.cell(x + (c - 1) * wide, y, wide, high, *cells.get(c, ("", "none")), "s")
        f.text(x + cycles * wide + 12, y + high / 2 + 4, result, "t s" + (" w" if result == "lost" else ""))
        y += high + 5
    return y


def stores_meet() -> Iterator[tuple[str, Figure]]:
    """Four stores of the st slot, issued one after the other, that write in one cycle."""
    x, wide, cycles = LEFT + 100, 58, 9
    f = Figure(x + cycles * wide + 60, 0, "Four stores issued in cycles 1 to 4 that all write in cycle 8")
    f.text(LEFT, 22, "cycle", "t s q")
    writes = {"vst.push.conv": 8, "vst.srs": 7, "vst.push": 6, "vst": 5}
    rows = []
    for k, (name, cycle) in enumerate(writes.items()):
        rows.append((name, {k + 1: ("issue", "h"), k + cycle: ("write", "e" if k < 3 else "c")}, "lost" if k < 3 else "stored"))
    f.height = timeline(f, x=x, y=12, cycles=cycles, wide=wide, rows=rows) + 8
    yield "stores-meet", f


def program_memory() -> Iterator[tuple[str, Figure]]:
    """Code of 2-byte bundles in bank 0, and control packet writes that meet its fetches or do not."""
    x, wide, cycles = LEFT + 146, 40, 13
    f = Figure(x + cycles * wide + 66, 0, "Writes of program memory against the instruction fetch, cycle by cycle")
    f.text(LEFT, 22, "cycle", "t s q")
    rows: list[tuple[str, dict[int, tuple[str, str]], str]] = [("fetch from bank 0", {c: ("fetch", "a") for c in (1, 9)}, "")]
    for label, uses, where in (("4 words to bank 0", (6,), 0), ("4 words to bank 0", (9,), 0), ("1 to 3 words to bank 0", (7, 11), 0), ("1 to 3 words to bank 0", (5, 9), 0),
                               ("4 words to bank 1", (9,), 1)):
        lost = where == 0 and 9 in uses
        rows.append((label, {c: ("write", "e" if lost else "c") for c in uses}, "lost" if lost else "written"))
    f.height = timeline(f, x=x, y=12, cycles=cycles, wide=wide, rows=rows) + 8
    yield "program-memory-writes", f


def all_figures() -> Iterator[tuple[str, Figure]]:
    parts: list[Callable[[], Iterator[tuple[str, Figure]]]] = [
        banks, conflicts, slot_order, reach, users, arbiter, addresses, load_fifo, store_fifo, levels, stores_meet, program_memory]
    for part in parts:
        yield from part()
