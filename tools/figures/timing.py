"""Figures about time: what happens in which cycle.

One column is a cycle, one row an instruction, a core or a register. The cells of an instruction carry its own cycles, 1 for the issue. The colours mean the
same in all of them: blue reads, orange writes, green is the new value or what is right, red what goes wrong, purple an address, a word on its way or a
lock instruction, grey what stands or holds an old value."""

from __future__ import annotations

from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass

from common import load

from figures.svg import Figure

MARGIN, HIGH, STEP = 14, 22, 28  # pixels: around a figure, a row's cells, from a row to the next


def cycle(name: str, operand: str) -> int:
    """The cycle of an operand, from the data."""
    return next(o["cycle"] for o in load("instructions")[name]["operands"] if o["name"] == operand)


def memory(name: str, kind: str) -> int:
    """The cycle in which an instruction loads or stores, from the data."""
    return load("instructions")[name]["memory"][kind]


@dataclass
class Axis:
    """The columns: cycle `first` starts at `left`."""

    f: Figure
    left: float
    wide: float
    first: int = 1

    def x(self, c: float) -> float:
        return self.left + (c - self.first) * self.wide

    def numbers(self, y: float, last: int) -> None:
        self.f.text(MARGIN, y, "cycle", "t s q")
        for c in range(self.first, last + 1):
            self.f.text(self.x(c + 0.5), y, str(c).replace("-", "\N{MINUS SIGN}"), "s q", "middle")

    def cell(self, c: int, y: float, text: str, kind: str = "none", *, cycles: int = 1, size: str = "s") -> None:
        self.f.cell(self.x(c), y, cycles * self.wide, HIGH, text, kind, size)

    def cells(self, c: int, y: float, texts: Sequence[str], kinds: Mapping[str, str]) -> None:
        for k, t in enumerate(texts):
            if t:
                self.cell(c + k, y, t, kinds.get(t, "none"))

    def own(self, c: int, y: float, last: int, marks: Mapping[int, tuple[str, str]]) -> None:
        """The cycles 1 to `last` of an instruction that is issued in cycle c; `marks` names those that matter: (text, kind)."""
        for k in range(1, last + 1):
            if k in marks:
                self.cell(c + k - 1, y, *marks[k])
            else:
                self.f.cell(self.x(c + k - 1), y, self.wide, HIGH, "", "none")
                self.f.text(self.x(c + k - 0.5), y + HIGH / 2 + 3.5, str(k), "s q", "middle")

    def label(self, y: float, text: str, kind: str = "") -> None:
        self.f.text(MARGIN, y + HIGH / 2 + 4, text, kind)

    def band(self, c: int, top: float, bottom: float) -> None:
        """An outline around a column."""
        self.f.rect(self.x(c) - 1, top, self.wide + 2, bottom - top, "o", line=False, round=3)

    def border(self, c: float, top: float, bottom: float) -> None:
        self.f.line(self.x(c), top, self.x(c), bottom, "lq dash")


def axis(title: str, *, label: float, wide: float, first: int = 1, last: int) -> tuple[Figure, Axis]:
    left = MARGIN + label
    f = Figure(left + (last - first + 1) * wide + MARGIN, 0, title)
    return f, Axis(f, left, wide, first)


def latency() -> Iterator[tuple[str, Figure]]:
    """A result, the register that it lands in, and readers around that moment."""
    read, last = cycle("LDA_dms_lda_idx_imm", "dst"), 10
    f, t = axis(f"A load of r0 lands at the end of its cycle {read}: a reader {read - 1} bundles behind it gets the old value, one {read} bundles behind it the new one",
                label=136, wide=50, last=last)
    f.span(t.x(1), t.x(1 + read), 24, f"latency {read}")
    t.numbers(44, last)
    y = 52.0
    t.label(y, "lda r0, [p0]")
    t.own(1, y, read, {1: ("issue", "none"), memory("LDA_dms_lda_idx_imm", "load"): ("memory", "a"), read: ("result", "b")})
    y += STEP
    t.label(y, "r0")
    t.cell(1, y, "old value", "h", cycles=read)
    t.cell(1 + read, y, "new value", "c", cycles=last - read)
    for k, (behind, value, kind) in enumerate(((read - 1, "old", "h"), (read, "new", "c"))):
        at = y + 38 + k * STEP
        t.label(at, "add r1, r0, r2")
        f.arrow(t.x(behind + 1.5), y + HIGH, t.x(behind + 1.5), at)
        t.cell(1 + behind, at, value, kind)
        f.text(t.x(1 + behind) - 8, at + 15, f"{behind} behind", "t s q", "end")
    f.height = y + 38 + STEP + HIGH + MARGIN
    yield "timing-latency", f


