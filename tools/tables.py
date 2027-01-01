"""Writes the tables that come from ``data/`` into the pages, between two comment lines, and the pages that are tables only.

    python tools/tables.py            # writes
    python tools/tables.py --check    # fails if a page is not as the data says

A block in a page:  <!-- table: NAME -->  ...  <!-- end table -->  (NAME: a function below)."""

from __future__ import annotations

import collections
import functools
import json
import re
import sys
from collections.abc import Callable

from common import DATA, DOCS, Page, asm_name, instructions_of, load, ranges, read_page

BLOCK = re.compile(r"(<!-- table: ([\w -]+) -->\n)(.*?)(<!-- end table -->)", re.DOTALL)
GROUPS = ("Scalar arithmetic",
          "Scalar functions and conversions",
          "Moves and constants",
          "Control flow and synchronization",
          "Pointer arithmetic",
          "Scalar loads and stores",
          "Vector loads",
          "Vector stores",
          "Loads and stores through a FIFO",
          "Streams and cascade",
          "Vector arithmetic and comparison",
          "Moves and permutations of vectors",
          "Narrowing and widening",
          "Integer multiplication and accumulators",
          "Floating-point multiplication and accumulators",
          "Floating-point conversions and functions")
SLOTS = ("lda", "ldb", "st", "alu", "mv", "lng", "vec", "nop")


def row(*cells: object) -> str:
    return "| " + " | ".join(str(c) for c in cells) + " |"


def table(head: list[str], rows: list[list[object]]) -> list[str]:
    return [row(*head), "|" + "---|" * len(head), *(row(*r) for r in rows)]


# --- instructions -----------------------------------------------------------------------------------------------------

def encoding(bits: str) -> str:
    """"d[1] d[0] 0 1" -> "d[1:0] 01": fields as runs, x: any value."""
    out: list[str] = []
    for b in bits.split():
        m = re.fullmatch(r"(\w+)\[(\d+)\]", b)
        if m:
            field, k = m[1], int(m[2])
            last = re.fullmatch(r"(\w+)\[(\d+)(?::(\d+))?\]", out[-1]) if out else None
            if last and last[1] == field and int(last[3] or last[2]) == k + 1:
                out[-1] = f"{field}[{last[2]}:{k}]"
                continue
            out.append(b)
        elif out and re.fullmatch(r"[01x]+", out[-1]) and re.fullmatch(r"[01x]", b):
            out[-1] += b
        else:
            out.append(b)
    return " ".join(out)


def operand_class(cls: str) -> str:
    """What an operand can be, short enough for a table; the long lists are on the page of the operand classes."""
    c = load("classes")[cls]
    if "immediate" in c:
        i = c["immediate"]
        return f"{i['min']} to {i['max']}" + (f", multiples of {i['step']}" if i["step"] > 1 else "")
    text = ranges([asm_name(r) for r in c["registers"]])
    return text if text.count(",") < 6 else f"[{cls.removeprefix('OP_')}](../operands.md#{cls.removeprefix('OP_').lower()})"


def cycle(o: dict) -> str:
    """The cycle of an operand, what it is forwarded from or to, and what is known of it."""
    if "cycle" not in o:
        return "-"
    at = o.get("at_least")
    text = str(o["cycle"]) + (" or later" if at is True else "")
    if isinstance(at, list):
        text += " (status registers: or later)"
    if "network" in o:
        n = o["network"]
        text += f", {n} network" if isinstance(n, str) else "".join(f", {k}: {v} network" for k, v in n.items())
    if o.get("by") == "no effect":
        text += ", without effect"
    elif o.get("by") == "llvm-aie":
        text += " (llvm-aie's, not measured)"
    if "llvm_cycle" in o:
        text += f" (llvm-aie: {o['llvm_cycle']})"
    return text


def constant(name: str) -> str:
    """The implicit register a definition names by its value: upsSign0 and upsSign1 are one operand."""
    m = re.fullmatch(r"(\w*[Ss]ign)[01]", name)
    return m[1] if m else name


def signature(d: dict) -> str:
    """Equal for definitions that differ in nothing but the registers an operand can be, the size of memory and the bits."""
    keep = [{k: v for k, v in o.items() if k != "class"} for o in d["operands"]]
    implicit = [{**i, "register": constant(i["register"])} for i in d["implicit"]]
    m = d.get("memory", {})
    return repr((d["slot"], keep, implicit, m.get("load"), m.get("store"), d["interval"], own_events(d), bool(d.get("hidden"))))


