#!/usr/bin/env python3
"""The Succession -- corpus integrity ledger.

A minimal SHA-256 hash chain over the project's canonical files.  Anyone
with Python 3 and no network connection can verify that the corpus has not
been silently altered: the project's zero-budget verification story,
applied to the project itself.

Chain rule:  entry.link = sha256(entry.prev || entry.sha256)
with genesis prev = 64 zeros; ledger head = last link.

Commands:
  init     (re)build ledger/genesis.json from the manifest
  verify   recompute every file hash and re-check every chain link
  status   print a chain summary

The ledger never hashes itself.  After any merged change to the corpus,
re-run `init` in the same pull request (CONTRIBUTING.md section 4).
"""

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "ledger" / "genesis.json"
GENESIS = "0" * 64

PATTERNS = [
    "*.md",
    "LICENSE",
    "pyproject.toml",
    ".gitignore",
    "Makefile",
    ".github/workflows/*",
    "docs/*",
    "registry/*",
    "register/*",
    "specs/*",
    "succession/*.py",
    "succession/primitives/*.py",
    "tests/*.py",
    "tools/*.py",
    "contracts/*.md",
    "contracts/src/*",
    "scripts/*.py",
]

ALGO = "sha256-chain-v1"


def manifest():
    """Deterministic, sorted list of corpus paths (ledger excluded)."""
    seen = set()
    files = []
    for pattern in PATTERNS:
        for path in sorted(ROOT.glob(pattern)):
            if not path.is_file() or "ledger" in path.parts:
                continue
            rel = path.relative_to(ROOT).as_posix()
            if rel not in seen:
                seen.add(rel)
                files.append(rel)
    return sorted(files)


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def chain_link(prev, file_hash):
    return hashlib.sha256((prev + file_hash).encode("utf-8")).hexdigest()


def cmd_init():
    entries = []
    prev = GENESIS
    for seq, rel in enumerate(manifest(), 1):
        file_hash = sha256_bytes((ROOT / rel).read_bytes())
        link = chain_link(prev, file_hash)
        entries.append({
            "seq": seq,
            "path": rel,
            "sha256": file_hash,
            "prev": prev,
            "link": link,
        })
        prev = link
    doc = {
        "protocol": "The Succession",
        "artifact": "integrity-ledger",
        "algorithm": ALGO,
        "note": "link = sha256(prev || file-sha256); genesis prev = 64 zeros",
        "created": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "genesis": GENESIS,
        "head": prev,
        "entries": entries,
    }
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    LEDGER.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(f"init: anchored {len(entries)} files -> {LEDGER.relative_to(ROOT)}")
    print(f"      head: {prev}")
    return 0


def cmd_verify():
    if not LEDGER.exists():
        print("verify: FAIL -- ledger not found; run `init` first")
        return 1
    doc = json.loads(LEDGER.read_text(encoding="utf-8"))
    problems = []

    disk = manifest()
    chained = [e["path"] for e in doc["entries"]]
    for rel in sorted(set(disk) - set(chained)):
        problems.append(f"file not in ledger: {rel}")
    for rel in sorted(set(chained) - set(disk)):
        problems.append(f"ledger entry no longer on disk: {rel}")

    prev = doc.get("genesis", GENESIS)
    for entry in doc["entries"]:
        rel = entry["path"]
        path = ROOT / rel
        if not path.exists():
            problems.append(f"missing file: {rel}")
            continue
        file_hash = sha256_bytes(path.read_bytes())
        if file_hash != entry["sha256"]:
            problems.append(f"hash mismatch: {rel} (corpus changed without "
                            f"re-anchoring)")
        if entry["prev"] != prev:
            problems.append(f"chain break at seq {entry['seq']} ({rel})")
        if chain_link(entry["prev"], entry["sha256"]) != entry["link"]:
            problems.append(f"link mismatch at seq {entry['seq']} ({rel})")
        prev = entry["link"]

    if prev != doc.get("head"):
        problems.append("ledger head does not match recomputed chain")

    if problems:
        print(f"verify: FAIL -- {len(problems)} problem(s):")
        for p in problems:
            print(f"  - {p}")
        return 1
    print(f"verify: PASS -- {len(chained)} files verified, chain intact")
    print(f"        head: {doc['head']}")
    return 0


def cmd_status():
    if not LEDGER.exists():
        print("status: no ledger present; run `init` first")
        return 1
    doc = json.loads(LEDGER.read_text(encoding="utf-8"))
    print(f"algorithm : {doc['algorithm']}")
    print(f"created   : {doc['created']}")
    print(f"entries   : {len(doc['entries'])}")
    print(f"head      : {doc['head']}")
    return 0


def main():
    parser = argparse.ArgumentParser(
        description="The Succession corpus integrity ledger")
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("init", help="(re)build the ledger from the manifest")
    sub.add_parser("verify", help="verify corpus against the ledger")
    sub.add_parser("status", help="print a chain summary")
    args = parser.parse_args()

    if args.command == "init":
        return cmd_init()
    if args.command == "verify":
        return cmd_verify()
    if args.command == "status":
        return cmd_status()
    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