def forwarding() -> Iterator[tuple[str, Figure]]:
    """The bypass network gives the result in the cycle in which it lands."""
    result, acc = cycle("VMUL_vmul_cm_core_X_X", "dst"), cycle("VMAC_vmul_cm_core_X_X", "acc1")
    last = result + 3
    f, t = axis("An accumulator of vmul on the bypass network one cycle before it is in the register: a vmac 2 bundles behind reads it there, a vst has to be 6 bundles behind",
                label=136, wide=50, last=last)
    t.numbers(24, last)
    y = 32.0
    t.label(y, "vmul dm0, ..")
    t.own(1, y, result, {1: ("issue", "none"), result: ("result", "b")})
    net = y + STEP
    t.label(net, "VEC network")
    t.cell(result, net, "new", "c")
    reader = net + 36
    f.arrow(t.x(result + 0.5), net + HIGH, t.x(result + 0.5), reader)
    t.label(reader, "vmac .., dm0, ..")
    behind = result - acc + 1
    t.own(behind, reader, acc, {1: ("issue", "none"), acc: ("new", "c")})
    f.text(t.x(behind) - 8, reader + 15, f"{behind - 1} behind", "t s q", "end")
    y = reader + 38
    t.label(y, "dm0")
    t.cell(1, y, "old value", "h", cycles=result)
    t.cell(1 + result, y, "new value", "c", cycles=last - result)
    for k, (at, value, kind) in enumerate(((result, "old", "h"), (result + 1, "new", "c"))):
        row = y + 36 + k * STEP
        t.label(row, "vst bmll0, [p0]")
        f.arrow(t.x(at + 0.5), y + HIGH, t.x(at + 0.5), row)
        t.cell(at, row, value, kind)
        f.text(t.x(at) - 8, row + 15, f"{at - 1} behind", "t s q", "end")
    f.height = y + 36 + STEP + HIGH + MARGIN
    yield "timing-forwarding", f


READ, ADDRESS, WRITE, LATE = memory("ST_s8_idx_imm", "load"), 8, memory("ST_s8_idx_imm", "store"), 4  # cycles of a part-word store; the late stage of the st slot
PART = {1: ("issue", "none"), READ: ("read", "a"), ADDRESS: ("addr", "d"), WRITE: ("write", "b")}


def part_word_same_word() -> Iterator[tuple[str, Figure]]:
    """The word between the read and the write of a byte store."""
    last, behind = 14, 3
    f, t = axis("A byte store reads the word in cycle 5 and writes it back in cycle 11; the word that an st wrote in between is undone, all but the stored byte gets its old value",
                label=122, wide=42, last=last)
    t.numbers(24, last)
    y = 32.0
    t.label(y, "st.s8 r0, [p0]")
    t.own(1, y, WRITE, {k: v for k, v in PART.items() if k != ADDRESS})
    y += STEP
    t.label(y, "st r1, [p0]")
    store = memory("ST_dms_sts_idx_imm", "store")
    t.own(1 + behind, y, store, {1: ("issue", "none"), store: ("write", "b")})
    f.text(t.x(1 + behind) - 8, y + 15, f"{behind} behind", "t s q", "end")
    y += STEP + 12
    f.text(MARGIN, y + 36, "the word", "t")
    written = behind + store
    thin = 15
    for k in range(4):
        at = y + (3 - k) * thin
        f.text(t.left - 8, at + 11, f"byte {k}", "t s q", "end")
        for start, end, text, kind in ((1, written, "old", "h"), (written + 1, WRITE, "from st", "f"), (WRITE + 1, last, *(("from st.s8", "c") if not k else ("old", "h")))):
            f.cell(t.x(start), at, (end - start + 1) * t.wide, thin, text, kind, "s")
    for c in (written, WRITE):
        top = y - 12 - (STEP if c == WRITE else 0) - (STEP - HIGH)
        f.arrow(t.x(c + 1), top - 2, t.x(c + 1), y)
    f.height = y + 4 * thin + MARGIN
    yield "part-word-store-same-word", f