FLAG_EVENTS = {"ups overflow", "srs overflow", "sparsity overflow", "fp huge", "int fp 0", "fp invalid", "fp inf"}


def own_events(d: dict) -> list[str] | None:
    """The events that are not those of a flag; None: not measured."""
    return [e for e in d["events"] if e not in FLAG_EVENTS] if "events" in d else None


def sets_flags(d: dict) -> bool:
    return any(re.fullmatch(r"sr(F2.Flags|F2FFlags|FP\w+|\w+_[ou]f)", i["register"]) for i in d["implicit"] if i["dir"] == "out")


def distinct(values: list) -> list:
    return list(dict.fromkeys(values))


def definitions(names: list[str]) -> list[str]:
    """Assembly and encoding, with the registers of an operand and the bytes of memory where the definitions differ."""
    ins = [load("instructions")[n] for n in names]
    differ = [k for k, o in enumerate(ins[0]["operands"]) if len({d["operands"][k]["class"] for d in ins}) > 1 and "tied" not in o]
    size = len({repr(d.get("memory", {}).get("bytes")) for d in ins}) > 1
    head = ["assembly", *(f"`{ins[0]['operands'][k]['name']}`" for k in differ), *["bytes"] * size, "definition", "encoding"]
    rows = [[f"`{re.sub(r'  +', ' ', d['asm'])}`", *(operand_class(d["operands"][k]["class"]) for k in differ),
             *["+".join(map(str, d.get("memory", {}).get("bytes", ["-"])))] * size, f"`{n}`", f"`{encoding(d['encoding'])}`"] for n, d in zip(names, ins, strict=True)]
    return table(head, rows)


def operands(names: list[str]) -> list[str]:
    ins = [load("instructions")[n] for n in names]
    rows: list[list[object]] = []
    for k, o in enumerate(ins[0]["operands"]):
        note = f"the register of `{o['tied']}`" if "tied" in o else f"goes with `{o['implied_by']}`" if "implied_by" in o else ""
        same = len({d["operands"][k]["class"] for d in ins}) == 1
        what = operand_class(o["class"]) if same else "" if note else "see above"
        rows.append([f"`{o['name']}`", {"in": "read", "out": "written"}[o["dir"]], ", ".join(x for x in (what, note) if x), cycle(o)])
    for k, i in enumerate(ins[0]["implicit"]):
        how = {"in": "read", "out": "bits are set, none is cleared" if i.get("accumulates") else "written"}[i["dir"]]
        rows.append([" or ".join(f"`{asm_name(r)}`" for r in sorted({d["implicit"][k]["register"] for d in ins})), how, "always", cycle(i)])
    return table(["operand", "", "registers or values", "cycle"], rows) if rows else []


def facts(names: list[str]) -> list[str]:
    """What the operand table does not hold, in a line each."""
    d = load("instructions")[names[0]]
    out = []
    m = d.get("memory")
    if m:
        sizes = distinct([" + ".join(map(str, x["bytes"])) for n in names if (x := load("instructions")[n].get("memory"))])
        size = " or ".join(sizes) + (" byte" if sizes == ["1"] else " bytes")
        uses = [f"{verb} data memory in cycle {m[k]}" for k, verb in (("load", "reads"), ("store", "writes")) if k in m]
        out.append(f"- Memory: {' and '.join(uses)}, {size}.")
    if d["interval"] != 1:
        out.append(f"- Another one can issue {d['interval']} cycles later at the earliest.")
    own = own_events(d)
    flags = ["those of the [flags](../core/events.md) it sets"] if sets_flags(d) else []
    if own is None:
        out.append("- Events: not measured.")
    elif own or flags:
        out.append("- Events: " + ", ".join([f"`{e}`" for e in own] + flags) + ".")
    b = {n: load("instructions")[n].get("builtins", []) for n in names}
    if any(b.values()):
        every = sorted({x for v in b.values() for x in v})
        out.append("- Peano's builtins: " + ", ".join(f"`{x}`" for x in every) + ".")
    return out


