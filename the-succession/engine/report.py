"""Report generation: JSON + human-readable Markdown."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from . import modelcheck
from .data import gray_areas, mitigations_by_id, cases_by_id

REPORT_DIR = Path(__file__).resolve().parent.parent / "report"


def build(records: list[dict], replays: list[dict]) -> dict:
    total = len(records) + len(replays)
    passed = sum(1 for r in records if r["pass"]) + sum(1 for r in replays if r["pass"])
    matrix = {
        "total": len(records),
        "passed": sum(1 for r in records if r["pass"]),
        "failed": sum(1 for r in records if not r["pass"]),
    }
    replay = {
        "total": len(replays),
        "passed": sum(1 for r in replays if r["pass"]),
        "failed": sum(1 for r in replays if not r["pass"]),
    }
    per_ga = {}
    for r in records:
        g = per_ga.setdefault(r["ga"], {"title": r["ga_title"], "class": r["failure_class"],
                                        "baseline_confirmed": 0, "baseline_runs": 0,
                                        "mitigation_runs": 0, "mitigation_passes": 0,
                                        "full_stack_clean": 0, "full_stack_runs": 0,
                                        "real_data_runs": 0})
        if r["kind"] == "baseline":
            g["baseline_runs"] += 1
            g["baseline_confirmed"] += 1 if r["pass"] else 0
            if r["real_case"]:
                g["real_data_runs"] += 1
        elif r["kind"] == "single-mitigation":
            g["mitigation_runs"] += 1
            g["mitigation_passes"] += 1 if r["pass"] else 0
        else:
            g["full_stack_runs"] += 1
            g["full_stack_clean"] += 1 if r["pass"] else 0

    # mitigation effectiveness: for how many gray areas does each mitigation pass all its runs
    mitigation_eff = {}
    for fid in mitigations_by_id():
        runs = [r for r in records if r["mitigation"] == fid]
        mitigation_eff[fid] = {
            "runs": len(runs),
            "passes": sum(1 for r in runs if r["pass"]),
            "areas_covered": len({r["ga"] for r in runs if r["pass"]}),
        }
    mc = modelcheck.run()
    return {
        "protocol": "The Succession",
        "version": "1.0.0",
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "totals": {"tests": total, "passed": passed, "failed": total - passed},
        "matrix": matrix,
        "replays": replay,
        "modelcheck": mc,
        "per_gray_area": per_ga,
        "mitigation_effectiveness": mitigation_eff,
        "replay_records": [{k: v for k, v in r.items() if k != "result"} for r in replays],
    }


def _md_table(header, rows):
    out = ["| " + " | ".join(header) + " |",
           "|" + "|".join(["---"] * len(header)) + "|"]
    out += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(out)


def write(report: dict) -> Path:
    REPORT_DIR.mkdir(exist_ok=True)
    (REPORT_DIR / "test-report.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8")

    lines = [
        "# The Succession -- Verification Report",
        "",
        f"Generated: {report['generated_utc']}  |  Version {report['version']}",
        "",
        f"**Totals: {report['totals']['tests']} tests, "
        f"{report['totals']['passed']} passed, {report['totals']['failed']} failed.**",
        "",
        "Method: fault-injection simulation over the registered gray areas,",
        "parameterized by real public case data (first 3 seed slots per variant)",
        "and axis sampling (remaining slots), plus direct real-case replays and",
        "an exhaustive finite model check. Seeded => fully reproducible.",
        "",
        "## Model checking (exhaustive state-space exploration)",
        "",
    ]
    a = report["modelcheck"]["config_A_protocol"]
    b = report["modelcheck"]["config_B_theorem_demo"]
    lines += [
        f"- Config A (protocol with mitigations): {a['states']} reachable states, depth {a['max_depth']}; "
        f"NoDualSovereignty={a['NoDualSovereignty']}, LegalityGate={a['LegalityGate']}, "
        f"DisputeRespect={a['DisputeRespect']}, liveness={a['liveness']}",
        f"- Config B (legality gate removed -- theorem demo): {b['states']} states; "
        f"NoDualSovereignty={b['NoDualSovereignty']}"
        + (f" (witness path of {b['witness_path_steps']} steps)" if b["witness_path_steps"] else ""),
        "",
        "## Per gray area",
        "",
    ]
    rows = []
    for gid, g in report["per_gray_area"].items():
        rows.append([gid, g["title"], g["class"],
                     f"{g['baseline_confirmed']}/{g['baseline_runs']}",
                     f"{g['mitigation_passes']}/{g['mitigation_runs']}",
                     f"{g['full_stack_clean']}/{g['full_stack_runs']}",
                     g["real_data_runs"]])
    lines += [_md_table(["GA", "Title", "Class", "Baseline confirmed", "Mitigation runs pass",
                         "Full-stack clean", "Real-data runs"], rows), ""]

    lines += ["## Real-case replays (historical outcome vs model)", ""]
    rrows = []
    for r in report["replay_records"]:
        if r["variant"] == "baseline":
            rrows.append([r["case"], r["outcome"], r["note"], "PASS" if r["pass"] else "FAIL"])
    lines += [_md_table(["Case", "Model outcome (baseline)", "Note", "Result"], rrows), ""]

    lines += ["## Mitigation effectiveness", ""]
    frows = [[fid, e["runs"], e["passes"], e["areas_covered"]]
             for fid, e in report["mitigation_effectiveness"].items()]
    lines += [_md_table(["Mitigation", "Runs", "Passes", "Gray areas covered"], frows), ""]
    lines += [
        "## Honest limitations",
        "",
        "1. Model-level validation: pathogens are semi-scripted injections; this",
        "   validates protocol design against registered failure classes, not",
        "   deployed contract code (none exists).",
        "2. Vacancy floor: with the full mitigation stack, vacancy equals the lawful",
        "   determination latency (1-2 steps = 30-60 days). The Liveness/Life Gap",
        "   theorem forbids promising less: liveness is cryptographic, life is legal.",
        "3. GA-10 (oracle capture) has NO sufficient single mitigation; only the full stack",
        "   mitigates it, and state-level coercion is reduced, not eliminated.",
        "4. 'Real data' = public, documented incident parameters (amounts, delays,",
        "   jurisdictions, outcomes) from the cited cases, used as calibration and",
        "   replay inputs; the model reproduces their outcome classes, it does not",
        "   re-litigate their facts.",
    ]
    path = REPORT_DIR / "test-report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