def part_word_address() -> Iterator[tuple[str, Figure]]:
    """Two byte stores and the register that holds the address of both."""
    last = 15
    f, t = axis("Two byte stores share one address register, written in their cycle 8 and used in cycle 11: 3 cycles apart the first one writes to the second one's address, "
                "4 cycles apart each writes to its own", label=122, wide=40, last=last)
    y = 12.0
    for behind in (3, 4):
        f.text(MARGIN, y + 11, f"{behind} cycles apart", "t s w")
        for c in range(1, last + 1):
            f.text(t.x(c + 0.5), y + 11, str(c), "s q", "middle")
        y += 18
        wrong = behind == 3
        t.label(y, "st.s8 to A")
        t.own(1, y, WRITE, PART | {WRITE: ("to B", "e") if wrong else ("to A", "c")})
        register = y + STEP + 6
        second = register + STEP + 6
        t.label(register, "shared address", "t")
        t.cell(ADDRESS, register, "A", "d", cycles=behind)
        t.cell(ADDRESS + behind, register, "B", "f", cycles=last - ADDRESS - behind + 1)
        f.arrow(t.x(WRITE + 0.5), register, t.x(WRITE + 0.5), y + HIGH)
        f.arrow(t.x(ADDRESS + 0.5), y + HIGH, t.x(ADDRESS + 0.5), register)
        t.label(second, "st.s8 to B")
        t.own(1 + behind, second, WRITE, PART | {ADDRESS: ("addr", "f"), WRITE: ("to B", "c")})
        f.arrow(t.x(ADDRESS + behind + 0.5), second, t.x(ADDRESS + behind + 0.5), register + HIGH)
        f.arrow(t.x(WRITE + behind + 0.5), register + HIGH, t.x(WRITE + behind + 0.5), second)
        y = second + HIGH + 18
    f.height = y - 18 + MARGIN
    yield "part-word-store-address", f


def part_word_conflicts() -> Iterator[tuple[str, Figure]]:
    """The stores of the st slot that meet a byte or halfword store, each at the distances at which it does."""
    last = 12
    f, t = axis("A byte or halfword store passes the late address stage in cycle 8 and writes in cycle 11; the stores of the st slot at the distances at which they meet it in one of the two",
                label=170, wide=42, last=last)
    f.text(t.x(ADDRESS + 0.5), 22, "late address stage", "t s", "middle")
    f.text(t.x(WRITE + 0.5), 22, "write", "t s", "middle")
    t.numbers(42, last)
    y = 50.0
    top = y - 4
    t.label(y, "st.s8, st.s16")
    t.own(1, y, WRITE, {1: ("issue", "none"), READ: ("read", "a"), ADDRESS: ("addr", "d"), WRITE: ("write", "b")})
    y += STEP + 6
    push, srs, conv = (memory(n, "store") for n in ("VST_PUSH_512", "VST_2D_SRS_2x_dm_sts_srs_cm_srsSign0", "VST_FLUSH_512_CONV_2D"))
    for text, late, write in (("st, vst", 0, memory("ST_dms_sts_idx_imm", "store")), ("vst.push, vst.flush", LATE, push), ("vst.srs", LATE, srs), ("vst.push/flush.conv", LATE, conv)):
        for k, behind in enumerate(sorted({WRITE - write, *({ADDRESS - LATE} if late else ())})):
            if not k:
                f.text(MARGIN, y + 15, text)
            t.own(1 + behind, y, write, {late: ("addr", "d"), write: ("write", "b")} if late else {write: ("write", "b")})
            f.text(t.x(1 + behind) - 8, y + 15, f"{behind} behind", "t s q", "end")
            y += STEP
        y += 4
    for c in (ADDRESS, WRITE):
        t.band(c, top, y - 6)
    f.height = y - 6 + MARGIN
    yield "part-word-store-conflicts", f


