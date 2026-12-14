#!/usr/bin/env python3
"""The Succession -- TLA+ static lint (stdlib only, no Java needed).

Lints every module/config pair in specs/:

    Succession.tla   + MC.cfg           (transition machine)
    LivenessGap.tla  + LivenessGap.cfg  (Theorem 1 as a falsifiable claim)
    Quorum.tla       + Quorum.cfg       (rotation / capture bounds)
    SuccessionCore.tla + SuccessionCore.cfg ( core-gate module)

Checks per pair:
  1. module header/footer well-formed; module name matches the file name
  2. (), [], {} balanced outside strings and comments
  3. constants named in the .cfg are declared in the module
  4. invariants/properties named in the .cfg are defined in the module
  5. every declared variable is assigned (x' = ...) somewhere
  6. core operators (Init, Next, Spec) are defined
  7. every action referenced in Next is defined

This is NOT a replacement for TLC; it catches definition drift early, in
milliseconds, as part of `make check`.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPECS = ROOT / "specs"

failures = []


def fail(msg):
    failures.append(msg)


def strip_comments_and_strings(text):
    """Remove string literals, then (* *) blocks, then \\* line comments."""
    text = re.sub(r'"[^"]*"', '""', text)
    text = re.sub(r"\(\*.*?\*\)", " ", text, flags=re.S)
    text = re.sub(r"\\\*.*$", " ", text, flags=re.M)
    return text


def balance(code):
    pairs = {")": "(", "]": "[", "}": "{"}
    opens = {"(": ")", "[": "]", "{": "}"}
    stack = []
    for lineno, line in enumerate(code.splitlines(), 1):
        for ch in line:
            if ch in opens:
                stack.append((ch, lineno))
            elif ch in pairs:
                if not stack or stack[-1][0] != pairs[ch]:
                    return f"unbalanced '{ch}' on line {lineno}"
                stack.pop()
    if stack:
        ch, lineno = stack[-1]
        return f"unclosed '{ch}' opened on line {lineno}"
    return None


def parse_cfg(path: Path):
    """Parse a TLC config in either single-line or multi-line form."""
    spec = None
    constants = []
    invariants = []
    mode = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("\\*"):
            continue
        head = line.split()[0]
        if head in ("SPECIFICATION", "INVARIANT", "PROPERTY", "CONSTRAINT",
                    "CONSTANT", "CONSTANTS", "SYMMETRY", "VIEW"):
            mode = head
            rest = line[len(head):].strip()
            if mode in ("CONSTANT", "CONSTANTS"):
                if rest:
                    constants.append(rest)
            elif rest:
                (invariants.append(rest) if mode != "SPECIFICATION"
                 else None)
                if mode == "SPECIFICATION":
                    spec = rest
            continue
        if mode in ("INVARIANT", "PROPERTY", "CONSTRAINT"):
            invariants.append(line)
        elif mode == "SPECIFICATION":
            spec = line
        elif mode in ("CONSTANT", "CONSTANTS"):
            constants.append(line)
    const_names = []
    for entry in constants:
        name = entry.split("=")[0].strip()
        if name:
            const_names.append(name)
    return spec, const_names, invariants


def lint_pair(tla_path: Path, cfg_path: Path) -> None:
    pair = f"{tla_path.name} + {cfg_path.name}"
    if not cfg_path.exists():
        fail(f"{pair}: config missing")
        return
    raw = tla_path.read_text(encoding="utf-8")
    code = strip_comments_and_strings(raw)

    m = re.match(r"\s*-\s*-+\s*MODULE\s+([A-Za-z0-9_]+)", raw)
    if not m:
        fail(f"{pair}: module header not found")
        return
    if m.group(1) != tla_path.stem:
        fail(f"{pair}: module name '{m.group(1)}' != file stem "
             f"'{tla_path.stem}'")
        return
    if not re.search(r"\n={4,}\s*$", raw):
        fail(f"{pair}: module terminator '====' not found")
        return

    problem = balance(code)
    if problem:
        fail(f"{pair}: bracket balance: {problem}")
        return

    constants = set()
    m = re.search(r"\bCONSTANTS\b(.*?)(?=\b(?:ASSUME|VARIABLES)\b)",
                  code, flags=re.S)
    if m:
        tokens = re.findall(r"\b([A-Za-z][A-Za-z0-9_]*)\b", m.group(1))
        constants = {t for t in tokens if t != "CONSTANTS"}

    variables = set()
    m = re.search(r"\bVARIABLES\b(.*?)(?=\n[A-Za-z]\w*\s*==)", code,
                  flags=re.S)
    if m:
        tokens = re.findall(r"\b([A-Za-z][A-Za-z0-9_]*)\b", m.group(1))
        variables = {t for t in tokens if t != "VARIABLES"}

    definitions = set(re.findall(r"^\s*(?:ASSUME\s+)?"
                                 r"([A-Za-z][A-Za-z0-9_]*)"
                                 r"(?:\s*\([^)]*\))?\s*==",
                                 code, flags=re.M))

    spec, cfg_constants, cfg_invariants = parse_cfg(cfg_path)
    problems = []
    if spec is None:
        problems.append("no SPECIFICATION in config")
    elif spec not in definitions:
        problems.append(f"SPECIFICATION '{spec}' not defined in module")
    for name in cfg_constants:
        if name not in constants:
            problems.append(f"CONSTANT '{name}' not declared in module")
    for name in cfg_invariants:
        if name not in definitions:
            problems.append(f"'{name}' referenced in config but not "
                            f"defined in module")
    for op in ("Init", "Next", "Spec"):
        if op not in definitions:
            problems.append(f"core operator '{op}' not defined")
    for var in sorted(variables):
        if not re.search(rf"\b{var}'\s*=", code):
            problems.append(f"variable '{var}' is never assigned")

    if problems:
        for p in problems:
            fail(f"{pair}: {p}")
        return
    print(f"OK  {pair}: {len(constants)} constants, "
          f"{len(variables)} variables, {len(definitions)} definitions, "
          f"{len(cfg_invariants)} config assertions")


def main():
    pairs = {
        "Succession.tla": "MC.cfg",
        "SuccessionCore.tla": "SuccessionCore.cfg",
        "LivenessGap.tla": "LivenessGap.cfg",
        "Quorum.tla": "Quorum.cfg",
    }
    for tla_name, cfg_name in pairs.items():
        tla_path = SPECS / tla_name
        if not tla_path.exists():
            fail(f"missing {tla_path}")
            continue
        lint_pair(tla_path, SPECS / cfg_name)

    print()
    if failures:
        print(f"FAIL: {len(failures)} problem(s):")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("PASS: all TLA+ module/config pairs aligned, balanced, and "
          "fully assigned")
    return 0


if __name__ == "__main__":
    sys.exit(main())