def by_mnemonic(defs: set[str], every: dict[str, set[str]]) -> str:
    """Definitions, all that their mnemonics have in `every`, as mnemonics; "vlda.pop*" where all that begin so are meant."""
    have = {load("instructions")[n]["mnemonic"] for n in defs}
    out, left = [], set(have)
    for m in sorted(have):
        if m not in left:
            continue
        parts = m.split(".")
        for k in range(1, len(parts) + 1):
            prefix = ".".join(parts[:k])
            family = {x for x in every if x == prefix or x.startswith(prefix + ".")}
            if len(family) > 1 and family <= have:
                out.append(f"`{prefix}*`")
                left -= family
                break
        else:
            out.append(f"`{m}`")
            left.discard(m)
    return ", ".join(out)


# --- shared ports and units -------------------------------------------------------------------------------------------

ADDRESS_FILES, SIGNS = ("p", "m", "dn", "dj", "dc"), ("srsSign", "upsSign", "packSign", "unpackSign", "vaddSign")
# heading on the page of the hazards -> its ports: the name in ports.json, how the tables call it
PORTS: dict[str, dict[str, str]] = {
    "Write ports of the r registers": {"r write, loads": "loads, `mova`, slow `alu` results", "r write, mv": "`mv` and `lng` slots"},
    "Write ports of the address registers": {f"{f} write": f"`{f}`" for f in ADDRESS_FILES},
    "Write ports of the sign registers": {f"{f} write": f"`{f}0`, `{f}1`" for f in SIGNS},
    "Write ports of the vector registers": {**{f"{f} write, lda and st": f"{t}, `lda` and `st` slots" for f, t in (("x", "`x`"), ("e", "`el`, `eh`"), ("q", "`q`"))}, "x write, ldb": "`x`, `ldb` slot"},
    "Write port of the accumulators": {"accumulator write": ""},
    "Write port of the FIFO registers": {"FIFO data bus": "data bus of loads and moves", "lfl write": "`lfl0`, `lfl1`", "lfh write": "`lfh0`, `lfh1`"},
    "Read bus of the address registers": {"address registers as data": ""},
    "Read port of the r registers": {"r read": ""},
    "Read port of the x registers": {"x read": ""},
    "Read port of the accumulators": {"accumulator read": ""},
    "Read port of the FIFO registers": {"FIFO read bus": "bus of `vmov` and `vst`", "lfl read": "`lfl0`, `lfl1`", "lfh read": "`lfh0`, `lfh1`"},
    "Units for conversions": {"ups": "widening", "fixed": "float to fixed"},
    "Store pipeline": {"memory write": "write port of the memory", "store address": "address of the write", "store data": "vector data of the write", "late address": "late address stage",
                       "byte store address": "address of byte and halfword stores"},
    "Address unit and load port of the lda slot": {"lda address unit": "address unit", "lda lines": "port to the memory"},
    "Address lines of the tile registers": {"tile address": ""}}
# definitions that share their mnemonic and the register file with others that do not use the port
FORM = ((r"MOV_(nb_)?lda", "from `ss`"), (r"MOV_.*mMStream.*", "to `ms`"), (r"MOV_alu_mv_alu_flt2fx", "with `.flt2fx`"), (r"MOV_alu_mv_alu_fx2flt", "with `.fx2flt`"), (r"MOV_alu_mv_mv_mv_e_mv_e._to_r", "from `el` or `eh`"),
        (r"VMOV_lda_mv_scd_.*", "from `scd`"), (r"VMOV_st_mv_mcd_.*", "to `mcd`"), (r"\w+_mOptConvDel_.*", "with `.flt2fx`"))


USED_FOR = {"lda address unit": "the pointer", "lda lines": "the access", "memory write": "the store", "late address": "its address", "byte store address": "its address", "store address": "its address", "store data": "the data",
            "ups": "the conversion", "fixed": "the conversion", "tile address": "the address"}  # (ports that no operand names)