def windows(t: Axis, y: float, label: str, names: Sequence[str], kinds: Mapping[str, str]) -> None:
    t.label(y, label, "t")
    t.cells(1, y, names, kinds)


def loop_set_up() -> Iterator[tuple[str, Figure]]:
    """The fetch runs four windows ahead, so the last window of a loop has to lie six behind the write."""
    code = ["0", *(f"+{16 * k}" for k in range(1, 7))]
    f, t = axis("A write of lc, ls or le in the 16-byte window 0 counts for the fetches from cycle 3 on; the first window that they compare with le is the one 96 bytes behind",
                label=112, wide=52, last=10)
    issue = [*code, "+64", "+80", "+96"]
    fetch = [*issue[4:], *issue[4:7]]
    fetch = [*fetch, "+64"][:10]
    y = 22.0
    f.text(t.x(3) + 6, y, "fetches that see the write", "t s q")
    f.arrow(t.x(3) + 126, y - 3.5, t.x(3) + 158, y - 3.5, "lq")
    t.numbers(y + 20, 10)
    colours = {"0": "b", "+64": "c", "+96": "d"}
    y += 28
    windows(t, y, "window fetched", fetch, colours)
    t.border(3, 14, y + HIGH + 6)
    y += STEP + 14
    windows(t, y, "bundle in issue", issue, colours)
    f.arrow(t.x(3.5), y - 20, t.x(7.5), y)
    f.arrow(t.x(4.5), y - 20, t.x(8.5), y)
    y += HIGH + 16
    x = t.left
    for kind, text, wide in (("b", "writes lc, ls, le", 104), ("c", "first window, at ls", 114), ("d", "last window, at le", 114)):
        f.rect(x, y - 9, 12, 12, kind)
        f.text(x + 17, y + 1, text, "t s")
        x += wide + 17
    f.text(x, y + 1, "+n", "s")
    f.text(x + 17, y + 1, "bytes behind the writer", "t s")
    f.height = y + 5 + MARGIN
    yield "loop-set-up", f


def loop_count() -> Iterator[tuple[str, Figure]]:
    """Three passes of a loop of three windows: the fetch, the issue and lc."""
    last, body = 13, ["ls", "ls+16", "le"]
    f, t = axis("Three passes of a loop of three 16-byte bundles: the fetch goes back from the last window to the first four cycles before the issue does, and lc is counted down there",
                label=106, wide=48, last=last)
    kinds = {"ls": "c", "le": "d"}
    issue = ["", "", "", *body * 3, "next"]
    fetch = [*issue[4:], "", "", "", ""]
    t.numbers(24, last)
    y = 32.0
    windows(t, y, "window fetched", fetch, kinds)
    y += STEP + 12
    t.label(y, "lc")
    start, count = 1, 3
    for c in range(1, last + 1):
        if fetch[c - 1] == "le" and count > 1:
            t.cell(start, y, str(count), "h", cycles=c - start)
            start, count = c, count - 1
            f.arrow(t.x(c + 0.5), y - STEP + HIGH - 12, t.x(c + 0.5), y)
    t.cell(start, y, str(count), "h", cycles=last + 1 - start)
    y += STEP + 28
    for k in range(3):
        f.span(t.x(4 + 3 * k) + 3, t.x(7 + 3 * k) - 3, y - 9, f"pass {k + 1}", "t s q")
    windows(t, y, "bundle in issue", issue, kinds)
    f.height = y + HIGH + MARGIN
    yield "loop-count", f


