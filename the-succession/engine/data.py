"""Loaders for the register, mitigations and real-case data."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTER_PATH = ROOT / "register" / "verification" / "gray-area-register.json"
MITIGATIONS_PATH = ROOT / "register" / "verification" / "mitigations.json"
CASES_PATH = ROOT / "register" / "verification" / "real-cases.json"


def _load(path: Path) -> dict:
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def load_register() -> dict:
    return _load(REGISTER_PATH)


def load_mitigations() -> dict:
    return _load(MITIGATIONS_PATH)


def load_cases() -> dict:
    return _load(CASES_PATH)


def gray_areas() -> list[dict]:
    return load_register()["gray_areas"]


def mitigations_by_id() -> dict:
    return {f["id"]: f for f in load_mitigations()["mitigations"]}


def cases_by_id() -> dict:
    return {c["id"]: c for c in load_cases()["cases"]}
