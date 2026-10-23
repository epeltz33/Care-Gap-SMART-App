"""Database models. No clinical data lives here (docs/decisions.md 002)."""

from datetime import datetime, timezone

from .extensions import db


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class AuditLog(db.Model):
    """Append-only record of every patient-data read.

    There are intentionally no update or delete code paths for this table.
    """

    __tablename__ = "audit_log"

    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime(timezone=True), nullable=False, default=_utcnow)
    user = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), nullable=False)
    patient_id = db.Column(db.String(64), nullable=False)
    resource_type = db.Column(db.String(64), nullable=False)
    outcome = db.Column(db.String(20), nullable=False)  # "success" | "error"