def jump() -> Iterator[tuple[str, Figure]]:
    """A jump in cycle 1: what is fetched and what is issued."""
    last = 10
    f, t = axis("A jump in cycle 1: the fetch reads one more window in sequence in cycle 2 and the target's first window in cycle 3; the five delay slots issue in cycles 2 to 6, "
                "the target in cycle 7", label=106, wide=52, last=last)
    kinds = {"j T": "b", "T": "c", "T+16": "c", "T+32": "c", "T+48": "c", "T+64": "c", "T+80": "c", "T+96": "c", "T+112": "c"}
    t.numbers(24, last)
    y = 32.0
    t.label(y, "window fetched", "t")
    t.cells(1, y, ["+64", "+80", *("T" + (f"+{16 * k}" if k else "") for k in range(8))], kinds)
    low = y + STEP + 18
    t.label(low, "bundle in issue", "t")
    t.cells(1, low, ["j T", *(f"+{16 * k}" for k in range(1, 6)), "T", "T+16", "T+32", "T+48"], kinds)
    f.arrow(t.x(2.5), y + HIGH, t.x(6.5), low)
    f.arrow(t.x(3.5), y + HIGH, t.x(7.5), low)
    f.span(t.x(2) + 2, t.x(7) - 2, low + HIGH + 18, "delay slots", "t s q")
    f.height = low + HIGH + 23 + MARGIN
    yield "jump", f


def lock_wait() -> Iterator[tuple[str, Figure]]:
    """An acq that waits, until another core's rel."""
    last, release = 16, 6
    f, t = axis("An acq in cycle 1 that has to wait: three more bundles issue and reach memory, the core stands from cycle 5; a rel of another core in cycle 6 lets the fourth bundle issue "
                "in cycle 12", label=124, wide=37.5, last=last)
    f.span(t.x(release), t.x(release + 6), 24, "6 cycles", "t s q")
    t.numbers(44, last)
    y = 52.0
    t.label(y, "other core", "t")
    t.cell(release, y, "rel", "d")
    lock = y + STEP + 12
    t.label(lock, "lock", "t")
    t.cell(5, lock, "no", "h")
    t.cell(8, lock, "no", "h")
    t.cell(release + 4, lock, "rel", "d")
    t.cell(release + 5, lock, "grant", "c")
    core = lock + STEP + 12
    kinds = {"acq": "d", "+1": "f", "+2": "f", "+3": "f"}
    t.label(core, "waiting core", "t")
    t.cells(1, core, ["acq", "+1", "+2", "+3"], kinds)
    t.cell(5, core, "stands", "h", cycles=7)
    t.cells(12, core, ["+4", "+5", "+6", "+7", "+8"], {"+4": "c"})
    below = core + STEP + 18
    t.label(below, "its memory accesses", "t")
    t.cells(6, below, ["+1", "+2", "+3"], kinds)
    t.cell(16, below, "+4", "c")
    f.arrow(t.x(release + 0.8), y + HIGH, t.x(release + 4.4), lock)
    f.arrow(t.x(release + 5.6), lock + HIGH, t.x(12.4), core)
    f.arrow(t.x(2.5), core + HIGH, t.x(6.3), below)
    f.arrow(t.x(4.5), core + HIGH, t.x(8.3), below)
    f.arrow(t.x(12.5), core + HIGH, t.x(16.3), below)
    f.height = below + HIGH + MARGIN
    yield "lock-wait", f


