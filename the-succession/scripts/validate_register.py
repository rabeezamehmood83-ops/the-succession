#!/usr/bin/env python3
"""The Succession -- register validator.

Validates registry/gray_areas.json (the protocol-state register) and
register/judicial-mitigations.json (the fifteen-mitigation mitigation framework):

  1. register schema: contiguous GA-NN ids, classes, statuses
     (BLOCKED / MITIGATED / OPEN), provenance, defense references
  2. mitigation schema: F-NN ids, pillar (P-I..P-V), mechanism, addresses,
     mandatory residual risk
  3. cross-reference integrity: every mitigation address is a real gray area
  4. total coverage: every gray area is mitigated by >= 1 mitigation; every
     mitigation addresses >= 1 gray area
  5. honesty census: the BLOCKED/MITIGATED/OPEN split is printed

Exit code 0 = corpus consistent; 1 = failures found.
Part of the zero-budget toolchain: Python standard library only.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GA_PATH = ROOT / "registry" / "gray_areas.json"
MITIGATION_PATH = ROOT / "register" / "judicial-mitigations.json"

GA_ID = re.compile(r"^GA-\d{2}$")
MITIGATION_ID = re.compile(r"^F-\d{2}$")
PILLAR_IDS = {"P-I", "P-II", "P-III", "P-IV", "P-V"}

CLASSES = {"jurisdiction", "statute", "legitimacy", "capture", "integrity",
           "power", "foundational"}
STATUSES = {"BLOCKED", "MITIGATED", "OPEN"}
PROVENANCE = {"confirmed", "reconstructed"}

MITIGATION_REQUIRED = ["id", "name", "pillar", "mechanism", "addresses",
                "residual_risk"]

PLACEHOLDER = re.compile(r"TODO|TBD|MITIGATIONME|XXX|lorem ipsum", re.IGNORECASE)

failures = []


def fail(msg):
    failures.append(msg)


def load(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"{path.name}: cannot load ({exc})")
        return None


def text_ok(value) -> bool:
    return isinstance(value, str) and value.strip() and \
        not PLACEHOLDER.search(value)


def check_register(doc):
    if not text_ok(doc.get("version")) or not text_ok(doc.get("updated")):
        fail("gray_areas.json: missing version/updated")
    if not text_ok(doc.get("provenance_note")):
        fail("gray_areas.json: missing provenance_note")
    areas = doc.get("areas")
    if not isinstance(areas, list) or not areas:
        fail("gray_areas.json: 'areas' must be a non-empty list")
        return {}
    by_id = {}
    for i, area in enumerate(areas, 1):
        if not isinstance(area, dict):
            fail(f"area #{i}: not an object")
            continue
        gid = str(area.get("id", "<missing>"))
        label = f"gray area {gid}"
        if not GA_ID.match(gid):
            fail(f"{label}: id must match GA-NN")
            continue
        if int(gid.split("-")[1]) != i:
            fail(f"{label}: ids must be contiguous (expected GA-{i:02d})")
        if gid in by_id:
            fail(f"{label}: duplicate id")
            continue
        by_id[gid] = area

        for key in ("title", "summary"):
            if not text_ok(area.get(key)):
                fail(f"{label}: field '{key}' must be non-empty text")
        if area.get("class") not in CLASSES:
            fail(f"{label}: class must be one of {sorted(CLASSES)}")
        if area.get("provenance") not in PROVENANCE:
            fail(f"{label}: provenance must be one of "
                 f"{sorted(PROVENANCE)}")
        defense = area.get("defense")
        if not isinstance(defense, dict):
            fail(f"{label}: missing 'defense' block")
            continue
        if defense.get("status") not in STATUSES:
            fail(f"{label}: defense.status must be one of "
                 f"{sorted(STATUSES)}")
        for key in ("mechanism", "module", "test"):
            if not text_ok(defense.get(key)):
                fail(f"{label}: defense.{key} must be non-empty text")
    return by_id


def check_mitigations(doc):
    pillars = doc.get("pillars")
    mitigations = doc.get("mitigations")
    if not isinstance(pillars, list) or not pillars:
        fail("judicial-mitigations.json: 'pillars' must be a non-empty list")
        pillars = []
    if not isinstance(mitigations, list) or not mitigations:
        fail("judicial-mitigations.json: 'mitigations' must be a non-empty list")
        mitigations = []

    pillar_ids = set()
    for p in pillars:
        if not isinstance(p, dict):
            continue
        pid = str(p.get("id", "<missing>"))
        if pid not in PILLAR_IDS:
            fail(f"pillar {pid}: id must be one of {sorted(PILLAR_IDS)}")
        pillar_ids.add(pid)
        for key in ("name", "purpose"):
            if not text_ok(p.get(key)):
                fail(f"pillar {pid}: field '{key}' must be non-empty")

    by_id = {}
    for i, entry in enumerate(mitigations, 1):
        if not isinstance(entry, dict):
            fail(f"mitigation #{i}: not an object")
            continue
        fid = str(entry.get("id", "<missing>"))
        label = f"mitigation {fid}"
        if not MITIGATION_ID.match(fid):
            fail(f"{label}: id must match F-NN")
            continue
        if int(fid.split("-")[1]) != i:
            fail(f"{label}: ids must be sequential (expected M-{i:02d})")
        if fid in by_id:
            fail(f"{label}: duplicate id")
            continue
        by_id[fid] = entry

        for key in MITIGATION_REQUIRED:
            if key == "addresses":
                continue  # list-typed; validated below
            if not text_ok(entry.get(key)):
                fail(f"{label}: field '{key}' must be non-empty text")
        if entry.get("pillar") not in PILLAR_IDS:
            fail(f"{label}: pillar must be one of {sorted(PILLAR_IDS)}")
        addresses = entry.get("addresses")
        if not isinstance(addresses, list) or not all(
                isinstance(a, str) for a in addresses):
            fail(f"{label}: 'addresses' must be a list of gray-area ids")
        elif not addresses:
            fail(f"{label}: mitigation with no 'addresses' is unused")
    return by_id


def check_mapping(ga_by_id, mitigation_by_id):
    if not ga_by_id or not mitigation_by_id:
        return
    # Every address must be a real gray area; every gray area must be
    # covered by at least one mitigation; every mitigation must be used.
    covered = set()
    for fid, entry in sorted(mitigation_by_id.items()):
        for gid in entry.get("addresses", []):
            if gid not in ga_by_id:
                fail(f"mitigation {fid}: references unknown gray area '{gid}'")
            else:
                covered.add(gid)
    for gid in sorted(set(ga_by_id) - covered):
        fail(f"gray area {gid}: no mitigation addresses it")
    for fid, entry in sorted(mitigation_by_id.items()):
        if not entry.get("addresses"):
            fail(f"mitigation {fid}: addresses no gray area")
    print(f"coverage: {len(covered)}/{len(ga_by_id)} gray areas mapped, "
          f"{len(mitigation_by_id)} mitigations in use")


def main():
    ga_doc = load(GA_PATH)
    mitigation_doc = load(MITIGATION_PATH)
    ga_by_id = check_register(ga_doc) if ga_doc else {}
    mitigation_by_id = check_mitigations(mitigation_doc) if mitigation_doc else {}
    check_mapping(ga_by_id, mitigation_by_id)

    print()
    if ga_by_id:
        counts = {s: 0 for s in sorted(STATUSES)}
        for area in ga_by_id.values():
            counts[area["defense"]["status"]] += 1
        print("status census: " + ", ".join(f"{v} {k.lower()}"
                                            for k, v in counts.items()))
    if failures:
        print(f"FAIL: {len(failures)} problem(s) found:")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("PASS: register corpus is consistent "
          f"({len(ga_by_id)} gray areas, {len(mitigation_by_id)} mitigations, "
          "cross-references + total coverage verified)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