RULES = {"Write ports of the r registers": ("the one issued last is written", "files-with-one-register-per-port"), "Write ports of the address registers": ("the one issued last is written; of one bundle, one register gets the OR", "files-with-one-register-per-port"),
         "Write ports of the sign registers": ("one register of the pair gets the OR", "files-with-one-register-per-port"), "Write ports of the vector registers": ("the one issued last is right, the other gets a part of it or keeps its old value", "vector-registers"),
         "Write port of the accumulators": ("the one issued last is right, the other gets a part of it or keeps its old value", "accumulators"), "Write port of the FIFO registers": ("the one issued last is right", "../core/fifos.md#writes"),
         "Read bus of the address registers": ("all get the OR of one register of each file", "address-registers-read-as-data"), "Read port of the r registers": ("both get the register of the one issued last, in one bundle that of the `mv` slot", "read-ports"),
         "Read port of the x registers": ("lanes and banks", "the-x-registers"), "Read port of the accumulators": ("the `vec` instruction gets the later one's register", "the-accumulators"), "Read port of the FIFO registers": ("both get the OR, or a pop works on the wrong half", "../core/fifos.md#reads"),
         "Units for conversions": ("the later one's settings are used for both", "conversion-units"), "Store pipeline": ("there is one write: the address of the one issued last, the width of the narrowest, and the data of the last one on that width's path; an `st.tm` counts for the address and the word, a `vmov` to `mcd` for the vector. Plain `st` and `vst` are listed at the write port only, since they share a slot with those two", "../core/memory.md#one-write-in-a-cycle"),
         "Address unit and load port of the lda slot": ("`paddxm` and the access use the OR of `sp` and the pointer; a load beside a `vldb.4x` gets the lines of the lookup", "../instructions/paddxm.md#corner-cases"),
         "Address lines of the tile registers": ("both use the OR of the two addresses", "../instructions/lda-tm.md#corner-cases")}


def heading_of(port: str) -> str:
    return next(h for h, ports in PORTS.items() if port in ports)


def anchor(heading: str) -> str:
    return heading.lower().replace(" ", "-")


@functools.cache
def users() -> dict[str, dict[tuple[int, int], set[str]]]:
    """port -> (first cycle, last cycle) -> the definitions that use it then."""
    out: dict[str, dict[tuple[int, int], set[str]]] = collections.defaultdict(lambda: collections.defaultdict(set))
    for n, uses in load("ports").items():
        for u in uses:
            out[u["port"]][u["cycle"], u.get("until", u["cycle"])].add(n)
    return out


@functools.cache
def one_bundle(a: str, b: str) -> bool:
    """Whether some format has both slots."""
    return a != b and any({a, b} <= set(f["slots"]) for f in load("bundles")["formats"].values())


def runs(numbers: list[int]) -> str:
    """1, 2, 3, 5 -> "1 to 3, 5"."""
    out: list[list[int]] = []
    for k in numbers:
        if out and out[-1][-1] == k - 1:
            out[-1].append(k)
        else:
            out.append([k])
    return ", ".join(str(r[0]) if len(r) == 1 else f"{r[0]}, {r[1]}" if len(r) == 2 else f"{r[0]} to {r[-1]}" for r in out)


def meetings(port: str, first: int, last: int, slot: str) -> str:
    """When another user of the port has to be issued to be on it in the same cycle: "1 later; 2, 5 before"."""
    ins, at = load("instructions"), set()
    for (a, b), names in users()[port].items():
        for d in range(a - last, b - first + 1):  # (the other one is issued d cycles before)
            if d or any(one_bundle(slot, ins[n]["slot"]) for n in names):
                at.add(d)
    parts = ["in the same bundle"] * (0 in at)
    for sign, word in ((-1, "later"), (1, "before")):
        if found := sorted(d * sign for d in at if d * sign > 0):
            parts.append(f"{runs(found)} cycle{'s' * (found != [1])} {word}")
    return "; ".join(parts)


def conflicts(names: list[str]) -> list[str]:
    """The ports and units that these definitions share with other instructions."""
    ins, rows = load("instructions"), {}
    if not all(ins[n].get("hazards_tested", True) for n in names):  # (done)
        return ["Not measured: the core stands still after it, and the test needs a core that goes on."]
    for n in names:
        for u in load("ports")[n]:
            last = u.get("until", u["cycle"])
            if not (when := meetings(u["port"], u["cycle"], last, ins[n]["slot"])):
                continue
            who = f"`{u['operand']}`" if "operand" in u else f"`{u['register']}`" if "register" in u else USED_FOR[u["port"]]
            key = heading_of(u["port"]), who, f"{u['cycle']} to {last}" if last > u["cycle"] else str(u["cycle"]), when
            rows.setdefault(key, []).append(u["port"])
    if not rows:
        return ["None: no port and no unit is shared with another instruction."]
    out: list[list[object]] = []
    for (h, who, at, when), ports in sorted(rows.items(), key=lambda x: (int(x[0][2].split()[0]), list(PORTS).index(x[0][0]))):
        which = ", ".join(PORTS[h][p] for p in PORTS[h] if p in ports and PORTS[h][p]) if len({*ports}) < len(PORTS[h]) else ""
        out.append([f"[{h}](../core/hazards.md#{anchor(h)})" + (f": {which}" if which else ""), who, at, when])
    return table(["port or unit", "used for", "in cycle", "meets another user issued"], out)


