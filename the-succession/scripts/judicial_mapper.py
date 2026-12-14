#!/usr/bin/env python3
"""The Succession -- coverage matrix printer.

Renders the gray-area x mitigation mapping grouped by pillar, then the gray-area
view with defense status.  Exits 1 if any gray area is unmapped or any
mitigation is unused (so CI fails loudly on coverage holes); exits 0 otherwise.

Python standard library only, no network.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GA_PATH = ROOT / "registry" / "gray_areas.json"
MITIGATION_PATH = ROOT / "register" / "judicial-mitigations.json"


def main():
    ga_doc = json.loads(GA_PATH.read_text(encoding="utf-8"))
    mitigation_doc = json.loads(MITIGATION_PATH.read_text(encoding="utf-8"))

    gas = {g["id"]: g for g in ga_doc["areas"]}
    mitigations = {f["id"]: f for f in mitigation_doc["mitigations"]}
    pillars = {p["id"]: p for p in mitigation_doc["pillars"]}

    width = 40
    print("=" * 78)
    print("The Succession -- JUDICIAL COVERAGE MATRIX")
    print(f"{len(gas)} gray areas x {len(mitigations)} mitigations x "
          f"{len(pillars)} pillars")
    print("=" * 78)

    for pid in ["P-I", "P-II", "P-III", "P-IV", "P-V"]:
        pillar = pillars[pid]
        print()
        print(f"{pid}  {pillar['name']}")
        print(f"     {pillar['purpose']}")
        print("-" * 78)
        for fid in sorted(mitigations):
            mitigation = mitigations[fid]
            if mitigation["pillar"] != pid:
                continue
            targets = ", ".join(sorted(mitigation["addresses"])) or "(unused)"
            print(f"  {fid}  {mitigation['name']:{width - 5}} -> {targets}")

    print()
    print("=" * 78)
    print("GRAY AREAS (defense status and mitigations)")
    print("=" * 78)
    for gid in sorted(gas):
        ga = gas[gid]
        mitigations = sorted(fid for fid, f in mitigations.items()
                             if gid in f["addresses"])
        mtext = ", ".join(mitigations) if mitigations else "(unmapped!)"
        name = ga["title"][:width]
        status = ga["defense"]["status"].lower()
        print(f"{gid}  {name:{width}} ({status}) -> {mtext}")

    unmapped = sorted(g for g in gas
                      if not any(g in f["addresses"]
                                 for f in mitigations.values()))
    unused = sorted(f for f in mitigations if not mitigations[f]["addresses"])
    print()
    if unmapped or unused:
        if unmapped:
            print(f"FAIL: unmapped gray areas: {', '.join(unmapped)}")
        if unused:
            print(f"FAIL: unused mitigations: {', '.join(unused)}")
        return 1
    print("PASS: total coverage -- every gray area mitigated, "
          "every mitigation in use")
    return 0


if __name__ == "__main__":
    sys.exit(main())
