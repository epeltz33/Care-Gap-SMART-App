"""Audit logging for patient-data access (see README: every patient-data access is logged)."""

from ..extensions import db
from ..models import AuditLog


def record_access(user: str, role: str, patient_id: str, resource_type: str, outcome: str) -> None:
    """Append one audit row. Records IDs and types only, never clinical values."""
    db.session.add(
        AuditLog(
            user=user,
            role=role,
            patient_id=patient_id,
            resource_type=resource_type,
            outcome=outcome,
        )
    )
    db.session.commit()