def port_users(_: Page) -> list[str]:
    """Every shared port with the instructions that use it, by cycle."""
    ins, every = load("instructions"), whole_of(list(load("instructions")))
    out: list[str] = []
    for h, ports in PORTS.items():
        rows: list[list[object]] = []
        for p, name in ports.items():
            for (first, last), names in sorted(users()[p].items()):
                forms = {n: t for n in names for r, t in FORM if re.fullmatch(r, n) and names & every[ins[n]["mnemonic"]] != every[ins[n]["mnemonic"]]}
                texts = [by_mnemonic(names - set(forms), every)] if names - set(forms) else []
                for t in distinct(sorted(forms.values())):
                    texts.append(f"{by_mnemonic({n for n, x in forms.items() if x == t}, every)} {t}")
                rows.append([*[name] * any(ports.values()), f"{first} to {last}" if last > first else first, "; ".join(texts)])
        rule, where = RULES[h]
        out += [f"### {h}", "", f"Two that meet: {rule} ([the rule]({'#' * ('/' not in where)}{where.removeprefix('../core/')})).", "", *table([*["port or unit"] * any(ports.values()), "in cycle", "used by"], rows), ""]
    return out[:-1]


def reference(page: Page) -> list[str]:
    """Encodings, operands with their cycles, conflicts: of every definition of the page."""
    ins = load("instructions")
    names = instructions_of(page)
    groups: dict[str, list[str]] = collections.defaultdict(list)
    for n in names:
        groups[signature(ins[n])].append(n)
    out = [f"![The bits of each form](../figures/encoding/{page.stem}.svg)", ""]
    clash: dict[tuple[str, ...], list[str]] = collections.defaultdict(list)
    titles: set[str] = set()
    section: dict[str, str] = {}  # definition -> the heading of its section
    for group in groups.values():
        mine = {ins[n]["mnemonic"] for n in group}
        title = ", ".join(f"`{m}`" for m in sorted(mine))
        forms = distinct([re.sub(r"^\S+\s*", "", re.sub(r"[$#]", "", constant_asm(ins[n]["asm"]))) for n in group])
        shared = sum(ins[n]["mnemonic"] in mine for n in names) > len(group)
        form = f" `{forms[0]}`" if shared and len(forms) == 1 and forms[0] else ""
        heading = f"### {title}{form}"
        if heading in titles:  # (the same syntax with other registers or codes: their names tell them apart)
            heading += " (" + ", ".join(f"`{n}`" for n in (group if len(group) <= 3 else [group[0], group[-1]])).replace("`, `", "`, `" if len(group) <= 3 else "` .. `") + ")"
        titles.add(heading)
        section |= dict.fromkeys(group, heading.removeprefix("### "))
        out += [heading, "", f"Slot `{ins[group[0]]['slot']}`" + (", unknown to llvm-aie." if ins[group[0]].get("hidden") else "."), ""]
        out += definitions(group)
        body = operands(group)
        out += ["", *body] if body else []
        more = facts(group)
        out += ["", *more] if more else []
        out += [""]
        clash[tuple(conflicts(group))] += group
    out += ["### Conflicts", ""]
    for text, group in clash.items():
        if len(clash) > 1:
            out += [f"Of {forms_of(group, names, section)}:" + (f" {text[0][0].lower() + text[0][1:]}" if len(text) == 1 else ""), ""]
        out += [*text, ""] if len(clash) == 1 or len(text) > 1 else []
    return out[:-1]


