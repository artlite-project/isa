"""Checks the documentation: front matter, sections, links and anchors, figures, words that do not belong here, tables that are stale.

    python tools/check.py            # prints what is wrong; exit code 1 if something is"""

from __future__ import annotations

import collections
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import tables
import yaml
from common import DATA, DOCS, ROOT, Page, instructions_of, load, pages

SECTIONS = ["Description", "Operation", "Control and status", "Corner cases", "Timing", "Notes", "Encoding, operands, conflicts"]
KEYS = {"title", "summary"}
INSTRUCTION_KEYS = KEYS | {"group", "mnemonics", "defs", "control", "status", "api", "see_also"}
# Names of private tools and places, and words that date a text.
WORDS = [r"sweeps?/", r"\bfindings/", r"\bdb/", r"\bisa/isa\.py", r"\w+\.py\b", r"Artlite", r"/home/", r"(?<!\w)/src/", r"\bkernels? of ours\b", r"art-internal", r"\bTODO\b", r"\bFIXME\b",
         r"\bsection \d+ of\b", r"\bwe (?:ran|found|know|see)\b", r"\bpage `[\w-]+`", r"\bpages/", r"\bour (?:simulator|model|sweep|test)", r"\bthe simulator\b", r"\bpreviously\b",
         r"\bno longer\b", r"\bused to\b"]
ALLOWED = {"art-tools"}

errors: dict[str, list[str]] = collections.defaultdict(list)


def bad(where: str, text: str) -> None:
    errors[where].append(text)


def anchor(heading: str) -> str:
    """The anchor that GitHub and the site give a heading."""
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading).replace("`", "").lower()
    return re.sub(r"[^\w\- ]", "", text).strip().replace(" ", "-")


def anchors(text: str) -> set[str]:
    seen: collections.Counter[str] = collections.Counter()
    out = set()
    for h in re.findall(r"^#+ (.*)$", re.sub(r"^```.*?^```", "", text, flags=re.DOTALL | re.MULTILINE), re.MULTILINE):
        a = anchor(h)
        out.add(a if not seen[a] else f"{a}-{seen[a]}")
        seen[a] += 1
    return out


def links(page: Page, every: dict[Path, set[str]]) -> None:
    text = re.sub(r"```.*?```|`[^`\n]*`", "", page.body, flags=re.DOTALL)
    for target in re.findall(r"\]\(([^)\s]+)\)", text):
        if re.match(r"https?://", target):
            continue
        name, _, fragment = target.partition("#")
        path = (page.path.parent / name).resolve() if name else page.path
        if not path.exists():
            bad(str(page.path.relative_to(ROOT)), f"dead link: {target}")
        elif fragment and path.suffix == ".md" and fragment not in every.get(path, set()):
            bad(str(page.path.relative_to(ROOT)), f"no such heading: {target}")


def instruction_page(page: Page, stems: set[str], seen: dict[str, str]) -> None:
    where = str(page.path.relative_to(ROOT))
    if set(page.front) != INSTRUCTION_KEYS:
        bad(where, f"front matter: missing {sorted(INSTRUCTION_KEYS - set(page.front))}, unknown {sorted(set(page.front) - INSTRUCTION_KEYS)}")
        return
    if page.front["group"] not in tables.GROUPS:
        bad(where, f"no group {page.front['group']}")
    names = instructions_of(page)
    for pattern in page.front["defs"]:
        if not any(re.fullmatch(pattern, n) for n in load("instructions")):
            bad(where, f"no definition matches {pattern}")
    for n in names:
        if n in seen:
            bad(where, f"{n} is on {seen[n]} too")
        seen[n] = where
    if (m := {load("instructions")[n]["mnemonic"] for n in names}) != set(page.front["mnemonics"]):
        bad(where, f"mnemonics: the definitions have {sorted(m)}")
    for r in {**page.front["control"], **page.front["status"]}:
        if r not in load("registers") and not re.fullmatch(r"r\d+", r):
            bad(where, f"no register {r}")
    for x in page.front["see_also"]:
        if x not in stems:
            bad(where, f"see_also: no page {x}")
    heads = re.findall(r"^## (.*)$", page.body, re.MULTILINE)
    if [h for h in SECTIONS if h in heads] != heads or not {"Description", "Operation", *([SECTIONS[-1]] if names else [])} <= set(heads):
        bad(where, f"sections: {heads}")


