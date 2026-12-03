"""Deterministic QA validation gates and SHA-256 provenance manifest builder."""

from __future__ import annotations

import hashlib
import json
from typing import Any

from .hl7_parser import HL7Observation


def validate_observations(
    observations: tuple[HL7Observation, ...],
    bounds: dict[str, tuple[float, float]],
) -> dict[str, Any]:
    """Check numeric observations against plausible physiological/instrument bounds."""
    failures: list[dict[str, Any]] = []
    abnormal: list[str] = []

    for obs in observations:
        if obs.abnormal_flag not in {"N", ""}:
            abnormal.append(f"{obs.code}:{obs.abnormal_flag}")
        if obs.code in bounds:
            lo, hi = bounds[obs.code]
            if not (lo <= obs.value <= hi):
                failures.append(
                    {
                        "code": obs.code,
                        "value": obs.value,
                        "expected_bounds": [lo, hi],
                        "reason": "OUT_OF_PLAUSIBLE_INSTRUMENT_BOUNDS",
                    }
                )

    return {
        "status": "PASS" if not failures else "FAIL",
        "checked_count": len(observations),
        "abnormal_flags": abnormal,
        "failures": failures,
    }


def build_provenance_manifest(payload: dict[str, Any]) -> dict[str, Any]:
    """Create a canonical deterministic SHA-256 manifest for reproducible QA runs."""
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return {
        "sha256": hashlib.sha256(canonical).hexdigest(),
        "byte_length": len(canonical),
        "payload": payload,
    }
