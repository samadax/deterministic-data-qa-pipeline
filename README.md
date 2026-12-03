# Deterministic Data QA & HL7 v2 Pipeline

![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)

A zero-dependency Python reference pipeline for **HL7 v2 (`ORU^R01`) laboratory result ingestion**, **GDPR-safe patient pseudonymization**, **fail-closed numeric QA bounds checking**, and **canonical SHA-256 provenance manifests**.

## Pipeline Flow

```mermaid
flowchart LR
    HL7["HL7 v2 ORU^R01 Message"] --> Parse["Strict Segment Parser (MSH/PID/OBX)"]
    Parse --> GDPR["Salted SHA-256 Patient Pseudonymizer"]
    GDPR --> QA["Plausible Bounds & Abnormal Flag Gate"]
    QA --> Manifest["Canonical SHA-256 Provenance Manifest"]
```

## Features

- **Strict HL7 v2 Parsing:** Extracts `MSH`, `PID`, and `OBX` observation segments and fails closed on missing or malformed records.
- **GDPR Pseudonymization:** Replaces raw patient identifiers with deterministic salted SHA-256 tokens before downstream analytics.
- **Automated Integrity Gates:** Flags abnormal clinical markers (`H`/`L`) and rejects out-of-range instrument readings.
- **Reproducible Provenance:** Produces canonical sorted-JSON SHA-256 hashes for auditability.

*All test fixtures use 100% synthetic data.*

## Quickstart

```bash
uv venv
uv pip install -e ".[dev]"
uv run pytest -v
```