def words(path: Path, text: str) -> None:
    for w in WORDS:
        for m in re.finditer(w, text):
            if m[0] not in ALLOWED:
                line = text.count("\n", 0, m.start()) + 1
                bad(str(path.relative_to(ROOT)), f"line {line}: \"{text[max(m.start() - 30, 0):m.end() + 30]}\"".replace("\n", " "))


def figures(every: list[Page]) -> None:
    used = {(p.path.parent / m).resolve() for p in every for m in re.findall(r"!\[[^\]]+\]\(([^)\s]+)\)", p.body)}
    for path in sorted((DOCS / "figures").glob("*.svg")):
        ET.parse(path)
        if path.resolve() not in used:
            bad(str(path.relative_to(ROOT)), "no page shows it")
    for p in every:
        if re.search(r"!\[\s*\]\(", p.body):
            bad(str(p.path.relative_to(ROOT)), "a picture without a text for those who do not see it")


def main() -> int:
    every = pages()
    heads = {p.path: anchors(p.body) for p in every}
    seen: dict[str, str] = {}
    stems = {p.stem for p in every if p.path.parent.name == "instructions"}
    for p in every:
        where = str(p.path.relative_to(ROOT))
        if p.path.parent.name == "instructions" and p.stem not in ("index", "list"):
            instruction_page(p, stems, seen)
        elif set(p.front) != KEYS:
            bad(where, f"front matter: {sorted(p.front)}")
        if re.search(r"^# ", re.sub(r"^```.*?^```", "", p.body, flags=re.DOTALL | re.MULTILINE), re.MULTILINE):
            bad(where, "a heading of the first level: the title is in the front matter")
        links(p, heads)
        words(p.path, p.path.read_text(encoding="utf-8"))
        if (new := tables.fill(p, p.path.read_text(encoding="utf-8"))) != p.path.read_text(encoding="utf-8"):
            bad(where, f"its tables are stale ({len(new)} characters): python tools/tables.py")
    listed = {name for part in yaml.safe_load((DOCS / "nav.yaml").read_text(encoding="utf-8")) for name in part["pages"]}
    there = {p.path.relative_to(DOCS).with_suffix("").as_posix() for p in every} - {f"instructions/{s}" for s in stems - {"index", "list"}}
    for n in sorted(listed ^ there):
        bad("docs/aie2p/nav.yaml", f"{n}: {'no such page' if n in listed else 'is not in the list'}")
    for n in sorted(set(load("instructions")) - set(seen)):
        bad("docs", f"{n} is on no page")
    for path in [ROOT / "README.md", ROOT / "AGENTS.md"]:
        if path.exists():
            words(path, re.sub(r"\b(?:tools|site)/[\w/.]+", lambda m: "" if (ROOT / m[0]).exists() else m[0], path.read_text(encoding="utf-8")))  # (they name this repository's tools)
    for path in sorted(DATA.rglob("*.json")):
        text = json.dumps(json.loads(path.read_text(encoding="utf-8")), ensure_ascii=False)
        for w in ("/home/", r"(?<!\w)/src/", "Artlite", "sweeps/", "findings/"):
            if re.search(w, text):
                bad(str(path.relative_to(ROOT)), f"has {w}")
    figures(every)
    for where, list_ in errors.items():
        for e in list_:
            print(f"{where}: {e}")
    print(f"{len(every)} pages, {len(seen)} of {len(load('instructions'))} definitions, {sum(map(len, errors.values()))} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