def forms_of(group: list[str], names: list[str], section: dict[str, str]) -> str:
    """Some definitions of a page: the mnemonics of which all definitions are meant, and for each of the others the heading of its section."""
    every = whole_of(names)
    whole = {n for n in group if every[load("instructions")[n]["mnemonic"]] <= set(group)}
    rest = [n for n in group if n not in whole]
    parts = [by_mnemonic(whole, every)] if whole else []
    if rest:
        for h in distinct([section[n] for n in rest]):
            same = [n for n, x in section.items() if x == h]
            alone = not any(x.startswith(h + " (`") for x in section.values())  # (else: another section has the same syntax)
            parts.append(h if alone else f"{h} (" + ", ".join(f"`{n}`" for n in same) + ")")
    return "; ".join(parts)


def constant_asm(asm: str) -> str:
    return re.sub(r"(\b\w*[Ss]ign)[01]\b", r"\1", re.sub(r"  +", " ", asm))


def whole_of(names: list[str]) -> dict[str, set[str]]:
    out: dict[str, set[str]] = collections.defaultdict(set)
    for n in names:
        out[load("instructions")[n]["mnemonic"]].add(n)
    return out


# --- pages that are tables ----------------------------------------------------------------------------------------------

def instruction_list(_: Page) -> list[str]:
    """One line for each of the definitions."""
    rows = []
    where = page_of()
    for n, d in sorted(load("instructions").items(), key=lambda x: (x[1]["mnemonic"], x[0])):
        result = sorted({o["cycle"] for o in d["operands"] if o["dir"] == "out" and "cycle" in o and "tied" not in o and "implied_by" not in o})
        m = d.get("memory", {})
        memory = " ".join(f"{k} {'+'.join(map(str, m['bytes']))}" for k in ("load", "store") if k in m)
        rows.append([f"[`{re.sub(r'  +', ' ', d['asm'])}`]({where[n]}.md)", f"`{n}`", d["slot"], ", ".join(map(str, result)) or "-", memory or "-"])
    return table(["assembly", "definition", "slot", "result in cycle", "memory, bytes"], rows)


def page_list(_: Page) -> list[str]:
    groups: dict[str, list[list[object]]] = {g: [] for g in GROUPS}
    for path in sorted((DOCS / "instructions").glob("*.md")):
        p = read_page(path)
        if p.front.get("mnemonics"):
            groups[p.front["group"]].append([", ".join(f"`{m}`" for m in p.front["mnemonics"]), f"[{p.front['title']}]({p.stem}.md)", p.front["summary"]])
    out: list[str] = []
    for g, rows in groups.items():
        out += [f"## {g}", "", *table(["mnemonics", "page", "what they do"], rows), ""]
    return out[:-1]


@functools.cache
def page_of() -> dict[str, str]:
    """definition -> the stem of its page."""
    return {n: p.stem for path in sorted((DOCS / "instructions").glob("*.md")) for p in [read_page(path)] for n in instructions_of(p)}


def operand_classes(_: Page) -> list[str]:
    out: list[str] = []
    for name, c in load("classes").items():
        if "registers" not in c:
            continue
        codes = c["registers"]
        used = [n for n, d in load("instructions").items() if any(o["class"] == name for o in d["operands"])]
        if not used:
            continue
        out += [f"### {name.removeprefix('OP_')}", "", f"{ranges([asm_name(r) for r in codes])}; in {len(used)} definition{'s' * (len(used) > 1)}." if len(codes) > 1 else f"`{asm_name(next(iter(codes)))}` only: no field in the encoding; in {len(used)} definition{'s' * (len(used) > 1)}.", ""]
        if None in codes.values():
            out[-2] = out[-2].removesuffix(".") + "; it follows from another operand and has no field in the encoding."
        elif len(codes) > 1:
            out += ["    " + line for line in wrapped([f"{asm_name(r)}={k}" for r, k in codes.items()])] + [""]
    return out[:-1]


def wrapped(words: list[str], width: int = 92) -> list[str]:
    lines = [""]
    for w in words:
        if len(lines[-1]) + len(w) > width:
            lines.append("")
        lines[-1] += (" " if lines[-1] else "") + w
    return lines


def immediates(_: Page) -> list[str]:
    return table(["class", "values", "multiples of"], [[f"`{n}`", f"{c['immediate']['min']} to {c['immediate']['max']}", c["immediate"]["step"]] for n, c in load("classes").items() if "immediate" in c])