def wait_conflict() -> Iterator[tuple[str, Figure]]:
    """A stream read that waits, and two loads that meet at a bank during the wait or at its end."""
    last, word, stop = 14, 9, cycle("MOV_lda", "dst") - 1  # (the first bundle behind the read that is not issued without a word)
    f, t = axis("A mov dst, ss in cycle 1 whose word comes at the end of cycle 9: loads 2 bundles behind it that meet at a bank in cycles 7 and 8 cost nothing, loads 5 bundles behind it "
                "that meet in cycles 10 and 11 cost one cycle", label=124, wide=44, last=last)
    y = 12.0
    for head, at in (("a conflict that ends in the wait", 2), ("a conflict that goes on after it", 5)):
        f.text(MARGIN, y + 11, head, "t s w")
        y += 18
        t.numbers(y + 11, last)
        y += 18
        core, line = y + STEP, y + 2 * STEP + 18
        t.label(y, "stream input", "t")
        t.cell(word, y, "word", "d")
        t.label(core, "core", "t")
        t.cells(1, core, ["mov", *(f"+{k}" for k in range(1, stop))], {"mov": "d", f"+{at}": "f"})
        arrives, now = {}, 6
        for k in range(1, stop):  # (one bundle's accesses per cycle, also from the core's stop on)
            arrives[k], now = now, now + 1 + (k == at)
        again = max(word + 1, arrives[at] + 1)
        t.cell(stop + 1, core, "stands", "h", cycles=again - stop - 1)
        t.cells(again, core, [f"+{k}" for k in range(stop, stop + last - again + 1)], {f"+{stop}": "c"})
        t.label(line, "at the memory", "t")
        for k, c in arrives.items():
            if c <= last:
                t.cell(c, line, f"+{k} twice" if k == at else f"+{k}", "f" if k == at else "none", cycles=1 + (k == at))
        f.arrow(t.x(at + 1.5), core + HIGH, t.x(arrives[at] + 0.5), line)
        t.border(word + 1, y - 4, line + HIGH)
        y = line + HIGH + 22
    f.height = y - 22 + MARGIN
    yield "wait-conflict", f


def lock_release() -> Iterator[tuple[str, Figure]]:
    """The latest stores that the core which a rel wakes sees."""
    first, last = -1, 11
    f, t = axis("A rel in cycle 1 and the core that it wakes: its first bundle in cycle 7 loads in cycle 11; the st 4 bundles behind the rel and the st.s8 2 bundles before it write in cycle 10",
                label=126, wide=44, first=first, last=last)
    f.span(t.x(1), t.x(7), 24, "6 cycles", "t s q")
    t.numbers(44, last)
    y = 52.0
    t.label(y, "releasing core", "t")
    minus = "\N{MINUS SIGN}"
    t.cells(-1, y, [f"{minus}2", f"{minus}1", "rel", "+1", "+2", "+3", "stall", "+4", "+5"], {f"{minus}2": "b", "rel": "d", "+4": "b", "stall": "h"})
    store = y + STEP + 14
    t.label(store, "st at +4", "t")
    t.cell(10, store, "write", "b")
    f.arrow(t.x(6.5), y + HIGH, t.x(10) - 2, store + HIGH / 2)
    row = store + STEP
    t.label(row, f"st.s8 at {minus}2", "t")
    t.cell(3, row, "read", "a")
    t.cell(10, row, "write", "b")
    f.arrow(t.x(-0.5), y + HIGH, t.x(3) - 2, row + HIGH / 2)
    f.line(t.x(4), row + HIGH / 2, t.x(10), row + HIGH / 2)
    wake = row + STEP + 18
    t.label(wake, "waiting core", "t")
    t.cell(-1, wake, "stands", "h", cycles=8)
    t.cell(7, wake, "load", "c")
    t.cell(8, wake, "runs", cycles=4)
    load_ = wake + STEP + 10
    t.label(load_, "its load", "t")
    t.cell(11, load_, "read", "c")
    f.arrow(t.x(7.5), wake + HIGH, t.x(11) - 2, load_ + HIGH / 2)
    t.border(11, store - 6, load_ + HIGH)
    f.height = load_ + HIGH + MARGIN
    yield "lock-release", f


