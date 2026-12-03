# Deterministic Data QA & HL7 v2 Pipeline

![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![Dependencies: Zero](https://img.shields.io/badge/runtime%20deps-zero-brightgreen)
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)

A **zero-dependency Python reference pipeline** for ingesting **HL7 v2 (`ORU^R01`) laboratory analyzer results**, applying **GDPR-safe salted SHA-256 patient pseudonymization**, enforcing **fail-closed numeric QA bounds**, and emitting **canonical SHA-256 provenance manifests**.

---

## Why This Exists

Clinical and veterinary laboratory integrations (LIMS/LIS ↔ hematology/chemistry analyzers) routinely break on three real-world failure modes:
1. **Silent Malformed Messages:** Missing `MSH`/`PID` headers or truncated `OBX` segments slip into downstream analytics.
2. **PII Leakage (GDPR):** Raw patient/owner identifiers flow unmasked into test suites, logs, or reporting pipelines.
3. **Unchecked Instrument Outliers:** Corrupted numeric transmissions (e.g., decimal-point shifts) enter databases without plausible-bounds verification or reproducible audit hashes.

This pipeline demonstrates a **fail-closed, deterministic architecture** using only the Python standard library — easy to audit, fast to test, and zero external runtime bloat.

---

## Architecture

```mermaid
flowchart LR
    HL7["Raw HL7 v2 ORU^R01 Message"] --> Parse["Strict Segment Parser (MSH / PID / OBX)"]
    Parse --> GDPR["Salted SHA-256 Patient Pseudonymizer"]
    GDPR --> QA["Plausible Bounds & Abnormal Flag Gate (H / L / N)"]
    QA --> Manifest["Canonical Sorted-JSON SHA-256 Provenance Manifest"]
```

---

## Project Layout

```text
deterministic-data-qa-pipeline/
├── src/qa_pipeline/
│   ├── hl7_parser.py   # Strict HL7 v2 ORU^R01 parser & salted SHA-256 pseudonymizer
│   └── provenance.py   # Plausible-bounds QA gate & canonical SHA-256 manifest builder
├── examples/
│   ├── sample_oru_r01.hl7 # Synthetic CBC + Glucose lab message
│   └── run_hl7_demo.py    # Runnable end-to-end CLI demo
└── tests/
    └── test_pipeline.py   # Deterministic pytest integrity suite (100% synthetic data)
```

---

## Setup & Quickstart

### 1. Install dev tools (`uv`)
```bash
uv venv
uv pip install -e ".[dev]"
```

### 2. Run the live HL7 demo (zero external dependencies)
```bash
PYTHONPATH=src uv run python examples/run_hl7_demo.py
```

**Sample Output:**
```json
{
  "sha256": "9f8e7d...",
  "byte_length": 482,
  "payload": {
    "sending_app": "LAB_ANALYZER",
    "message_control_id": "MSG00042",
    "patient_token": "PT-8A3F1C09E2B4",
    "qa_gate": {
      "status": "PASS",
      "checked_count": 3,
      "abnormal_flags": ["GLU:H"],
      "failures": []
    }
  }
}
```

### 3. Run linter & integrity test suite
```bash
uv run ruff check src tests examples
uv run pytest -v
```

*Note: All example messages and test fixtures use 100% synthetic data.*