C_TYPES = {"v": "void", "b": "bool", "c": "char", "Uc": "unsigned char", "s": "short", "Us": "unsigned short", "i": "int", "Ui": "unsigned", "LLi": "long long",
           "ULLi": "unsigned long long", "z": "size_t", "y": "bfloat16", "f": "float", "n": "acc32", "Ln": "acc48", "LLn": "acc64", "g": "accfloat"}


def prototype(signature: str) -> str:
    """clang's string of a builtin's types as text: V16iV16iUi -> int x 16 (int x 16, unsigned)."""
    types = []
    for lanes, base, ref in re.findall(r"(?:V(\d+))?([ULS]*[a-z])([*&]*)", signature):
        types.append(C_TYPES[base] + (f" x {lanes}" if lanes else "") + (" " + ref if ref else ""))
    return f"{types[0]} ({', '.join(types[1:])})"


def builtins(_: Page) -> list[str]:
    where, ins = page_of(), load("instructions")
    rows = []
    for n, b in load("builtins").items():
        become = [f"[`{ins[i]['mnemonic']}`](instructions/{where[i]}.md)" for i in b.get("instructions", [])]
        note = "Peano cannot compile it" if "error" in b else ", ".join(dict.fromkeys(become)) or "a move or nothing"
        rows.append([f"`{n}`", f"`{prototype(b['signature'])}`", note])
    return table(["builtin", "result and parameters", "instructions"], rows)