def cascade_word() -> Iterator[tuple[str, Figure]]:
    """One word from a send to a receiver of each kind."""
    send, move, add = 4, cycle("VMOV_lda_mv_scd_x", "dst"), cycle("VADD_vmac_cm2_add_scd", "dst")
    takes = cycle_implicit("VMOV_lda_mv_scd_x", "crSCDEn"), cycle("VADD_vmac_cm2_add_scd", "c")
    last = send + add - 1
    f, t = axis("A cascade word sent in cycle 4 and taken in cycle 5: by a vmov issued 3 cycles before the send, which takes it in its cycle 5, or by a vadd with scd issued in the cycle "
                "of the send, which takes it in its cycle 2", label=176, wide=52, last=last)
    y = 12.0
    for head, text, take, result in (("received by vmov", "vmov x1, scd", takes[0], move), ("received by vadd", "vadd dm0, dm1, scd[r31]", takes[1], add)):
        f.text(MARGIN, y + 11, head, "t s w")
        for c in range(1, last + 1):
            f.text(t.x(c + 0.5), y + 11, str(c), "s q", "middle")
        y += 18
        t.label(y, "vmov mcd, x0")
        t.cell(send, y, "send", "d")
        f.text(t.x(send) - 8, y + 15, "sending core", "t s q", "end")
        f.arrow(t.x(send + 0.8), y + HIGH, t.x(send + 1.4), y + STEP + 12)
        y += STEP + 12
        at = send + 2 - take
        t.label(y, text)
        t.own(at, y, result, {1: ("issue", "none"), take: ("take", "d"), result: ("result", "b")})
        f.text(t.x(at) - 8, y + 15, "receiving core", "t s q", "end")
        if head.endswith("vmov"):  # (the first reader; a vadd uses the word itself)
            y += STEP
            t.label(y, "vst x1, [p0]")
            t.cell(at + result, y, "new", "c")
            f.text(t.x(at + result) - 8, y + 15, f"{result} behind", "t s q", "end")
        y += HIGH + 18
    f.height = y - 18 + MARGIN
    yield "cascade-word", f


def cycle_implicit(name: str, register: str) -> int:
    return next(r["cycle"] for r in load("instructions")[name]["implicit"] if r["register"] == register)


def barrier() -> Iterator[tuple[str, Figure]]:
    """Three cores at the barrier: B one row, C one column away from A. A level reaches another core 2 cycles per row and 4 per column later, and one more;
    the edge starts the core 2 cycles behind it."""
    last = 21
    f, t = axis("The barrier: core A stops last; the level of the others that B and C see falls and starts them; the level that A sees rises when B runs and starts A",
                label=134, wide=28, last=last)
    t.numbers(24, last)
    # core: (its row, its level's row, the last cycle before it stands, the first in which it runs again, first without and with the level)
    rows = {"B": (32, 66, 0, 11, 9, 19, "1 row from A"), "A": (152, 118, 5, 16, 1, 14, ""), "C": (238, 204, 0, 13, 11, 18, "1 column from A")}
    for name, (core, level, until, again, down, up, where) in rows.items():
        t.label(core, f"core {name}", "t w")
        f.text(MARGIN + 46, core + 15, where, "t s q")
        t.label(level, f"others, seen by {name}", "t")
        if until:
            t.cells(1, core, ["done", *(f"+{k}" for k in range(1, until))], {"done": "d"})
        t.cell(until + 1, core, "stands", "h", cycles=again - until - 1)
        t.cell(again, core, "runs", "c", cycles=last + 1 - again)
        if down > 1:
            t.cell(1, level, "active", "f", cycles=down - 1)
        t.cell(up, level, "active", "f", cycles=last + 1 - up)
        f.line(t.x(down), level + HIGH, t.x(up), level + HIGH)
        start, edge = (up, core) if name == "A" else (down, core)
        f.arrow(t.x(start), level + (HIGH if edge > level else 0), t.x(again), core + (0 if edge > level else HIGH))
    f.arrow(t.x(6), rows["A"][0], t.x(9), rows["B"][1] + HIGH, "lq")
    f.arrow(t.x(6), rows["A"][0] + HIGH, t.x(11), rows["C"][1], "lq")
    f.arrow(t.x(11), rows["B"][0] + HIGH, t.x(14), rows["A"][1], "lq")
    f.height = rows["C"][0] + HIGH + MARGIN
    yield "barrier", f


def all_figures() -> Iterator[tuple[str, Figure]]:
    for draw in (latency, forwarding, part_word_same_word, part_word_address, part_word_conflicts, loop_set_up, loop_count, jump, lock_wait, wait_conflict, lock_release, cascade_word, barrier):
        yield from draw()
