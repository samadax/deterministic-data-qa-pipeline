"""Runnable demo: parses a synthetic HL7 v2 ORU^R01 lab message, applies GDPR pseudonymization & QA bounds."""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from qa_pipeline import build_provenance_manifest, parse_hl7_oru, validate_observations

PLAUSIBLE_INSTRUMENT_BOUNDS = {
    "WBC": (0.1, 100.0),
    "HGB": (3.0, 25.0),
    "GLU": (0.5, 40.0),
}


def main() -> None:
    sample_path = Path(__file__).parent / "sample_oru_r01.hl7"
    raw_hl7 = sample_path.read_text(encoding="utf-8")

    report = parse_hl7_oru(raw_hl7, gdpr_salt="demo-salt-2026")
    qa_result = validate_observations(report.observations, PLAUSIBLE_INSTRUMENT_BOUNDS)
    manifest = build_provenance_manifest(
        {
            "sending_app": report.sending_app,
            "message_control_id": report.message_control_id,
            "patient_token": report.patient_token,
            "observations": [asdict(obs) for obs in report.observations],
            "qa_gate": qa_result,
        }
    )

    print("=== PARSED & PSEUDONYMIZED HL7 REPORT + SHA-256 PROVENANCE ===")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