def bundle_formats(_: Page) -> list[str]:
    """Each format from its highest bit down: a slot's word by its name, constant bits written out."""
    rows = []
    for f in load("bundles")["formats"].values():
        layout: list[str] = []
        for b in f["encoding"].split():
            part = b.partition("[")[0].replace("nop", "x")
            if re.fullmatch(r"[01x]", b) and layout and re.fullmatch(r"[01x]+", layout[-1]):
                layout[-1] += b
            elif not layout or layout[-1] != part:
                layout.append(part)
        slots = sorted(f["slots"], key=SLOTS.index)
        rows.append([f["bits"] // 8, ", ".join(slots) or "nop", " ".join(f"`{x}`" if re.fullmatch(r"[01x]+", x) else x for x in layout), slots])
    rows.sort(key=lambda r: (r[0], len(r[3]), [SLOTS.index(s) for s in r[3]]))
    return table(["bytes", "slots", "layout"], [r[:3] for r in rows])


def lanes(m: dict) -> list[int]:
    """The lane of a, then b, that each lane of a vshuffle result takes."""
    n, r, c = 512 // m["bits"], m["rows"], m["columns"]
    if m["kind"] == "flip":
        return [k - k % r + r - 1 - k % r for k in range(n)]
    if r * c * m["bits"] == 1024:
        return [(j % r) * c + j // r for j in range(m["half"] * n, (m["half"] + 1) * n)]
    return [p + (k % r) * c + k // r for p in range(0, n, r * c) for k in range(r * c)]


def shuffle_modes(_: Page) -> list[str]:
    rows = []
    for k, m in enumerate(load("shuffle_modes")["modes"]):
        src, whole = lanes(m), m["rows"] * m["columns"] * m["bits"] == 1024
        shape = f"groups of {m['rows']}" if m["kind"] == "flip" else f"{m['rows']} x {m['columns']}" + (", high" if m["half"] else ", low") * whole
        rows.append([k, f"`{m['name']}`", m["bits"], shape, "a, b" if whole else "a", " ".join(map(str, src[:16])) + " ..." * (len(src) > 16)])
    return table(["mode", "name", "lane", "R x C", "inputs", "source lane of result lanes 0, 1, 2, ..."], rows)


def shuffle_exponents(_: Page) -> list[str]:
    modes = load("shuffle_modes")["modes"]
    rows = []
    for k, e in enumerate(load("shuffle_modes")["exponents"]):
        like = next(n for n, m in enumerate(modes) if m["bits"] >= 64 and [x for j in lanes(m) for x in range(j * m["bits"] // 64, (j + 1) * m["bits"] // 64)] == e)
        rows.append(["0, 12..255" if k == 0 else k, " ".join(map(str, e)), f"{like} `{modes[like]['name']}`"])
    return table(["mode bits 15..8", "exponents of the result (0..7: `a`'s, 8..15: `b`'s)", "moves them as mode"], rows)


def register_list(module: str) -> Callable[[Page], list[str]]:
    def make(_: Page) -> list[str]:
        rows = []
        for r in load("tile_registers"):
            if r["module"] != module:
                continue
            fields = []
            for f in r["fields"]:
                if len(r["fields"]) == 1 and f["width"] in (r["width"], 32) and f["name"] in ("A", "REGISTER_VALUE", "VALUE", "DATA") and not f["reset"]:
                    continue  # (a register that is one number)
                bits = f"{f['lsb'] + f['width'] - 1}:{f['lsb']}" if f["width"] > 1 else str(f["lsb"])
                one = len(r["fields"]) == 1 and f["width"] == r["width"]
                fields.append(f"{'' if one else bits + ' '}{f['name']}" + (f" = {f['reset']:#x}" if f["reset"] else "") + (f" ({f['access']})" if "access" in f else ""))
            note = " privileged" if r.get("privileged") else ""
            size = f", {r['bytes']} bytes" if "bytes" in r else ""
            rows.append([f"`0x{int(r['offset'], 16):05X}`{size}", f"`{r['name']}`", r.get("access", "") + note, "; ".join(fields)])
        return table(["offset", "register", "access", "fields: bits, name, value after a reset if not 0"], rows)
    return make


def events(module: str) -> Callable[[Page], list[str]]:
    def make(_: Page) -> list[str]:
        rows = [[k, f"`{v}`"] for k, v in load("tile_events")[module].items()]
        third = -(-len(rows) // 3)
        columns = [rows[i * third:(i + 1) * third] for i in range(3)]
        return table(["event", "name"] * 3, [[c for col in columns for c in (col[i] if i < len(col) else ["", ""])] for i in range(third)])
    return make


def chips(_: Page) -> list[str]:
    """The reports of `art-tools check`, one per chip: data/aie2p/results/*.json."""
    rows = []
    for path in sorted((DATA / "results").glob("*.json")):
        r = json.loads(path.read_text(encoding="utf-8"))
        count = collections.Counter(p["verdict"] for p in r["parts"])
        n = r["npu"]
        rows.append([n["chip"], n["firmware"], n["driver"].removeprefix("amdxdna_accel_driver "), n["clock of the array"], f"{sum(p.get('tests', 0) for p in r['parts']):,}{' (quick)' if r['quick'] else ''}",
                     *(str(count.pop(v, 0)) for v in ("equal", "measured", "different", "skipped")), str(sum(count.values()))])
    return table(["chip", "firmware", "driver", "clock", "tests", "equal", "speeds", "different", "skipped", "failed"], rows)


TABLES: dict[str, Callable[[Page], list[str]]] = {
    "chips": chips, "ports": port_users,
    "reference": reference, "instructions": instruction_list, "pages": page_list, "operand classes": operand_classes, "immediates": immediates, "builtins": builtins,
    "bundle formats": bundle_formats, "shuffle modes": shuffle_modes, "shuffle exponents": shuffle_exponents,
    **{f"registers {k}": register_list(m) for k, m in (("core", "CORE_MODULE"), ("memory", "MEMORY_MODULE"), ("memtile", "MEM_TILE_MODULE"), ("shim", "PL_MODULE"), ("noc", "NOC_MODULE"))},
    **{f"events {m}": events(m) for m in ("core", "memory", "memtile", "shim")}}


def fill(page: Page, text: str) -> str:
    def one(m: re.Match) -> str:
        return m[1] + "\n" + "\n".join(TABLES[m[2]](page)) + "\n\n" + m[4]
    return BLOCK.sub(one, text)


def main() -> int:
    stale = []
    for path in sorted(DOCS.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        new = fill(read_page(path), text)
        if new != text:
            stale.append(path.relative_to(DOCS))
            if "--check" not in sys.argv:
                path.write_text(new, encoding="utf-8")
    what = "are not as the data says: python tools/tables.py" if "--check" in sys.argv else "written"
    print(f"{len(stale)} pages {what}", *stale[:20], sep="\n  " if stale and "--check" in sys.argv else " ")
    return int(bool(stale) and "--check" in sys.argv)


if __name__ == "__main__":
    sys.exit(main())
