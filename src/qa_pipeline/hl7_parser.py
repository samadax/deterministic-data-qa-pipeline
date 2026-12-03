"""Lightweight, zero-dependency HL7 v2 ORU^R01 lab result parser with GDPR pseudonymization."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass


@dataclass(frozen=True)
class HL7Observation:
    code: str
    label: str
    value: float
    units: str
    ref_range: str
    abnormal_flag: str


@dataclass(frozen=True)
class HL7Report:
    sending_app: str
    message_control_id: str
    patient_token: str
    observations: tuple[HL7Observation, ...]


def pseudonymize_patient_id(raw_patient_id: str, salt: str) -> str:
    """One-way salted SHA-256 pseudonymization for GDPR-safe analytics pipelines."""
    if not raw_patient_id.strip() or not salt.strip():
        raise ValueError("Both raw_patient_id and salt must be non-empty.")
    digest = hashlib.sha256(f"{salt}:{raw_patient_id.strip()}".encode()).hexdigest()
    return f"PT-{digest[:12].upper()}"


def parse_hl7_oru(raw_message: str, gdpr_salt: str = "demo-salt-2026") -> HL7Report:
    """
    Parse an HL7 v2 ORU^R01 observation message (MSH, PID, OBX segments) into a
    structured, pseudonymized HL7Report. Raises ValueError on missing required segments.
    """
    segments = [line.strip() for line in raw_message.replace("\r\n", "\n").replace("\r", "\n").split("\n") if line.strip()]
    msh_fields: list[str] | None = None
    pid_fields: list[str] | None = None
    observations: list[HL7Observation] = []

    for seg in segments:
        fields = seg.split("|")
        tag = fields[0]
        if tag == "MSH":
            msh_fields = fields
        elif tag == "PID":
            pid_fields = fields
        elif tag == "OBX":
            if len(fields) < 9:
                raise ValueError(f"Malformed OBX segment (expected >= 9 fields): {seg}")
            obs_id_parts = fields[3].split("^")
            code = obs_id_parts[0]
            label = obs_id_parts[1] if len(obs_id_parts) > 1 else code
            observations.append(
                HL7Observation(
                    code=code,
                    label=label,
                    value=float(fields[5]),
                    units=fields[6],
                    ref_range=fields[7],
                    abnormal_flag=fields[8] or "N",
                )
            )

    if msh_fields is None or len(msh_fields) < 10:
        raise ValueError("Missing or malformed MSH segment.")
    if pid_fields is None or len(pid_fields) < 4:
        raise ValueError("Missing or malformed PID segment.")
    if not observations:
        raise ValueError("No OBX observation segments found.")

    raw_pid = pid_fields[3].split("^")[0]
    return HL7Report(
        sending_app=msh_fields[2],
        message_control_id=msh_fields[9],
        patient_token=pseudonymize_patient_id(raw_pid, gdpr_salt),
        observations=tuple(observations),
    )
