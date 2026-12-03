"""Pytest integrity suite for deterministic-data-qa-pipeline (synthetic data only)."""

import pytest

from qa_pipeline import (
    build_provenance_manifest,
    parse_hl7_oru,
    pseudonymize_patient_id,
    validate_observations,
)

SYNTHETIC_HL7_ORU = (
    "MSH|^~\\&|LAB_ANALYZER|CLINIC_A|LIMS_CORE|DEST|202612030800||ORU^R01|MSG00042|P|2.5\r"
    "PID|1||SYNTH-99104^^^CLINIC||DOE^JANE||19850412|F\r"
    "OBR|1|ORD-101|SPEC-202|CBC^Complete Blood Count|||202612030750\r"
    "OBX|1|NM|WBC^White Blood Cells||7.4|10^9/L|4.0-10.0|N|||F\r"
    "OBX|2|NM|HGB^Hemoglobin||15.8|g/dL|12.0-16.0|N|||F\r"
    "OBX|3|NM|GLU^Glucose||12.6|mmol/L|3.9-6.1|H|||F\r"
)


def test_parse_hl7_and_gdpr_pseudonymize():
    report = parse_hl7_oru(SYNTHETIC_HL7_ORU, gdpr_salt="unit-test-salt")
    assert report.sending_app == "LAB_ANALYZER"
    assert report.message_control_id == "MSG00042"
    assert len(report.observations) == 3
    assert report.patient_token.startswith("PT-")
    assert "SYNTH-99104" not in report.patient_token
    assert report.patient_token == pseudonymize_patient_id("SYNTH-99104", "unit-test-salt")


def test_validation_bounds_and_abnormal_flags():
    report = parse_hl7_oru(SYNTHETIC_HL7_ORU)
    res_ok = validate_observations(report.observations, {"WBC": (0.1, 100.0), "HGB": (3.0, 25.0), "GLU": (0.5, 40.0)})
    assert res_ok["status"] == "PASS"
    assert res_ok["abnormal_flags"] == ["GLU:H"]

    res_fail = validate_observations(report.observations, {"GLU": (0.5, 10.0)})
    assert res_fail["status"] == "FAIL"
    assert res_fail["failures"][0]["code"] == "GLU"


def test_deterministic_sha256_manifest():
    m1 = build_provenance_manifest({"b": 2, "a": 1})
    m2 = build_provenance_manifest({"a": 1, "b": 2})
    assert m1["sha256"] == m2["sha256"]
    assert len(m1["sha256"]) == 64


def test_missing_segment_fails_closed():
    with pytest.raises(ValueError, match="Missing or malformed MSH"):
        parse_hl7_oru("PID|1||SYNTH-1\rOBX|1|NM|WBC||5.0|10^9/L|4-10|N")
